# BEAR Inherited Supply-Chain Risk Mini-Pilot (PyPI vs npm)

- **Run date:** 2026-12-26
- **Sample:** 8 popular PyPI roots + 8 popular npm roots (latest release, depth 1 runtime deps)
- **Thresholds used:** good root >= `6.0`, low-scoring dependency < `5.0`
- **Scorecard source:** Local Scorecard CLI (`./scorecard` — single pinned version)
- **Other data sources:** PyPI JSON API, npm Registry API, OSV REST API (`api.osv.dev`)

## Ecosystem Comparison (PyPI vs npm)

| Ecosystem | Scored Roots | Unscored Roots ([Best, Worst]) | Good Roots (>=6.0) w/ Low Dep [Best, Worst] | Direct Dep Pairs | Missing Dep Scorecard |
| :--- | ---: | :--- | ---: | ---: | ---: |
| **PyPI** | 5/8 | requests [0, 1], httpx [0, 2], sqlalchemy [0, 1] | [3, 3] / 5 | 34 | 9/34 (26%) |
| **npm** | 6/8 | express [6, 8], lodash [0, 0] | [1, 2] / 4 | 44 | 10/44 (23%) |

## Version-Matched Intervals Only (Excluding Scorecard Version Mismatches)

| Ecosystem | Version-Matched Good Roots w/ Low Dep [Best, Worst] | Emptied Good Roots | Excluded Version-Mismatched Pairs |
| :--- | ---: | :--- | :--- |
| **PyPI** | [3, 3] / 5 (was 5) | none | none |
| **npm** | [1, 2] / 4 (was 4) | none | none |

## PyPI Roots Summary

| Root | Version | Root Score | Snapshot (Date / Ver) | Direct Deps | Low-Dep Interval [Best, Worst] | Version-Matched Interval | Excluded (Ver Mismatch) | Missing Score | Crosses Threshold? |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `requests` | `2.34.2` | N/A (cli_error) | `-` | 4 | `[0, 1]` | `empty (root unscored)` | 0 | 1 | Yes (expand first) |
| `flask` | `3.1.3` | 6.8 | `2026-12-26T17:28:51Z / v5.7.0` | 7 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `fastapi` | `0.168.5` | 7.4 | `2026-12-26T17:31:18Z / v5.7.0` | 7 | `[1, 2]` | `[1, 2]` | 0 | 1 | No |
| `httpx` | `0.29.0` | N/A (cli_error) | `-` | 4 | `[0, 2]` | `empty (root unscored)` | 0 | 2 | Yes (expand first) |
| `pytest` | `9.2.0` | 7.5 | `2026-12-26T17:35:40Z / v5.7.0` | 7 | `[1, 4]` | `[1, 4]` | 0 | 3 | No |
| `click` | `8.5.1` | 6.9 | `2026-12-26T17:29:23Z / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `pydantic` | `2.14.4` | 6.1 | `2026-12-26T17:32:22Z / v5.7.0` | 4 | `[1, 2]` | `[1, 2]` | 0 | 1 | No |
| `sqlalchemy` | `2.1.10` | N/A (cli_error) | `-` | 1 | `[0, 1]` | `empty (root unscored)` | 0 | 1 | Yes (expand first) |

## npm Roots Summary

| Root | Version | Root Score | Snapshot (Date / Ver) | Direct Deps | Low-Dep Interval [Best, Worst] | Version-Matched Interval | Excluded (Ver Mismatch) | Missing Score | Crosses Threshold? |
| :--- | :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `express` | `5.3.0` | N/A (cli_error) | `-` | 28 | `[6, 8]` | `empty (root unscored)` | 0 | 2 | No |
| `lodash` | `4.18.1` | N/A (cli_error) | `-` | 0 | `[0, 0]` | `empty (root unscored)` | 0 | 0 | No |
| `axios` | `1.23.0` | 6.9 | `2026-12-26T17:48:24Z / v5.7.0` | 3 | `[0, 1]` | `[0, 1]` | 0 | 1 | Yes (expand first) |
| `chalk` | `6.0.1` | 4.2 | `2026-12-26T17:49:51Z / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `commander` | `15.1.0` | 8.2 | `2026-12-26T17:50:08Z / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `react` | `19.3.1` | 7.5 | `2026-12-26T17:50:28Z / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `zod` | `4.6.7` | 5.4 | `2026-12-26T17:50:52Z / v5.7.0` | 0 | `[0, 0]` | `[0, 0]` | 0 | 0 | No |
| `vitest` | `5.1.2` | 7.9 | `2026-12-26T17:51:18Z / v5.7.0` | 13 | `[2, 9]` | `[2, 9]` | 0 | 7 | No |

## Most Frequent Weak Checks (< 5/10 across scored roots + deps)

- `CII-Best-Practices`: 67
- `Branch-Protection`: 57
- `Fuzzing`: 55
- `SAST`: 39
- `Code-Review`: 37
- `Vulnerabilities`: 31
- `CI-Tests`: 28
- `Maintained`: 24
- `Pinned-Dependencies`: 24
- `Token-Permissions`: 21

## Shared Low-Scoring Dependencies (used by 2+ roots)

- `PyPI:typing-inspection` -> used by `fastapi`, `pydantic`

## Low-Scoring Direct Dependencies Detail

| Ecosystem | Root | Dependency | Version | Dep Score | Snapshot (Date / Ver) | Version Match | Dep OSV Vulns | Repo |
| :--- | :--- | :--- | :--- | ---: | :--- | :--- | ---: | :--- |
| PyPI | `fastapi` | `typing-inspection` | `0.4.5` | 4.8 | `2026-12-26T17:33:29Z / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/pydantic/typing-inspection` |
| PyPI | `pytest` | `colorama` | `0.4.6` | 4.3 | `2026-12-26T17:36:02Z / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/tartley/colorama` |
| PyPI | `pydantic` | `typing-inspection` | `0.4.5` | 4.8 | `2026-12-26T17:33:29Z / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/pydantic/typing-inspection` |
| npm | `express` | `cookie-signature` | `1.2.2` | 3.1 | `2026-12-26T17:42:21Z / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/visionmedia/node-cookie-signature` |
| npm | `express` | `debug` | `4.4.3` | 3.4 | `2026-12-26T17:42:31Z / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/debug-js/debug` |
| npm | `express` | `depd` | `2.0.0` | 3.3 | `2026-12-26T17:42:49Z / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/dougwilson/nodejs-depd` |
| npm | `express` | `escape-html` | `1.0.3` | 3.0 | `2026-12-26T17:43:07Z / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/component/escape-html` |
| npm | `express` | `merge-descriptors` | `2.0.0` | 3.8 | `2026-12-26T17:44:13Z / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/sindresorhus/merge-descriptors` |
| npm | `express` | `once` | `1.4.0` | 2.9 | `2026-12-26T17:44:49Z / v5.7.0` | `N/A (root unscored)` | 0 | `github.com/isaacs/once` |
| npm | `vitest` | `expect-type` | `1.4.0` | 4.6 | `2026-12-26T17:54:50Z / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/mmkal/expect-type` |
| npm | `vitest` | `obug` | `3.0.0` | 4.1 | `2026-12-26T17:55:21Z / v5.7.0` | `Same (v5.7.0)` | 0 | `github.com/sxzz/obug` |

**Scorecard version mismatches across all scored root-dependency pairs:** 0 (PyPI: 0), (npm: 0)

## Honest Limitations

- **Small hand-picked sample:** 16 popular packages (8 PyPI + 8 npm) only — not representative of full ecosystems.
- **Depth 1 only:** Only direct runtime dependencies were checked (no transitive tree, no Syft/GUAC graph yet).
- **Latest release only:** Latest releases often have 0 public OSV advisories compared to older pinned versions in production.
- **Public API snapshots:** OpenSSF Scorecard REST API results reflect the most recent cached scan per repo, which may vary by date/version.
