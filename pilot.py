"""Small reproducible pilot for OpenSSF BEAR inherited supply-chain risk.

Uses only Python's standard library to query:
- PyPI JSON API and npm Registry API (latest version, GitHub repo, direct runtime deps)
- OpenSSF Scorecard REST API (overall score and lowest-scoring checks)
- OSV REST API (known vulnerabilities for each exact package version)

Outputs:
- results.json (raw structured records)
- REPORT.md (ecosystem comparison, summary tables, weak checks, and caveats)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import ssl
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

USER_AGENT = "bear-inherited-risk-pilot/0.2 (+https://github.com/Kepvion)"
try:
    import certifi  # type: ignore[import-not-found]

    SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    SSL_CONTEXT = ssl.create_default_context()

ECOSYSTEM_ROOTS: dict[str, list[str]] = {
    "PyPI": [
        "requests",
        "flask",
        "fastapi",
        "httpx",
        "pytest",
        "click",
        "pydantic",
        "sqlalchemy",
    ],
    "npm": [
        "express",
        "lodash",
        "axios",
        "chalk",
        "commander",
        "react",
        "zod",
        "vitest",
    ],
}
LOW_SCORE_THRESHOLD = 5.0
GOOD_ROOT_THRESHOLD = 6.0

GITHUB_RE = re.compile(r"github\.com[:/]([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?(?:/|$|#|\?)")
DEP_NAME_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def _fetch_via_curl(url: str, payload: dict[str, Any] | None, timeout: int) -> dict[str, Any] | None:
    curl = shutil.which("curl")
    if not curl:
        return None
    cmd = [curl, "-fsSL", "--max-time", str(timeout), "-H", f"User-Agent: {USER_AGENT}", "-H", "Accept: application/json"]
    if payload is not None:
        cmd += ["-H", "Content-Type: application/json", "-d", json.dumps(payload)]
    cmd.append(url)
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout + 5)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0 or not proc.stdout:
        return None
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return None


def fetch_json(url: str, payload: dict[str, Any] | None = None, timeout: int = 15) -> dict[str, Any] | None:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL_CONTEXT) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, ssl.SSLCertVerificationError):
            return _fetch_via_curl(url, payload, timeout)
        return None
    except (urllib.error.HTTPError, TimeoutError, json.JSONDecodeError):
        return None


def extract_github_from_urls(urls: list[str]) -> str | None:
    for url in urls:
        if not isinstance(url, str):
            continue
        m = GITHUB_RE.search(url)
        if m:
            return f"github.com/{m.group(1)}/{m.group(2)}"
    return None


def extract_pypi_github(info: dict[str, Any]) -> str | None:
    project_urls = info.get("project_urls") or {}
    candidates = [project_urls.get(k, "") for k in ("Source", "Source Code", "Repository", "GitHub", "Homepage", "Code")]
    candidates.extend(project_urls.values())
    candidates.append(info.get("home_page") or "")
    return extract_github_from_urls(candidates)


def extract_npm_github(meta: dict[str, Any]) -> str | None:
    repo = meta.get("repository")
    candidates: list[str] = []
    if isinstance(repo, dict) and isinstance(repo.get("url"), str):
        candidates.append(repo["url"])
    elif isinstance(repo, str):
        candidates.append(repo)
    if isinstance(meta.get("homepage"), str):
        candidates.append(meta["homepage"])
    if isinstance(meta.get("bugs"), dict) and isinstance(meta["bugs"].get("url"), str):
        candidates.append(meta["bugs"]["url"])
    return extract_github_from_urls(candidates)


def parse_pypi_direct_deps(requires_dist: list[str] | None) -> list[str]:
    """Return unique direct PyPI runtime dependency names (excluding extras-only deps)."""
    if not requires_dist:
        return []
    seen: set[str] = set()
    out: list[str] = []
    for req in requires_dist:
        if ";" in req and "extra ==" in req.split(";", 1)[1]:
            continue
        m = DEP_NAME_RE.match(req)
        if not m:
            continue
        name = m.group(1).lower().replace("_", "-")
        if name not in seen:
            seen.add(name)
            out.append(name)
    return out


def _run_scorecard_cli(scorecard_bin: str, repo: str, timeout_s: int) -> tuple[dict[str, Any] | None, str | None, str | None]:
    try:
        proc = subprocess.run(
            [scorecard_bin, f"--repo=https://{repo}", "--format=json"],
            capture_output=True,
            text=True,
            timeout=timeout_s,
        )
    except subprocess.TimeoutExpired:
        return None, "timeout", f"exceeded {timeout_s}s"
    except OSError as exc:
        return None, "os_error", str(exc)[:120]
    if proc.returncode != 0 or not proc.stdout:
        stderr_lines = [ln.strip() for ln in (proc.stderr or "").splitlines() if ln.strip()]
        detail = stderr_lines[-1][:120] if stderr_lines else f"exit code {proc.returncode}"
        return None, "cli_error", detail
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        return None, "invalid_json", str(exc)[:120]
    if not isinstance(data, dict) or "score" not in data:
        return None, "no_scorecard", "missing score field"
    return data, None, None


def fetch_scorecard(
    repo: str | None,
    cache: dict[str, dict[str, Any] | None],
    scorecard_bin: str | None = None,
    scorecard_timeout: int = 240,
) -> dict[str, Any] | None:
    if not repo:
        return None
    if repo in cache:
        return cache[repo]
    err_reason = "no_scorecard"
    err_detail: str | None = None
    if scorecard_bin:
        data, err, detail = _run_scorecard_cli(scorecard_bin, repo, scorecard_timeout)
        if data is None and err == "timeout":
            retry_timeout = max(scorecard_timeout, 300)
            print(f"  Retrying {repo} (timeout) with {retry_timeout}s timeout ...")
            data, err, detail = _run_scorecard_cli(scorecard_bin, repo, retry_timeout)
        if err:
            err_reason = err
            err_detail = detail
    else:
        data = fetch_json(f"https://api.securityscorecards.dev/projects/{repo}")
        time.sleep(0.08)
    if not data or "score" not in data:
        res = {"_error": err_reason, "_detail": err_detail}
        cache[repo] = res
        return res
    checks = data.get("checks") or []
    weak_checks = [c["name"] for c in checks if isinstance(c.get("score"), (int, float)) and 0 <= c["score"] < 5]
    result = {
        "score": data.get("score"),
        "date": data.get("date"),
        "scorecard_version": (data.get("scorecard") or {}).get("version"),
        "weak_checks": sorted(weak_checks),
    }
    cache[repo] = result
    return result


def fetch_osv_ids(package: str, version: str, ecosystem: str) -> list[str]:
    data = fetch_json(
        "https://api.osv.dev/v1/query",
        payload={"version": version, "package": {"name": package, "ecosystem": ecosystem}},
    )
    time.sleep(0.05)
    if not data:
        return []
    return [v.get("id", "UNKNOWN") for v in (data.get("vulns") or [])]


def run_pilot(scorecard_bin: str | None = None, scorecard_timeout: int = 240) -> tuple[dict[str, Any], str]:
    run_date = dt.date.today().isoformat()
    pkg_cache: dict[tuple[str, str], dict[str, Any] | None] = {}
    scorecard_cache: dict[str, dict[str, Any] | None] = {}

    def get_pkg_meta(ecosystem: str, pkg: str) -> tuple[str, str | None, list[str]] | None:
        norm = pkg.lower().replace("_", "-") if ecosystem == "PyPI" else pkg
        key = (ecosystem, norm)
        if key not in pkg_cache:
            if ecosystem == "PyPI":
                pkg_cache[key] = fetch_json(f"https://pypi.org/pypi/{norm}/json")
            else:
                encoded = urllib.parse.quote(norm, safe="")
                pkg_cache[key] = fetch_json(f"https://registry.npmjs.org/{encoded}/latest")
            time.sleep(0.05)
        raw = pkg_cache[key]
        if not raw:
            return None
        if ecosystem == "PyPI":
            info = raw.get("info")
            if not info:
                return None
            return info["version"], extract_pypi_github(info), parse_pypi_direct_deps(info.get("requires_dist"))
        if "version" not in raw:
            return None
        deps = sorted((raw.get("dependencies") or {}).keys())
        return raw["version"], extract_npm_github(raw), deps

    ecosystems_out: dict[str, dict[str, Any]] = {}
    weak_check_counts: dict[str, int] = {}
    shared_low_deps: dict[str, list[str]] = {}

    for ecosystem, root_names in ECOSYSTEM_ROOTS.items():
        roots: list[dict[str, Any]] = []
        for root_name in root_names:
            print(f"[{ecosystem}] Checking root: {root_name} ...")
            parsed = get_pkg_meta(ecosystem, root_name)
            if not parsed:
                roots.append({"package": root_name, "ecosystem": ecosystem, "status": "registry_missing"})
                continue
            version, repo, dep_names = parsed
            sc_raw = fetch_scorecard(repo, scorecard_cache, scorecard_bin=scorecard_bin, scorecard_timeout=scorecard_timeout)
            sc = sc_raw if (sc_raw and "score" in sc_raw) else None
            sc_err = sc_raw.get("_error", "no_scorecard") if (sc_raw and "_error" in sc_raw) else "no_scorecard"
            sc_detail = sc_raw.get("_detail") if (sc_raw and "_error" in sc_raw) else None
            vulns = fetch_osv_ids(root_name, version, ecosystem)
            if sc:
                for chk in sc["weak_checks"]:
                    weak_check_counts[chk] = weak_check_counts.get(chk, 0) + 1

            deps: list[dict[str, Any]] = []
            for dep in dep_names:
                dparsed = get_pkg_meta(ecosystem, dep)
                if not dparsed:
                    deps.append({"package": dep, "status": "registry_missing"})
                    continue
                dver, drepo, _ = dparsed
                dsc_raw = fetch_scorecard(drepo, scorecard_cache, scorecard_bin=scorecard_bin, scorecard_timeout=scorecard_timeout)
                dsc = dsc_raw if (dsc_raw and "score" in dsc_raw) else None
                dsc_err = dsc_raw.get("_error", "no_scorecard") if (dsc_raw and "_error" in dsc_raw) else "no_scorecard"
                dsc_detail = dsc_raw.get("_detail") if (dsc_raw and "_error" in dsc_raw) else None
                dvulns = fetch_osv_ids(dep, dver, ecosystem)
                if dsc:
                    for chk in dsc["weak_checks"]:
                        weak_check_counts[chk] = weak_check_counts.get(chk, 0) + 1
                    if dsc["score"] < LOW_SCORE_THRESHOLD:
                        shared_low_deps.setdefault(f"{ecosystem}:{dep}", []).append(root_name)
                deps.append(
                    {
                        "package": dep,
                        "version": dver,
                        "repo": drepo,
                        "score": dsc["score"] if dsc else None,
                        "scorecard_date": dsc["date"] if dsc else None,
                        "scorecard_version": dsc["scorecard_version"] if dsc else None,
                        "weak_checks": dsc["weak_checks"] if dsc else [],
                        "osv_vulns": dvulns,
                        "status": "scored" if dsc else ("no_repo_mapping" if not drepo else dsc_err),
                        "scorecard_error": None if dsc else dsc_detail,
                    }
                )

            low_deps = [d for d in deps if d.get("score") is not None and d["score"] < LOW_SCORE_THRESHOLD]
            vuln_deps = [d for d in deps if d.get("osv_vulns")]
            missing_cnt = sum(1 for d in deps if d.get("score") is None)
            best_low = len(low_deps)
            worst_low = best_low + missing_cnt

            r_ver = sc["scorecard_version"] if sc else None
            mismatched_deps = [
                f"{d['package']} ({d['scorecard_version']} vs root {r_ver})"
                for d in deps
                if r_ver and d.get("scorecard_version") and d["scorecard_version"] != r_ver
            ]
            if r_ver:
                matched_scored = [d for d in deps if d.get("score") is not None and d.get("scorecard_version") == r_ver]
                matched_low = [d for d in matched_scored if d["score"] < LOW_SCORE_THRESHOLD]
                if deps and not matched_scored and missing_cnt == 0:
                    matched_interval: list[int] | None = None
                else:
                    matched_interval = [len(matched_low), len(matched_low) + missing_cnt]
            else:
                matched_interval = None

            roots.append(
                {
                    "package": root_name,
                    "ecosystem": ecosystem,
                    "version": version,
                    "repo": repo,
                    "score": sc["score"] if sc else None,
                    "scorecard_date": sc["date"] if sc else None,
                    "scorecard_version": r_ver,
                    "weak_checks": sc["weak_checks"] if sc else [],
                    "osv_vulns": vulns,
                    "status": "scored" if sc else ("no_repo_mapping" if not repo else sc_err),
                    "scorecard_error": None if sc else sc_detail,
                    "direct_dep_count": len(deps),
                    "low_score_dep_count": best_low,
                    "low_dep_interval": [best_low, worst_low],
                    "matched_low_dep_interval": matched_interval,
                    "mismatched_deps": mismatched_deps,
                    "crosses_threshold": best_low == 0 and worst_low > 0,
                    "vuln_dep_count": len(vuln_deps),
                    "missing_score_dep_count": missing_cnt,
                    "dependencies": deps,
                }
            )

        good_roots = [r for r in roots if r.get("score") is not None and r["score"] >= GOOD_ROOT_THRESHOLD]
        good_with_low_best = [r for r in good_roots if r["low_score_dep_count"] > 0]
        good_with_low_worst = [r for r in good_roots if r["low_dep_interval"][1] > 0]
        matched_good_best = [
            r for r in good_roots if r["matched_low_dep_interval"] is not None and r["matched_low_dep_interval"][0] > 0
        ]
        matched_good_worst = [
            r for r in good_roots if r["matched_low_dep_interval"] is not None and r["matched_low_dep_interval"][1] > 0
        ]
        matched_nonempty_good = [r for r in good_roots if r["matched_low_dep_interval"] is not None]
        emptied_good_roots = [
            r["package"] for r in good_roots if r["matched_low_dep_interval"] is None and r["direct_dep_count"] > 0
        ]
        excluded_mismatch_pairs = [
            f"{r['package']}->{m}" for r in roots for m in r.get("mismatched_deps", [])
        ]
        unscored_roots = [
            f"{r['package']} [{r['low_dep_interval'][0]}, {r['low_dep_interval'][1]}]"
            for r in roots
            if r.get("score") is None
        ]
        version_mismatch_count = len(excluded_mismatch_pairs)
        total_pairs = sum(r.get("direct_dep_count", 0) for r in roots)
        missing_pairs = sum(r.get("missing_score_dep_count", 0) for r in roots)
        ecosystems_out[ecosystem] = {
            "roots_total": len(root_names),
            "roots_scored": sum(1 for r in roots if r.get("score") is not None),
            "good_roots_count": len(good_roots),
            "unscored_roots": unscored_roots,
            "version_mismatch_count": version_mismatch_count,
            "excluded_mismatch_pairs": excluded_mismatch_pairs,
            "emptied_good_roots": emptied_good_roots,
            "matched_good_nonempty_count": len(matched_nonempty_good),
            "matched_good_with_low_dep_interval": [len(matched_good_best), len(matched_good_worst)],
            "good_roots_with_low_dep_count": len(good_with_low_best),
            "good_roots_with_low_dep_interval": [len(good_with_low_best), len(good_with_low_worst)],
            "total_direct_dep_pairs": total_pairs,
            "missing_score_dep_pairs": missing_pairs,
            "roots": roots,
        }

    top_weak_checks = sorted(weak_check_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
    repeated_low_deps = sorted(
        [(dep, sorted(set(rs))) for dep, rs in shared_low_deps.items() if len(set(rs)) >= 2],
        key=lambda kv: (-len(kv[1]), kv[0]),
    )

    scorecard_source = (
        f"Local Scorecard CLI (`{scorecard_bin}` — single pinned version)"
        if scorecard_bin
        else "OpenSSF Scorecard REST API (`api.securityscorecards.dev` cached snapshots; pass `--scorecard-bin` to pin one local CLI version)"
    )

    summary = {
        "run_date": run_date,
        "scorecard_source": scorecard_source,
        "good_root_threshold": GOOD_ROOT_THRESHOLD,
        "low_dep_threshold": LOW_SCORE_THRESHOLD,
        "ecosystems": ecosystems_out,
        "top_weak_checks": top_weak_checks,
        "repeated_low_deps": repeated_low_deps,
    }

    lines = [
        "# BEAR Inherited Supply-Chain Risk Mini-Pilot (PyPI vs npm)",
        "",
        f"- **Run date:** {run_date}",
        "- **Sample:** 8 popular PyPI roots + 8 popular npm roots (latest release, depth 1 runtime deps)",
        f"- **Thresholds used:** good root >= `{GOOD_ROOT_THRESHOLD}`, low-scoring dependency < `{LOW_SCORE_THRESHOLD}`",
        f"- **Scorecard source:** {scorecard_source}",
        "- **Other data sources:** PyPI JSON API, npm Registry API, OSV REST API (`api.osv.dev`)",
        "",
        "## Ecosystem Comparison (PyPI vs npm)",
        "",
        "| Ecosystem | Scored Roots | Unscored Roots ([Best, Worst]) | Good Roots (>=6.0) w/ Low Dep [Best, Worst] | Direct Dep Pairs | Missing Dep Scorecard |",
        "| :--- | ---: | :--- | ---: | ---: | ---: |",
    ]
    for eco, edata in ecosystems_out.items():
        tot = edata["total_direct_dep_pairs"]
        miss = edata["missing_score_dep_pairs"]
        pct = f"{(miss / tot * 100):.0f}%" if tot else "0%"
        b, w = edata["good_roots_with_low_dep_interval"]
        unscored_str = ", ".join(edata["unscored_roots"]) if edata["unscored_roots"] else "none"
        unscored_cnt = len(edata["unscored_roots"])
        denom_suffix = f" (+{unscored_cnt} unscored)" if unscored_cnt else ""
        lines.append(
            f"| **{eco}** | {edata['roots_scored']}/{edata['roots_total']} "
            f"| {unscored_str} "
            f"| [{b}, {w}] / {edata['good_roots_count']} scored{denom_suffix} "
            f"| {tot} | {miss}/{tot} ({pct}) |"
        )

    lines += [
        "",
        "## Version-Matched Intervals Only (Excluding Scorecard Version Mismatches)",
        "",
        "| Ecosystem | Version-Matched Good Roots w/ Low Dep [Best, Worst] | Emptied Good Roots | Excluded Version-Mismatched Pairs |",
        "| :--- | ---: | :--- | :--- |",
    ]
    for eco, edata in ecosystems_out.items():
        mb, mw = edata["matched_good_with_low_dep_interval"]
        emptied = ", ".join(edata["emptied_good_roots"]) if edata["emptied_good_roots"] else "none"
        excl = ", ".join(edata["excluded_mismatch_pairs"]) if edata["excluded_mismatch_pairs"] else "none"
        unscored_cnt = len(edata["unscored_roots"])
        denom_suffix = f" (+{unscored_cnt} unscored)" if unscored_cnt else ""
        lines.append(
            f"| **{eco}** | [{mb}, {mw}] / {edata['matched_good_nonempty_count']} scored{denom_suffix} "
            f"(was {edata['good_roots_count']}) | {emptied} | {excl} |"
        )

    for eco, edata in ecosystems_out.items():
        lines += [
            "",
            f"## {eco} Roots Summary",
            "",
            "| Root | Version | Root Score | Snapshot (Date / Ver) | Direct Deps | Low-Dep Interval [Best, Worst] | Version-Matched Interval | Excluded (Ver Mismatch) | Missing Score | Crosses Threshold? |",
            "| :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :--- |",
        ]
        for r in edata["roots"]:
            err_note = f": `{r['scorecard_error']}`" if r.get("scorecard_error") else ""
            score_str = f"{r['score']:.1f}" if r.get("score") is not None else f"N/A ({r['status']}{err_note})"
            snap = (
                f"{r['scorecard_date']} / {r.get('scorecard_version') or '?'}"
                if r.get("scorecard_date")
                else "-"
            )
            lo, hi = r.get("low_dep_interval", [0, 0])
            m_int = r.get("matched_low_dep_interval")
            m_str = f"`[{m_int[0]}, {m_int[1]}]`" if m_int is not None else ("`empty (root unscored)`" if r.get("score") is None else "`empty (all deps mismatched)`")
            mism_cnt = len(r.get("mismatched_deps", []))
            cross = "Yes (expand first)" if r.get("crosses_threshold") else "No"
            lines.append(
                f"| `{r['package']}` | `{r.get('version', '?')}` | {score_str} | `{snap}` "
                f"| {r.get('direct_dep_count', 0)} | `[{lo}, {hi}]` | {m_str} | {mism_cnt} "
                f"| {r.get('missing_score_dep_count', 0)} | {cross} |"
            )

    lines += [
        "",
        "## Most Frequent Weak Checks (< 5/10 across scored roots + deps)",
        "",
    ]
    for chk, cnt in top_weak_checks:
        lines.append(f"- `{chk}`: {cnt}")

    lines += [
        "",
        "## Shared Low-Scoring Dependencies (used by 2+ roots)",
        "",
    ]
    if repeated_low_deps:
        for dep, rs in repeated_low_deps:
            lines.append(f"- `{dep}` -> used by {', '.join(f'`{x}`' for x in rs)}")
    else:
        lines.append("- None in this 16-package depth-1 sample.")

    lines += [
        "",
        "## Low-Scoring Direct Dependencies Detail",
        "",
        "| Ecosystem | Root | Dependency | Version | Dep Score | Snapshot (Date / Ver) | Version Match | Dep OSV Vulns | Repo |",
        "| :--- | :--- | :--- | :--- | ---: | :--- | :--- | ---: | :--- |",
    ]
    low_rows = 0
    for eco, edata in ecosystems_out.items():
        for r in edata["roots"]:
            rver = r.get("scorecard_version")
            for d in r.get("dependencies", []):
                if d.get("score") is not None and d["score"] < LOW_SCORE_THRESHOLD:
                    low_rows += 1
                    dsnap = (
                        f"{d['scorecard_date']} / {d.get('scorecard_version') or '?'}"
                        if d.get("scorecard_date")
                        else "-"
                    )
                    dver = d.get("scorecard_version")
                    if not rver:
                        ver_match = "N/A (root unscored)"
                    elif not dver:
                        ver_match = "N/A (dep unscored)"
                    elif rver != dver:
                        ver_match = f"Differs (root {rver} vs dep {dver})"
                    else:
                        ver_match = f"Same ({dver})"
                    lines.append(
                        f"| {eco} | `{r['package']}` | `{d['package']}` | `{d['version']}` | {d['score']:.1f} | `{dsnap}` | `{ver_match}` | {len(d['osv_vulns'])} | `{d['repo']}` |"
                    )
    if low_rows == 0:
        lines.append("| - | (none) | - | - | - | - | - | - | - |")
    total_mismatches = sum(edata["version_mismatch_count"] for edata in ecosystems_out.values())
    lines.append("")
    lines.append(
        f"**Scorecard version mismatches across all scored root-dependency pairs:** {total_mismatches} "
        + ", ".join(f"({eco}: {edata['version_mismatch_count']})" for eco, edata in ecosystems_out.items())
    )

    lines += [
        "",
        "## Missing Scorecard Breakdown",
        "",
        "| Ecosystem | Package | Role | Status | Detail |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ]
    missing_rows = 0
    for eco, edata in ecosystems_out.items():
        for r in edata["roots"]:
            if r.get("score") is None:
                missing_rows += 1
                lines.append(
                    f"| {eco} | `{r['package']}` | root | `{r['status']}` | {r.get('scorecard_error') or '-'} |"
                )
            for d in r.get("dependencies", []):
                if d.get("score") is None:
                    missing_rows += 1
                    lines.append(
                        f"| {eco} | `{d['package']}` | dep of `{r['package']}` | `{d['status']}` | {d.get('scorecard_error') or '-'} |"
                    )
    if missing_rows == 0:
        lines.append("| - | (none) | - | - | - |")

    lines += [
        "",
        "## Honest Limitations",
        "",
        "- **Small hand-picked sample:** 16 popular packages (8 PyPI + 8 npm) only — not representative of full ecosystems.",
        "- **Depth 1 only:** Only direct runtime dependencies were checked (no transitive tree, no Syft/GUAC graph yet).",
        "- **Latest release only:** Latest releases often have 0 public OSV advisories compared to older pinned versions in production.",
        "- **Public API snapshots:** OpenSSF Scorecard REST API results reflect the most recent cached scan per repo, which may vary by date/version.",
        "",
    ]

    return summary, "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="BEAR inherited supply-chain risk mini-pilot")
    parser.add_argument(
        "--scorecard-bin",
        default=None,
        help="Path to a local pinned `scorecard` CLI binary to score all repos under one version",
    )
    parser.add_argument(
        "--scorecard-timeout",
        type=int,
        default=240,
        help="Timeout in seconds per repo when using --scorecard-bin (default: 240; retries once at >=300s)",
    )
    args = parser.parse_args()

    out_dir = Path(__file__).parent
    summary, report = run_pilot(scorecard_bin=args.scorecard_bin, scorecard_timeout=args.scorecard_timeout)
    (out_dir / "results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    (out_dir / "REPORT.md").write_text(report, encoding="utf-8")
    print("\nWrote results.json and REPORT.md")


if __name__ == "__main__":
    main()
