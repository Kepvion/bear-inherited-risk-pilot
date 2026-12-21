# BEAR Inherited Supply-Chain Risk Mini-Pilot (PyPI)

- **Run date:** 2026-12-21
- **Roots:** 8 popular PyPI packages (latest release, depth 1 runtime deps via PyPI `requires_dist`)
- **Thresholds used:** good root >= `6.0`, low-scoring dependency < `5.0`
- **Data sources:** PyPI JSON API, OpenSSF Scorecard REST API (`api.securityscorecards.dev`), OSV REST API (`api.osv.dev`)

## Root Summary Table

| Root | Version | Root Score | Root OSV Vulns | Direct Deps | Low-Score Deps (<5.0) | Vuln Deps | Missing Score |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `requests` | `2.34.2` | 7.7 | 0 | 4 | 0 | 0 | 0 |
| `flask` | `3.1.3` | 7.1 | 0 | 7 | 0 | 0 | 1 |
| `fastapi` | `0.168.4` | N/A (no_scorecard) | 0 | 7 | 0 | 0 | 3 |
| `httpx` | `0.29.0` | 5.7 | 0 | 4 | 1 | 0 | 0 |
| `pytest` | `9.2.0` | 7.9 | 0 | 7 | 1 | 0 | 1 |
| `click` | `8.5.1` | 7.3 | 0 | 0 | 0 | 0 | 0 |
| `pydantic` | `2.14.4` | 6.8 | 0 | 4 | 0 | 0 | 1 |
| `sqlalchemy` | `2.1.10` | 5.2 | 0 | 1 | 0 | 0 | 0 |

## Quick Findings

1. **Hidden dependency risk:** **1 of 5** roots scoring `>= 6.0` have at least one direct runtime dependency scoring `< 5.0`.
2. **Coverage / missing data:** **6 of 34** root-dependency pairs had no Scorecard result returned by the public API.
3. **Most frequent weak checks (< 5/10 across scored roots + deps):**
   - `CII-Best-Practices`: 32
   - `SAST`: 28
   - `Branch-Protection`: 19
   - `Token-Permissions`: 13
   - `Code-Review`: 12
   - `Fuzzing`: 11
   - `Pinned-Dependencies`: 11
   - `Security-Policy`: 7
4. **Shared low-scoring dependencies (used by 2+ roots in this sample):**
   - None in this 8-package depth-1 sample.

## Low-Scoring Direct Dependencies Detail

| Root | Dependency | Version | Dep Score | Dep OSV Vulns | Repo |
| :--- | :--- | :--- | ---: | ---: | :--- |
| `httpx` | `httpcore` | `1.0.9` | 4.7 | 0 | `github.com/encode/httpcore` |
| `pytest` | `colorama` | `0.4.6` | 4.1 | 0 | `github.com/tartley/colorama` |

## Honest Limitations

- **Small hand-picked sample:** 8 popular PyPI packages only — not representative of the full PyPI ecosystem.
- **Depth 1 only:** Only direct non-extra dependencies from PyPI `requires_dist` were checked (no transitive tree, no Syft/GUAC graph yet).
- **Latest release only:** Latest releases often have 0 public OSV advisories compared to older pinned versions in production.
- **Public API snapshots:** OpenSSF Scorecard REST API results reflect the most recent cached scan per repo, which may vary by date/version.
