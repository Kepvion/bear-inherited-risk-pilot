# BEAR Inherited Supply-Chain Risk Mini-Pilot (PyPI vs npm)

- **Run date:** 2026-12-25
- **Sample:** 8 popular PyPI roots + 8 popular npm roots (latest release, depth 1 runtime deps)
- **Thresholds used:** good root >= `6.0`, low-scoring dependency < `5.0`
- **Data sources:** PyPI JSON API, npm Registry API, OpenSSF Scorecard REST API (`api.securityscorecards.dev`), OSV REST API (`api.osv.dev`)

## Ecosystem Comparison (PyPI vs npm)

| Ecosystem | Scored Roots | Unscored Roots ([Best, Worst]) | Good Roots (>=6.0) w/ Low Dep [Best, Worst] | Direct Dep Pairs | Missing Dep Scorecard |
| :--- | ---: | :--- | ---: | ---: | ---: |
| **PyPI** | 6/8 | fastapi [0, 3], pytest [1, 2] | [0, 2] / 4 | 34 | 6/34 (18%) |
| **npm** | 6/8 | react [0, 0], vitest [3, 10] | [2, 2] / 4 | 44 | 8/44 (18%) |

## Version-Matched Intervals Only (Excluding Scorecard Version Mismatches)

| Ecosystem | Version-Matched Good Roots w/ Low Dep [Best, Worst] | Emptied Good Roots | Excluded Version-Mismatched Pairs |
| :--- | ---: | :--- | :--- |
| **PyPI** | [0, 2] / 4 (was 4) | none | requests->charset-normalizer (v5.3.0 vs root v5.7.0), requests->idna (v5.3.0 vs root v5.7.0), flask->importlib-metadata (v5.6.0 vs root v5.7.0), httpx->idna (v5.3.0 vs root v5.7.0) |
| **npm** | [2, 2] / 4 (was 4) | none | express->accepts (v5.2.1 vs root v5.6.0), express->body-parser (v5.7.0 vs root v5.6.0), express->content-disposition (v5.3.0 vs root v5.6.0), express->cookie (v5.0.0 vs root v5.6.0), express->cookie-signature (v5.7.0 vs root v5.6.0), express->debug (v5.7.0 vs root v5.6.0), express->depd (v5.7.0 vs root v5.6.0), express->encodeurl (v4.13.1 vs root v5.6.0), express->escape-html (v5.7.0 vs root v5.6.0), express->etag (v5.0.0 vs root v5.6.0), express->finalhandler (v5.7.0 vs root v5.6.0), express->fresh (v5.7.0 vs root v5.6.0), express->http-errors (v5.3.0 vs root v5.6.0), express->merge-descriptors (v5.7.0 vs root v5.6.0), express->mime-types (v5.3.0 vs root v5.6.0), express->on-finished (v5.7.0 vs root v5.6.0), express->parseurl (v5.2.1 vs root v5.6.0), express->proxy-addr (v5.3.0 vs root v5.6.0), express->range-parser (v5.7.0 vs root v5.6.0), express->send (v5.3.0 vs root v5.6.0), express->statuses (v5.2.1 vs root v5.6.0), express->type-is (v5.2.1 vs root v5.6.0) |

## PyPI Roots Summary

| Root | Version | Root Score | Snapshot (Date / Ver) | Direct Deps | Low-Dep Interval [Best, Worst] | Version-Matched Interval | Excluded (Ver Mismatch) | Missing Score | Crosses Threshold? |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `requests` | `2.34.2` | 7.7 | `2026-11-30 / v5.7.0` | 4 | `[0, 0]` | `[0, 0]` | 2 | 0 | No |
| `flask` | `3.1.3` | 7.1 | `2026-11-30 / v5.7.0` | 7 | `[0, 1]` | `[0, 1]` | 1 | 1 | Yes (expand first) |
| `fastapi` | `0.168.4` | N/A (no_scorecard) | `-` | 7 | `[0, 3]` | `empty (root unscored)` | 0 | 3 | Yes (expand first) |
| `httpx` | `0.29.0` | 5.7 | `2026-12-14 / v5.7.0` | 4 | `[1, 1]` | `[1, 1]` | 1 | 0 | No |
| `pytest` | `9.2.0` | N/A (no_scorecard) | `-` | 7 | `[1, 2]` | `empty (root unscored)` | 0 | 1 | No |
| `click` | `8.5.1` | 7.3 | `2026-11-30 / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `pydantic` | `2.14.4` | 6.8 | `2026-11-30 / v5.7.0` | 4 | `[0, 1]` | `[0, 1]` | 0 | 1 | Yes (expand first) |
| `sqlalchemy` | `2.1.10` | 5.2 | `2026-12-14 / v5.7.0` | 1 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |

## npm Roots Summary

| Root | Version | Root Score | Snapshot (Date / Ver) | Direct Deps | Low-Dep Interval [Best, Worst] | Version-Matched Interval | Excluded (Ver Mismatch) | Missing Score | Crosses Threshold? |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `express` | `5.3.0` | 8.9 | `2026-12-21T21:19:15Z / v5.6.0` | 28 | `[6, 7]` | `[1, 2]` | 22 | 1 | No |
| `lodash` | `4.18.1` | 6.2 | `2026-12-22T07:22:24Z / v5.5.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `axios` | `1.23.0` | 7.4 | `2026-11-30 / v5.7.0` | 3 | `[2, 2]` | `[2, 2]` | 0 | 0 | No |
| `chalk` | `6.0.1` | 4.1 | `2026-12-14 / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `commander` | `15.1.0` | 7.8 | `2026-12-21 / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `react` | `19.3.1` | N/A (no_scorecard) | `-` | 0 | `[0, 0]` | `empty (root unscored)` | 0 | 0 | No |
| `zod` | `4.6.7` | 5.5 | `2026-12-21 / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `vitest` | `5.1.2` | N/A (no_scorecard) | `-` | 13 | `[3, 10]` | `empty (root unscored)` | 0 | 7 | No |

## Most Frequent Weak Checks (< 5/10 across scored roots + deps)

- `CII-Best-Practices`: 72
- `Fuzzing`: 51
- `Branch-Protection`: 48
- `SAST`: 43
- `Code-Review`: 32
- `Pinned-Dependencies`: 30
- `Maintained`: 27
- `Token-Permissions`: 24
- `Security-Policy`: 16
- `CI-Tests`: 10

## Shared Low-Scoring Dependencies (used by 2+ roots)

- None in this 16-package depth-1 sample.

## Low-Scoring Direct Dependencies Detail

| Ecosystem | Root | Dependency | Version | Dep Score | Snapshot (Date / Ver) | Version Match | Dep OSV Vulns | Repo |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- | ---: | :--- |
| PyPI | `httpx` | `httpcore` | `1.0.9` | 4.7 | `2026-12-14 / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/encode/httpcore` |
| PyPI | `pytest` | `colorama` | `0.4.6` | 4.1 | `2026-11-30 / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/tartley/colorama` |
| npm | `express` | `cookie-signature` | `1.2.2` | 2.3 | `2026-12-07 / v5.7.0` | `Differs (root v5.6.0 vs dep v5.7.0)` | 0 | `github.com/visionmedia/node-cookie-signature` |
| npm | `express` | `debug` | `4.4.3` | 2.8 | `2026-12-07 / v5.7.0` | `Differs (root v5.6.0 vs dep v5.7.0)` | 0 | `github.com/debug-js/debug` |
| npm | `express` | `depd` | `2.0.0` | 2.8 | `2026-12-21 / v5.7.0` | `Differs (root v5.6.0 vs dep v5.7.0)` | 0 | `github.com/dougwilson/nodejs-depd` |
| npm | `express` | `escape-html` | `1.0.3` | 2.0 | `2026-12-21 / v5.7.0` | `Differs (root v5.6.0 vs dep v5.7.0)` | 0 | `github.com/component/escape-html` |
| npm | `express` | `merge-descriptors` | `2.0.0` | 3.4 | `2026-11-23 / v5.7.0` | `Differs (root v5.6.0 vs dep v5.7.0)` | 0 | `github.com/sindresorhus/merge-descriptors` |
| npm | `express` | `once` | `1.4.0` | 3.6 | `2026-11-09 / v5.6.0` | `Same (v5.6.0)` | 0 | `github.com/isaacs/once` |
| npm | `axios` | `form-data` | `4.0.7` | 4.2 | `2026-11-30 / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/form-data/form-data` |
| npm | `axios` | `https-proxy-agent` | `9.1.0` | 3.9 | `2026-11-30 / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/TooTallNate/proxy-agents` |
| npm | `vitest` | `es-module-lexer` | `3.0.6` | 4.8 | `2026-11-30 / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/guybedford/es-module-lexer` |
| npm | `vitest` | `expect-type` | `1.4.0` | 4.4 | `2026-11-23 / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/mmkal/expect-type` |
| npm | `vitest` | `why-is-node-running` | `3.2.3` | 4.7 | `2026-11-02 / v5.6.0` | `N/A (root unscored)` | 0 | `github.com/mafintosh/why-is-node-running` |

**Scorecard version mismatches across all scored root-dependency pairs:** 26 (PyPI: 4), (npm: 22)

## Honest Limitations

- **Small hand-picked sample:** 16 popular packages (8 PyPI + 8 npm) only — not representative of full ecosystems.
- **Depth 1 only:** Only direct runtime dependencies were checked (no transitive tree, no Syft/GUAC graph yet).
- **Latest release only:** Latest releases often have 0 public OSV advisories compared to older pinned versions in production.
- **Public API snapshots:** OpenSSF Scorecard REST API results reflect the most recent cached scan per repo, which may vary by date/version.
