# Crosswalk of the original reports

This is a checklist, not a reconstruction of the unavailable DeepSeek Harness history. Runs used niubash 1.5.8, wbsh 1.2.2, sill 0.6.4 and Git for Windows GNU Bash 5.3.20 unless stated otherwise. "Not run" means an open coverage gap, not a pass. Sources: [niubash #993](https://github.com/unixwin/niubash/issues/993), [#984](https://github.com/unixwin/niubash/issues/984), [wbsh #291](https://github.com/tomas-trachta/wbsh/issues/291), [gash #30](https://github.com/hex2f/gash/issues/30).

## niubash #993: main points

| Point | Current result |
|---|---|
| 1. `set -u` with assignment inside expansion | Passed on all four in the core suite. The original niubash failure did not reproduce. |
| 2. `cmd //c` | Native `cmd /c` works in niubash. Legacy `//c` opens a prompt in niubash; documented in the original discussion. wbsh passed the core form but differed in a follow-up command shape. Git Bash and sill support the tested double-slash form. |
| 3. File permissions | **niu still reports `stat=644` yet `test -x` succeeds** on an ordinary text file, including with builtin test and with both physical/junction path spellings. wbsh and Git Bash rejected it correctly. sill reported a different mismatch between `ls` and `stat`; do not infer general Unix permission equivalence on any shell. |
| 4. `command -v` / `type -p` | niu returned an actual path for external cat; sill and wbsh have different builtin inventories, so bare builtin names are not equivalent to losing an external program path. |
| 5. `/dev` | niu head from zero, dd from zero, and head from urandom each produced 8 bytes; writing to full failed. GNU did the same. wbsh read cases succeeded but the isolated full-device write exited zero. sill lacked these device cases in the probe. `/dev/null` passed in the core suite. |
| 6. `pwd -W` | niu and GNU Bash provide a forward-slash Windows form; wbsh returned a native backslash form; sill rejects the option. |
| 7. Path spelling and symlink | Relative link target matched on all four. Under a Windows junction, niu/wbsh canonicalized through the physical drive, sill used native backslashes, and GNU Bash preserved the logical drive in the tested command. This is not proof every path API returns the same spelling. |
| 8. Quoted paths and argv conversion | Tested literal Windows path, POSIX drive path, and embedded `--prefix`. niu uses a backslash-native form for an existing POSIX drive path, sill/GNU use forward slashes; niu/sill left embedded prefix literal in the probe. This is a different contract from MSYS conversion. |
| 9. SSH identity path | `ssh -G` with a synthetic existing identity and POSIX drive path worked for all four; sill forwarded the existing path in native form. niu picked Git's SSH on this host. Windows OpenSSH fallback, keys, server connection and authentication were **not run**. |
| 10. Tool provenance | Rechecked lookup of tar, ssh/scp/sftp/ssh-keygen/ssh-add, curl, unzip/zip, gzip/bzip2/perl/mount and xz. niu xz was absent in this setup and several tools could fall back to Git's tree. Exact package and PATH order, not the shell label, decide the executable. |
| 11. `COMSPEC` | Uppercase COMSPEC present for all four in fresh probes. |
| 12. Launcher priority | All three alternatives selected a same-directory `.bat/.cmd` ahead of the extensionless script; GNU Bash chose the extensionless script. Verified on a fixture and Groovy/JBang paths. Plain Groovy launch and Unicode pipeline worked on all four with native backslash `JAVA_HOME`, but the Groovy BAT path lost an ampersand in niu and timed out in bounded sill/wbsh controls. Explicit Git Bash `groovy.bat` reproduced the argument loss; it is not unique to niu. [sill #16](https://github.com/lemonadesaltbagel/sill/issues/16) proposes a compatibility mode. |

## niubash #993: smaller items

| Point | Current result |
|---|---|
| S1. Array inventory | niu/wbsh/GNU listed GROUPS and PIPESTATUS in the targeted enumeration; sill did not. Actual PIPESTATUS after a pipeline passed on all. |
| S2. Drive root spelling | niu/GNU `/c`, sill `C:/`, wbsh `/c/` in this drive-root test. |
| S3. uname | niu MSYS persona, sill and wbsh Windows/MINGW profiles, GNU Bash MSYS runtime value; exact strings are intentionally compared separately, not called crashes. |
| S4. Command-line length | Large native command failed with rc126 in niu/sill/GNU and an argument-length diagnostic; wbsh used localized filename-too-long wording. The 8 KB positive control passed. |
| S5. `ps -W` | Passed in niu/GNU; rejected in sill and wbsh. Exit from the consumer of a pipe cannot be used to judge ps success. |
| S6. Git version suffix | niu still reported the `.niugit` suffix in its supplied Git; the other profiles selected system Git in the probe. |
| S7. `.exe` suffix in tool discovery | niu/GNU omitted it; sill/wbsh retained it in the observed path form. |
| S8. Bindings and shopt | Noninteractive registry: niu 176, GNU 177, wbsh 109, sill 0. Only GNU accepted `completion_strip_exe`. **Actual interactive Tab/Ctrl+C behavior not run.** |
| S9. Empty-file stat classification | All returned regular empty file. |
| S10. `cp -n` | All returned success; niu alone emitted the warning in this probe. |
| S11. Maven home | Same Maven version; niu displayed canonical SDKMAN home, the other launchers the junction spelling. |

[#984](https://github.com/unixwin/niubash/issues/984) refers to [gash #30](https://github.com/hex2f/gash/issues/30). Its main areas were explicitly covered: PATH-resolved extensionless script identity passed; native tool precedence differs, with niu bundling its own nested Bash while unspecialized sill/wbsh portable PATH selected the System32 WSL launcher; `complete -F/-p` registration worked. `type -a` listed multiple matches and the small timeout command passed. The original 71-case gash corpus, interactive PTY/Tab/Ctrl+C and double-prompt cases were not available as a complete rerun.

## wbsh #291: eight points

| Point | Current result |
|---|---|
| 1. `$(<file)` | Content, empty file, and trailing LF controls matched GNU Bash, sill and niu. SDKMAN itself was not run. |
| 2. `-c` without `-r` | Plain `-c` ran the command, not the AST; the old symptom is gone. |
| 3. `nullglob` and bare `[` | False is 1, true and file condition are 0. No accidental command execution in the benign fixture. All four passed. |
| 4. `NO_PROXY` and WinHTTP | **Partial.** Source no longer forwards the raw list to WinHTTP. Local HTTP flags with unset, IPv6 and CIDR entries did not reproduce error 87; the traffic reached the origin directly. The original HTTPS-through-proxy configuration was **not run**. |
| 5. `$0` and script path forms | Relative, absolute Windows, absolute POSIX all executed; the typed spelling was retained. All four passed. |
| 6. Identity variables | Default uname was MINGW64_NT; OSTYPE, UID, EUID, HOSTNAME and SHLVL were populated. The old empty-variable/default uname issue did not reproduce; simulated BASH_VERSION still differs from GNU. |
| 7. Native batch over extensionless launcher | Reproduced on all three substitutes; GNU Bash selected the extensionless file. See niubash §12 above. JBang via wbsh's default .cmd path gave Cyrillic mojibake; Git Bash explicitly invoking the same .cmd also reproduced it. |
| 8. Utility flags | wbsh passed `tar --version`, `wget --version`, `unzip -v`; niubash/GNU also passed. sill's BusyBox unzip rejected `-v`. |

Maintainer follow-up probes passed for `ulimit -n`, `env python`, `env -S`, `/bin/echo`, non-shell shebangs, unset before shebang, and five login-flag spellings. `/usr/bin/env bash` found a Bash command, but that command was the System32 launcher in the tested portable PATH. Tested local Gradle offline compilation and execution, not the historical `./gradlew --version` wrapper or OMP harness.

## Scope gaps

No production SSH, proxy credentials, real work repositories, SDKMAN switching, destructive symlink-tree operations, full historical coreutils matrix, full DeepSeek Harness history, or interactive PTY checks. The reproducible automated score in the CSV is intentionally separate from this legacy crosswalk: some items overlap existing cases and would otherwise be counted twice.
