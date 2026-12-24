# JVM tools in Sandy: four Windows shells
**Independent evidence review, 24 December 2026.** This is a compatibility result, not a security certification or a speed ranking.

Windows 10 22H2 x64 (19045.6456), Sandy 0.9997; BellSoft JDK 25.0.5.1+5-LTS, Gradle 9.9.4, Groovy 6.0.2, JBang 0.145.0, legacy SDKMAN 5.24.1. The processes ran under a non-admin test account.

## Restricted Token: Low integrity, strict
The work folder and a dedicated temp folder allowed new files at Low integrity. A pass below means the output or artifact was observed as well as a successful exit. The four shell scripts' final exit codes alone would hide failed checks.

| Check | niubash 1.5.8 | wbsh 1.2.2 | sill 0.6.4 | brush 0.5.0 | Git Bash |
|---|---|---|---|---|---|
| Run Java class with a spaced argument | Pass | Pass | Pass | Pass | Not run here |
| Create JAR, then list manifest and class | Pass | Pass | Pass | Pass | Not run here |
| Run local offline Gradle task by command name | Pass | Pass | Pass | Pass | Not run here |
| Invoke Gradle by the full extensionless launcher path | Blocked in helper startup | Pass | Pass | Pass | Not run here |
| Run Groovy script (name and extensionless path) | Pass | Pass | Pass | Pass | Not run here |
| Run JBang source offline (name and extensionless path) | Pass | Pass | Pass | Pass | Not run here |
| Offline SDKMAN: select candidate, then run Java from its JAVA_HOME | Pass | Pass | Failed | Pass | Not run here |
| SDKMAN automatic attempt to create persistent current link | Absent | Absent | Absent | Absent | Not run here |

**SDKMAN:** The focused run removed the inherited JAVA_HOME first. On sill, sdk use returned 0 but left JAVA_HOME unset (test code 71). The other three selected the requested candidate and ran Java 25.0.5.1 from it. The fixture used a staged JDK and offline SDKMAN scripts, not a live install. The link was not present after the automatic attempt; permission errors were recorded. The suite did not run a separate sdk default check or establish persistence across sessions. This alone is not a sill defect report.

**Gradle:** Missing helpers in the initial niubash test were a fixture problem. In the follow-up, command lookup found the staged Git for Windows cygpath and xargs. Both reported “couldn't create signal pipe, Win32 error 5.” The Gradle launcher failed with both drive-letter and MSYS-style JAVA_HOME. The same cygpath binary started outside Sandy as the test user but failed when launched directly inside Restricted Low without niubash. This isolates a helper startup failure in this profile, not a niubash quoting or path bug. It does not validate path conversion by a relocated helper bundle. A passing Gradle task, even with an extensionless path, does not by itself prove which sibling launcher ran.

## AppContainer is a separate result
Direct JDK controls in AppContainer could write ordinary scratch files, but legacy java.io.File.createTempFile hit a denied drive-root query; the JAR command failed. Recorded process traces support the denied access. Under Restricted Low, unlabeled scratch could not create a fresh file; labeling only the test work and temp folders restored direct JAR creation and the offline Gradle task. These are not four complete AppContainer workload runs. Do not copy Restricted Low results into AppContainer cells or assume equal network isolation.

## How to repeat the checks
Use separate empty work/temp directories and per-tool caches for each shell and mode. Use the same tool versions; seed offline dependencies. Compile the small Java probe in setup and record that fact. Inside each shell:
1. Run java -cp . Probe 'a b'; expect JAVA_OK|a b. Run jar cf probe.jar Probe.class and jar tf probe.jar; require a new archive containing META-INF/MANIFEST.MF and Probe.class.
2. Run gradle --offline --no-daemon --no-watch-fs --console=plain -q probe; require GRADLE_OK from the task. Repeat using the full extensionless launcher path. Run groovy Probe.groovy 'a b' and jbang --offline Probe.java 'a b'; require their script output. The original JBang source and Java class shared an output marker; use distinct names and markers in future runs.
3. For SDKMAN, use an LF-only fixture with its expected directories. Source its init script; unset JAVA_HOME; run sdk use java 25.0.5.1+5-librca. Check the selected candidate path, then run its bin/java.exe. For persistence, use sdk default in a **separate** test, inspect the Windows link target, and check a fresh shell.
4. Save each case's exit code, output, launcher and artifacts. Test CREATE_NEW rather than overwriting old files. Record the workload and Sandy CLI exit codes separately. To test launcher preference, use two harmless sibling launchers with distinguishable output; tool output alone is not that proof.

**Not established by this matrix:** Git Bash parity, relative speed, a mirrored four-shell AppContainer run, live SDKMAN downloads, persisted SDKMAN selection, or the cause of the sill result independent of Sandy. The baseline, follow-up control and mode gaps are not failures to score against a shell.