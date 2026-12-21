# bear-inherited-risk-pilot

A small, reproducible Python pilot exploring the OpenSSF BEAR mentorship question:

> *Do well-scored open-source projects still depend on low-scoring or vulnerable packages?*

## What it does
Using only the Python standard library (zero external packages), [`pilot.py`](./pilot.py) queries:
1. **PyPI JSON API** — latest release version, mapped GitHub repository, and direct runtime dependencies (`requires_dist`, excluding optional extras).
2. **OpenSSF Scorecard REST API** — overall score, scan metadata, and weak checks (`< 5/10`).
3. **OSV REST API** — public vulnerabilities reported for each exact `package@version`.

It writes:
- [`results.json`](./results.json) — structured raw output for the run
- [`REPORT.md`](./REPORT.md) — summary table, key counts, weak-check breakdown, and honest limitations

## How to run
Requires Python 3.10+ and internet access:

```bash
python pilot.py
```

## Scope & caveats
- Small 8-package hand-picked PyPI sample (`requests`, `flask`, `fastapi`, `httpx`, `pytest`, `click`, `pydantic`, `sqlalchemy`) — meant as a reproducible starting pilot, not an ecosystem-wide claim.
- Depth 1 direct dependencies only (does not replace full transitive Syft SBOM + GUAC graph ingestion).
- Results reflect the API snapshot on the recorded `run_date`.

## Author
Priyanka Kumari ([`@Kepvion`](https://github.com/Kepvion)) — prepared as part of learning and contributing to OpenSSF BEAR.
