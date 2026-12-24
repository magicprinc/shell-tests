# brush 0.5.0: Windows follow-up

Releases: [brush 0.5.0](https://github.com/reubeno/brush/releases/tag/brush-shell-v0.5.0), sill 0.6.4, niubash 1.5.8, wbsh 1.2.2, and Git for Windows GNU Bash 5.3.20. Host: Windows 10 22H2 x64, build 19045.6456. This is a fixed report for these builds, not a ranking of current development branches.

| Block | niubash | wbsh | sill | brush | Git Bash |
|---|---:|---:|---:|---:|---:|
| Main test suites | 207/210 | 206/210 | 184/210 | 171/210 | 204/210 |
| Extra Bash checks | 34/34 | 32/34 | 30/34 | 24/34 | 34/34 |
| New brush-source checks | 14/14 | 14/14 | 14/14 | 14/14 | 14/14 |
| **General total** | **255/258** | **252/258** | **228/258** | **209/258** | 252/258 |
| Separate sill author subset | 98/126 | 102/126 | 126/126 | 25/126 | 90/126 |
| Median shell start, ms | 38.7 | **22.5** | 29.5 | 24.1 | 51.3 |

2 = expected result, 1 = a tested alternate command or partial behavior, 0 = failure, NA = observation or an invalid input fixture. Git Bash is a reference, not a ranked candidate. See the [202-row CSV](windows-10-five-shells.csv). The sill author subset uses a minimal PATH and measures the shipped bundle as well as the shell. Do not mix it into the general ranking. Its CP1251 fixture with an unencodable sample is excluded for all shells.

The new block has 8 cases based on the brush 0.5.0 compatibility sources. Seven meet their expected outcome in all shells. The qualified `.cmd` lookup is recorded but not scored. A failed parameter expansion in a pipeline must fail the left stage without stopping the outer shell; the test does not require the same nonzero number. Details and source links are in [the test file](../../tests/matrix_upstream_brush.py) and [the reference list](../../tests/contracts.json).

## Where to improve

- **niubash:** the strongest general score here. Close the gap between `stat` and `test -x` on plain files and offer a way to prefer Bash scripts over batch files.
- **wbsh:** the fastest start and strong pipeline results. The default `.cmd` choice affected Unicode in the JBang example; the same `.cmd` also failed when called explicitly from Git Bash. Preserve a documented way to select the extensionless script.
- **sill:** strong native arguments and Windows tool setup. Improve the silent Bash gaps (variable updates, recursive globbing and job status) and allow a Bash-first launcher policy.
- **brush:** quick startup. Windows work would benefit from native process substitution and script resolution. Ordinary nameref read/write is marked as a known gap in the tagged tests. BASH_ENV is already tracked in [#1130](https://github.com/reubeno/brush/issues/1130), and globstar in [#1581](https://github.com/reubeno/brush/issues/1581).

Two reproducible silent data errors in brush 0.5.0 were filed separately: [variable key in associative unset](https://github.com/reubeno/brush/issues/1844) and [declare -g with a shadowing local](https://github.com/reubeno/brush/issues/1845). Both were checked in three fresh processes per shell, and again by a different reviewer.

The official brush ZIP matched its SHA-256 and SHA-512. The Windows executable was not Authenticode-signed. Microsoft Defender completed a custom scan with no detection reported. No installation or host settings change was made. Full third-party suites were not run on the host. See [safe test setup](../../docs/protocol.md#where-to-run-tests).
