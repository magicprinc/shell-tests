# Shell Tests for Windows Coding Agents

Can a faster Windows shell replace Git Bash for coding agents without changing what a command does? We test portable builds with the same scripts. A good shell should run the right tool, preserve data, and give a clear error when it cannot do what we asked.

## The shells

| Project | What we liked |
|---|---|
| [sill](https://github.com/lemonadesaltbagel/sill) | A native Windows Bash-oriented runtime built for coding agents. Its native argument handling kept API routes literal, avoiding a common MSYS path rewrite. It also ships useful CLI tools and publishes its own test suite. |
| [niubash](https://github.com/unixwin/niubash) | A native Bash-compatible shell with strong results on ordinary Bash semantics. Release 1.5.8 handled the critical expansion, Unicode, and background cases in our general matrix. |
| [wbsh](https://github.com/tomas-trachta/wbsh) | A compact native shell with the fastest measured launches on this machine. It passed all 62 assertions in the initial compatibility matrix. |
| [brush](https://github.com/reubeno/brush) | The upstream Rust shell that sill builds on. It starts quickly and is the useful baseline for seeing what sill adds on Windows. |
| [Git for Windows](https://gitforwindows.org/) | The reference, not a ranked candidate. Familiar script behavior remains valuable even when a native shell is quicker. |

Thanks to the maintainers for making these experiments possible and for documenting trade-offs. Reproductions and corrections are welcome.

## What we run

```mermaid
flowchart LR
    A["Verified portable releases"] --> B["Same synthetic fixtures"]
    B --> C["Bash semantics and Windows arguments"]
    B --> D["Pipelines and real toolchains"]
    B --> E["Sequential launch timings"]
    C --> F["Score behavior; log exceptions"]
    D --> F
    E --> G["Report timing separately"]
```

- **Shell semantics:** quoting, UTF-8 paths, arrays, expansion, startup files, redirection, globbing, and jobs.
- **Agent workflows:** Git paths, Python CLI and venv, Node and npm, PowerShell with byte-for-byte binary streams, Groovy, offline JBang and Gradle.
- **Launcher choices:** which executable is actually selected, when a Windows batch file shadows an extensionless shell script, and whether a nested `bash` picks the intended executable.
- **Controls:** compare stdout and exit status; retain stderr for diagnosis. Dedicated binary tests assert exact data. We separate known Windows differences, broken fixtures and missing coverage from confirmed defects.

## Results: Windows 10, 2026-12-24

| Metric | niubash 1.5.8 | wbsh 1.2.2 | sill 0.6.4 | brush 0.5.0 | Git Bash reference |
|---|---:|---:|---:|---:|---:|
| Main test suites | 207/210 | 206/210 | 184/210 | 171/210 | 204/210 |
| Extra Bash checks | 34/34 | 32/34 | 30/34 | 24/34 | 34/34 |
| Cases inspired by brush | 14/14 | 14/14 | 14/14 | 14/14 | 14/14 |
| **General total** | **255/258** | **252/258** | **228/258** | **209/258** | 252/258 |
| Safe sill author subset (separate) | 98/126 | 102/126 | 126/126 | 25/126 | 90/126 |
| Median empty launch, ms | 38.7 | **22.5** | 29.5 | 24.1 | 51.3 |

✅ 2 = expected behavior. ◐ 1 = verified partial behavior or alternate invocation. ❌ 0 = failure or incorrect output. — = unscored observation or invalid fixture. The author suite reflects sill's portability and packaging goals and uses a minimal PATH; don't combine its score with the general ranking. A single PC and these exact builds are not the whole Windows ecosystem.

**Takeaway:** try **niubash** first when Bash correctness on these workflows matters more than a few milliseconds. Try **wbsh** first for quick launches; check the default JBang launcher and nested Bash in your setup. **sill** is strong on native argument passing and its portable tool bundle, but the tested release has more Bash behavior gaps. Keep Git Bash on hand until your own scripts pass. See [all 202 rows of scores](results/2026-12-24/windows-10-five-shells.csv) and [the brush follow-up](results/2026-12-24/brush-follow-up.md). Brush is a useful engine baseline; its Windows release is marked experimental. The difference between current brush 0.5.0 and sill, which includes brush 0.4.0, is not a pure measurement of fork changes.

## Quick start

1. Download portable builds from the linked maintainers; check published hashes, signatures and malware scanning. Use a disposable working directory, not an existing project. Run under a separate standard user with no access to work files or secrets. Use a disposable Windows VM for unreviewed full suites.
2. Pass the full path to each shell. Use `--bash-flags NAME` for sill or GNU Bash; leave it off for portable niubash or wbsh. The output folder must be new.

```powershell
python .\benchmark.py --shell 'sill=C:\path\to\bash.exe' --bash-flags sill --shell 'wbsh=C:\path\to\wbsh.exe' --out .\trial
```

3. Open `trial/report.md`. For a failing test, it shows the command, expected and actual output, exit code, and a link to the rule when one exists. Add `--speed` to measure launch time after the tests, or use `--suite core` for a quick check. See [the full guide](docs/protocol.md), [author suites](docs/author-suites.md), and [what we retested from the original reports](docs/legacy-coverage.md).

## Friends of the project

- [Sandy CLI](https://github.com/ahrvoje/sandy_cli) is a small Windows AppContainer launcher that complements this benchmark. Thanks to its author for making process isolation easy to test from the command line. See [Testing with Sandy](docs/testing-with-sandy.md) for a separate, optional run.

## Useful resources

- [GNU Bash manual: simple command expansion](https://www.gnu.org/software/bash/manual/html_node/Simple-Command-Expansion.html) — reference for expansion and redirection order.
- [MSYS2 filesystem paths and argument conversion](https://www.msys2.org/docs/filesystem-paths/) — explains the native Windows boundary.
- [sill's public Windows Bash tests](https://github.com/lemonadesaltbagel/sill-bash-tests) — the upstream suite and complementary benchmarks.
- [brush](https://github.com/reubeno/brush) — a related Bash-compatible interpreter; not independently ranked here.
- [Original niubash findings](https://github.com/unixwin/niubash/issues/993), [wbsh findings](https://github.com/tomas-trachta/wbsh/issues/291), and [sill test discussion](https://github.com/lemonadesaltbagel/sill/issues/15) — starting points for fixes and retesting.
