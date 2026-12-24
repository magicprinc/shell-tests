# Test suites from the shell authors

Our score uses the same scripts for each shell. Tests made for one project can cover useful cases, but their results do not always mean the same thing as Bash compatibility. We keep them separate.

| Project | Source | Use here |
|---|---|---|
| sill | [Public conformance tests](https://github.com/lemonadesaltbagel/sill-bash-tests) and [v0.6.4 case file](https://github.com/lemonadesaltbagel/sill/blob/v0.6.4/tests/conformance/cases.py) | Ran the same reviewed 64-case subset on the three releases and GNU Bash. Use `--sill-upstream` with the reviewed source directory. Our wrapper does not download source. |
| brush | [Compatibility cases at v0.5.0](https://github.com/reubeno/brush/tree/c10a42388bced8949a905fb784040ca31eb1ae93/brush-shell/tests/cases/compat) | Read the tagged tests and wrote 8 small cases for this benchmark. Ran them on all four shells and GNU Bash; 7 are scored and 1 is an observation. See [the cases](../tests/matrix_upstream_brush.py) and [case references](../tests/contracts.json). The upstream suite itself was not run. |
| wbsh | [Differential tests, v1.2.2](https://github.com/tomas-trachta/wbsh/tree/v1.2.2/tools/difftest) and [speed tests](https://github.com/tomas-trachta/wbsh/tree/v1.2.2/tools/bench) | Read the author tests and independently wrote safe cases for associative namerefs, inherited errexit, noclobber, and loop control. We did not run all 470 scripts from this release. |
| niubash / rubash | [niubash test tiers](https://github.com/unixwin/niubash/blob/v1.5.8/docs/test-tiers.md), [rubash differential cases](https://github.com/unixwin/rubash/tree/4baeefabb85c/tests/difftest/cases) and [GNU Bash runner notes](https://github.com/unixwin/rubash/blob/4baeefabb85c/docs/bash-upstream-tests.md) | Read the tests and independently wrote safe cases for nested substitutions, alias scope, printf escapes, and readonly namerefs. The full harness needs a source build or has broader shell and file operations, so it was not run on the working PC. |

The new independently written cases are in [matrix_extras.py](../tests/matrix_extras.py). The reviewed sill allowlist is in [upstream_safe.py](../tests/upstream_safe.py). To run it in the main tool, first obtain the exact source discussed in [the protocol](protocol.md):

```powershell
python .\benchmark.py --shell 'sill=C:\path\to\bash.exe' --bash-flags sill --suite core --sill-upstream 'C:\scratch\sill\tests\conformance'
```

Do not run a vendor's full suite in a worktree without review. Some upstream tests assume they may remove files from the current folder, inspect host processes, access the network, or start interactive programs. Those checks belong in a separate disposable environment.
