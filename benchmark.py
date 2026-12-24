"""Run the Windows shell suites and explain every failing assertion."""

import argparse
import ast
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


TEST_DIR = Path(__file__).resolve().parent / "tests"
SUITE_SCRIPTS = {
    "core": "matrix.py",
    "pipelines": "matrix_deep_final.py",
    "toolchains": "matrix_tools.py",
    "extras": "matrix_extras.py",
    "brush-source": "matrix_upstream_brush.py",
}


def shell_spec(value):
    """Treat the executable as a path, never as a fragment of shell code."""
    name, separator, raw_path = value.partition("=")
    if not separator or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name):
        raise argparse.ArgumentTypeError("Use NAME=ABSOLUTE_EXE_PATH.")
    path = Path(raw_path)
    if not path.is_absolute() or path.suffix.lower() != ".exe" or not path.is_file():
        raise argparse.ArgumentTypeError(f"Expected an existing absolute .exe path: {raw_path}")
    return name, path.resolve()


def reproduction_commands(script):
    """Read the case data without importing a runner that would run its tests."""
    tree = ast.parse(script.read_text(encoding="utf-8"))
    for statement in tree.body:
        if not isinstance(statement, ast.Assign):
            continue
        if not any(isinstance(target, ast.Name) and target.id == "CASES" for target in statement.targets):
            continue
        value = statement.value
        cases = ast.literal_eval(value) if isinstance(value, ast.List) else json.loads(ast.literal_eval(value.args[0]))
        return {name: command for _, name, command, *_ in cases}
    return {}


def run_suite(name, executable, suite, output, bash_flags=False, speed=False):
    """Reuse the individual runner so standalone and combined runs agree."""
    script = TEST_DIR / SUITE_SCRIPTS[suite]
    result = output / f"{name}-{'speed' if speed else suite}.json"
    command = [sys.executable, str(script), "--shell", str(executable), "--name", name,
               "--dest", str(result)]
    if bash_flags:
        command.extend(["--flags", "--noprofile --norc"])
    if speed:
        command.extend(["--mode", "speed"])
    print(f"Running {name}: {'speed' if speed else suite}", flush=True)
    completed = subprocess.run(command, cwd=output, check=False)
    if completed.returncode != 0 or not result.is_file():
        return {"error": f"Runner exited with status {completed.returncode}; see console output."}
    return json.loads(result.read_text(encoding="utf-8"))["cases"]


def preview(value, limit=500):
    """Avoid huge Markdown dumps from binary/stderr stress cases."""
    text = json.dumps(value, ensure_ascii=False)
    return text if len(text) <= limit else text[:limit] + "… (see JSON)"


def write_report(output, data, speed_data, author_data):
    lines = ["# Windows shell benchmark", "",
             "Assertions are evaluated against the expectations in the fixture. "
             "An observation is not a pass. Raw stdout, stderr, status, and timing samples are in the adjacent JSON files.", "",
             "| Shell | Suite | Pass | Different | Error | Observation |",
             "|---|---|---:|---:|---:|---:|"]
    failures = []
    contracts = json.loads((TEST_DIR / "contracts.json").read_text(encoding="utf-8"))
    for name, suites in data.items():
        for suite, cases in suites.items():
            if "error" in cases:
                failures.append(f"### {name} / {suite}\n\n{cases['error']}\n")
                continue
            states = [case["state"] for case in cases.values()]
            counts = [states.count(state) for state in ("pass", "different", "error", "observation")]
            lines.append(f"| {name} | {suite} | " + " | ".join(map(str, counts)) + " |")
            commands = reproduction_commands(TEST_DIR / SUITE_SCRIPTS[suite])
            for case_name, case in cases.items():
                if case["state"] not in ("different", "error"):
                    continue
                failures += [f"### {name} / {suite}: {case_name}", "",
                             f"- Expected exit status: {preview(case.get('expected_rc'))}",
                             f"- Observed exit status: {preview(case.get('rc'))}",
                             f"- Expected stdout: {preview(case.get('expected'))}",
                             f"- Observed stdout: {preview(case.get('out'))}",
                             f"- Observed stderr: {preview(case.get('err'))}"]
                contract = contracts.get(case_name)
                if contract:
                    url = contract["url"]
                    basis = contract["basis"]
                    failures.append(f"- Reference: [{basis}]({url})" if url.startswith("https://")
                                    else f"- Reference: {basis}")
                if "error" in case:
                    failures.append(f"- Runner error: {case['error']}")
                if case_name in commands:
                    failures += ["", "Fixture command (run via the same suite, not against a worktree):",
                                 "", "```bash", commands[case_name], "```"]
                failures.append("")
    if speed_data:
        lines += ["", "## Launch timings", "", "| Shell | Test | Median (ms) |",
                  "|---|---|---:|"]
        for name, cases in speed_data.items():
            for case, values in cases.items():
                if isinstance(values, dict) and "median" in values:
                    lines.append(f"| {name} | {case} | {values['median']} |")
    if author_data:
        lines += ["", "## Optional sill author suite (separate scores)", "",
                  "| Shell | Pass | Fail | Invalid fixture |", "|---|---:|---:|---:|"]
        versions = author_data["meta"]["versions"]
        for name in versions:
            passed = failed = invalid = 0
            for case_name, cases in author_data["results"].items():
                result = cases.get(name)
                if result is None:
                    continue
                if case_name == "enc-subst-ansi" and "UnicodeEncodeError" in result.get("stderr", ""):
                    invalid += 1
                elif result["pass"]:
                    passed += 1
                else:
                    failed += 1
            lines.append(f"| {name} | {passed} | {failed} | {invalid} |")
    lines += ["", "## Differences and errors", ""] + (failures or ["No failed assertions."])
    (output / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shell", action="append", required=True, type=shell_spec,
                        help="Repeat NAME=ABSOLUTE_EXE_PATH for each shell.")
    parser.add_argument("--bash-flags", action="append", default=[], metavar="NAME",
                        help="Use --noprofile --norc for this shell. Repeat if needed.")
    parser.add_argument("--suite", action="append", choices=SUITE_SCRIPTS,
                        help="Repeat to select specific suites; default runs all suites.")
    parser.add_argument("--speed", action="store_true", help="Run sequential timings after functional tests.")
    parser.add_argument("--sill-upstream", type=Path, metavar="REVIEWED_SOURCE_DIR",
                        help="Also run the pinned, reviewed sill author subset. Never downloads code.")
    parser.add_argument("--out", type=Path, help="New directory for outputs. Default: create one under TEMP.")
    args = parser.parse_args()
    if os.name != "nt":
        parser.error("These fixtures are for Windows.")
    names = [name for name, _ in args.shell]
    if len(set(names)) != len(names) or not set(args.bash_flags) <= set(names):
        parser.error("Shell names must be unique; --bash-flags must refer to a declared shell.")
    if args.out:
        output = args.out.resolve()
        output.mkdir(parents=True, exist_ok=False)
    else:
        output = Path(tempfile.mkdtemp(prefix="windows-shell-benchmark-")).resolve()

    # Build and timing runs are intentionally sequential on the same host.
    data = {}
    for name, executable in args.shell:
        data[name] = {suite: run_suite(name, executable, suite, output, name in args.bash_flags)
                      for suite in args.suite or SUITE_SCRIPTS}
    speed_data = {name: run_suite(name, exe, "core", output, name in args.bash_flags, speed=True)
                  for name, exe in args.shell} if args.speed else {}
    author_data = {}
    if args.sill_upstream:
        author_output = output / "sill-author-subset.json"
        command = [sys.executable, str(TEST_DIR / "upstream_safe.py"), "--upstream",
                   str(args.sill_upstream.resolve()), "--dest", str(author_output)]
        for name, exe in args.shell:
            command.extend(["--shell", f"{name}={exe}"])
        subprocess.run(command, cwd=output, check=True)
        author_data = json.loads(author_output.read_text(encoding="utf-8"))
    write_report(output, data, speed_data, author_data)
    print(f"Report: {output / 'report.md'}")


if __name__ == "__main__":
    main()
