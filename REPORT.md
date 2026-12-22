# BEAR Inherited Supply-Chain Risk Mini-Pilot (PyPI vs npm)

- **Run date:** 2026-12-22
- **Sample:** 8 popular PyPI roots + 8 popular npm roots (latest release, depth 1 runtime deps)
- **Thresholds used:** good root >= `6.0`, low-scoring dependency < `5.0`
- **Data sources:** PyPI JSON API, npm Registry API, OpenSSF Scorecard REST API (`api.securityscorecards.dev`), OSV REST API (`api.osv.dev`)

## Ecosystem Comparison (PyPI vs npm)

| Ecosystem | Roots Scored | Good Roots (>=6.0) w/ Low Dep (<5.0) | Direct Dep Pairs | Missing Dep Scorecard |
| :--- | ---: | ---: | ---: | ---: |
| **PyPI** | 7/8 | 1/5 | 34 | 6/34 (18%) |
| **npm** | 5/8 | 2/3 | 44 | 8/44 (18%) |

## PyPI Roots Summary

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

## npm Roots Summary

| Root | Version | Root Score | Root OSV Vulns | Direct Deps | Low-Score Deps (<5.0) | Vuln Deps | Missing Score |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `express` | `5.3.0` | 8.9 | 0 | 28 | 6 | 0 | 0 |
| `lodash` | `4.18.1` | N/A (no_scorecard) | 0 | 0 | 0 | 0 | 0 |
| `axios` | `1.22.0` | 7.4 | 0 | 3 | 1 | 0 | 1 |
| `chalk` | `6.0.1` | 4.1 | 0 | 0 | 0 | 0 | 0 |
| `commander` | `15.1.0` | 7.8 | 0 | 0 | 0 | 0 | 0 |
| `react` | `19.3.1` | N/A (no_scorecard) | 0 | 0 | 0 | 0 | 0 |
| `zod` | `4.6.7` | 5.5 | 0 | 0 | 0 | 0 | 0 |
| `vitest` | `5.1.2` | N/A (no_scorecard) | 0 | 13 | 3 | 0 | 7 |

## Most Frequent Weak Checks (< 5/10 across scored roots + deps)

- `CII-Best-Practices`: 72
- `Fuzzing`: 52
- `Branch-Protection`: 49
- `SAST`: 43
- `Code-Review`: 32
- `Pinned-Dependencies`: 28
- `Maintained`: 27
- `Token-Permissions`: 22
- `Security-Policy`: 15
- `CI-Tests`: 10

## Shared Low-Scoring Dependencies (used by 2+ roots)

- None in this 16-package depth-1 sample.

## Low-Scoring Direct Dependencies Detail

| Ecosystem | Root | Dependency | Version | Dep Score | Dep OSV Vulns | Repo |
| :--- | :--- | :--- | :--- | ---: | ---: | :--- |
| PyPI | `httpx` | `httpcore` | `1.0.9` | 4.7 | 0 | `github.com/encode/httpcore` |
| PyPI | `pytest` | `colorama` | `0.4.6` | 4.1 | 0 | `github.com/tartley/colorama` |
| npm | `express` | `cookie-signature` | `1.2.2` | 2.3 | 0 | `github.com/visionmedia/node-cookie-signature` |
| npm | `express` | `debug` | `4.4.3` | 2.8 | 0 | `github.com/debug-js/debug` |
| npm | `express` | `depd` | `2.0.0` | 2.8 | 0 | `github.com/dougwilson/nodejs-depd` |
| npm | `express` | `escape-html` | `1.0.3` | 2.0 | 0 | `github.com/component/escape-html` |
| npm | `express` | `merge-descriptors` | `2.0.0` | 3.4 | 0 | `github.com/sindresorhus/merge-descriptors` |
| npm | `express` | `once` | `1.4.0` | 3.6 | 0 | `github.com/isaacs/once` |
| npm | `axios` | `form-data` | `4.0.7` | 4.2 | 0 | `github.com/form-data/form-data` |
| npm | `vitest` | `es-module-lexer` | `3.0.6` | 4.8 | 0 | `github.com/guybedford/es-module-lexer` |
| npm | `vitest` | `expect-type` | `1.4.0` | 4.4 | 0 | `github.com/mmkal/expect-type` |
| npm | `vitest` | `why-is-node-running` | `3.2.3` | 4.7 | 0 | `github.com/mafintosh/why-is-node-running` |

## Honest Limitations

- **Small hand-picked sample:** 16 popular packages (8 PyPI + 8 npm) only — not representative of full ecosystems.
- **Depth 1 only:** Only direct runtime dependencies were checked (no transitive tree, no Syft/GUAC graph yet).
- **Latest release only:** Latest releases often have 0 public OSV advisories compared to older pinned versions in production.
- **Public API snapshots:** OpenSSF Scorecard REST API results reflect the most recent cached scan per repo, which may vary by date/version.
