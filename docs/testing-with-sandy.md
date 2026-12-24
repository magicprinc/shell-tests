# Test a shell with Sandy on Windows

[Sandy CLI](https://github.com/ahrvoje/sandy_cli/tree/v0.9997) runs a Windows process in an AppContainer. It is an optional tool, not a dependency of this benchmark. Use this extra pass to see whether a vetted native shell still works with limited file access and no network capabilities. Do not mix these results with the general ranking.

## Before the run

- Get Sandy and the candidate from their official releases. Verify the exact version, SHA-256, signature status and scan results before running them. An unsigned build or a clean scan is not proof of safety.
- Start PowerShell as a separate **standard local account**. Do not elevate Sandy. Use fresh scratch folders on a local NTFS drive, not a home folder or work repository.
- Keep the launcher TOML and logs outside the sandbox's writable work folder. Put the candidate and any verified runtime files it needs in a dedicated readable tools folder. Sandy still passes basic variables such as TEMP and USERPROFILE even when inheritance is off. Start the launcher with a test-only environment and no working profile data. The standard account needs permission to manage the ACLs Sandy will grant on those two scratch folders. Do not grant that access on a drive root or on real projects.

## Example: niubash smoke test

Create the folders first. The paths in this example are placeholders; change them to your own scratch folders. Put niubash in the tools folder, preserving the release layout if the shell needs it. Save the TOML outside the work folder as `appcontainer.toml`.

```toml
[sandbox]
token = 'appcontainer'
workdir = 'D:\shell-pilot\work'

[allow.deep]
execute = ['D:\shell-pilot\tools']
all = ['D:\shell-pilot\work']

[privileges]
loopback = false
stdin = false
clipboard_read = false
clipboard_write = false
child_processes = false

[environment]
inherit = false
pass = []

[limit]
timeout = 8
memory = 256
processes = 2
```

From the standard account:

```powershell
$sandy = 'D:\shell-pilot\launcher\sandy.exe'
$config = 'D:\shell-pilot\appcontainer.toml'
$log = 'D:\shell-pilot\niubash.log'
$shell = 'D:\shell-pilot\tools\niu.exe'
$probe = 'n=0; for ((i=0;i<1000;i++)); do ((n+=i)); done; printf "%s\n" "$n"'

& $sandy --status --json
& $sandy --dry-run -c $config -x $shell -c $probe
if ($LASTEXITCODE -ne 0) { throw 'Sandy config check failed.' }

& $sandy -q -c $config -l $log -x $shell -c $probe
$runExit = $LASTEXITCODE
& $sandy --status --json
if ($runExit -ne 0) { throw "Probe failed: $runExit. Check the Sandy log." }
```

Expected stdout: `499500`, followed by a newline. Compare the same command under the same standard account without Sandy. Extend the sandbox run one case at a time: check stdout, stderr, exit code and scratch file contents against the baseline. For tests that need to create subprocesses, use a separate config with `child_processes = true` and an explicit, small process cap. Keep the network capabilities absent. Do not pass `sandy.exe` as `--shell` to the current Python runner: Sandy has different launch arguments.

Check Sandy status and the scratch ACLs after the run. Do not use global `--cleanup` as a routine test step on a working PC. In Sandy 0.9997, a child returning 130 and a watchdog timeout both return 130; use the log's `EXIT_CLASS` to tell them apart.

## What we verified

- **Windows 10 22H2 x64, Sandy 0.9997 and niubash 1.5.8:** six checks matched the reference, including arithmetic, local file I/O and pipeline behavior. A separate native probe could write in scratch but could not read the protected canary outside it. No Sandy task, transient profile or added AppContainer ACL was left in the scratch folders checked after normal cleanup.
- **Git Bash:** the same staged Git Bash ran under the standard account outside AppContainer, but its MSYS2 runtime received `ACCESS_DENIED` inside AppContainer before the Bash command ran. Keep Git Bash outside Sandy as the reference for this setup. See [the compatibility report](https://github.com/ahrvoje/sandy_cli/issues/3).
- **Gradle and other toolchains:** this smoke test does not establish sandbox support. A cold Wrapper can download its distribution before Gradle's offline mode applies. A single-use [Gradle daemon](https://docs.gradle.org/current/userguide/gradle_daemon.html#sec:disabling_the_daemon) can still need local TCP with `--no-daemon`. Use a verified pinned distribution in scratch and compare native and candidate launchers before attributing a failure to the shell.
