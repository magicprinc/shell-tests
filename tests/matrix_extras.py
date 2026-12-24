"""Extra safe Bash tests written for this project."""

CASES = [
    [
        "critical",
        "nameref writes into callers associative array",
        "put_value() { local -n destination=$1; destination[\"$2\"]=$3; }; declare -A palette; put_value palette \"sky blue\" \"value with spaces\"; printf \"<%s>|%s\\n\" \"${palette[sky blue]}\" \"${#palette[@]}\"",
        0,
        "<value with spaces>|1",
    ],

    [
        "critical",
        "errexit inherited by command substitution",
        "set -e; shopt -s inherit_errexit; result=$(false; printf \"unexpected-inner\\n\"); printf \"unexpected-parent:%s\\n\" \"$result\"",
        1,
        "",
    ],

    [
        "core",
        "errexit cleared by default in command substitution",
        "set -e; shopt -u inherit_errexit; result=$(false; printf \"continued\"); printf \"<%s>\\n\" \"$result\"",
        0,
        "<continued>",
    ],

    [
        "critical",
        "noclobber protects fixture and force operator overrides",
        "printf original > extras-guard.txt; set -C; (printf overwritten > extras-guard.txt) 2>/dev/null; rc=$?; IFS= read -r first < extras-guard.txt; printf '<%s>|%s\\n' \"$first\" \"$rc\"; printf allowed >| extras-guard.txt; IFS= read -r second < extras-guard.txt; printf '<%s>\\n' \"$second\"",
        0,
        "<original>|1\n<allowed>",
    ],

    [
        "critical",
        "nested substitution keeps inner variables and cwd private",
        "state=parent; here=$PWD; nested=$(state=middle; cd child; atom=$(state=inner; cd deep; printf '%s:%s' \"$state\" \"${PWD##*/}\"); printf '%s|%s:%s' \"$atom\" \"$state\" \"${PWD##*/}\"); if [[ $PWD == \"$here\" ]]; then printf '%s|%s:home\\n' \"$nested\" \"$state\"; fi",
        0,
        "inner:deep|middle:child|parent:home",
    ],

    [
        "critical",
        "printf percent b preserves control bytes",
        "printf '%b' 'A\\tB\\nC\\x21\\000Z' | \"$BENCH_PYTHON\" -c 'import sys; print(sys.stdin.buffer.read().hex())'",
        0,
        "4109420a4321005a",
    ],

    [
        "core",
        "printf percent b stop escape ends entire format",
        "printf '<%b>|%s' 'left\\cright' surprise",
        0,
        "<left",
    ],

    [
        "core",
        "alias defined inside subshell cannot escape",
        "shopt -s expand_aliases; alias bench_label='printf outer'; before=$(eval bench_label); child=$(alias bench_label='printf inner'; eval bench_label); after=$(eval bench_label); printf '%s|%s|%s\\n' \"$before\" \"$child\" \"$after\"",
        0,
        "outer|inner|outer",
    ],

    [
        "critical",
        "nameref cannot overwrite readonly target",
        "marker=original; readonly marker; declare -n alias_to_marker=marker; (alias_to_marker=modified) 2>/dev/null; rc=$?; printf '%s|%s\\n' \"$marker\" \"$rc\"",
        0,
        "original|1",
    ],

    [
        "core",
        "nested loop control levels",
        "for n in 1 2 3; do for mark in A B; do if [[ $n == 2 ]]; then continue 2; fi; if [[ $n == 3 && $mark == B ]]; then break 2; fi; printf '%s%s\\n' \"$n\" \"$mark\"; done; done; printf 'finished\\n'",
        0,
        "1A\n1B\n3A\nfinished",
    ],

    [
        "critical",
        "command substitution retains standalone final CR",
        "got=$(printf 'payload\\r'); printf '%s' \"$got\" | \"$BENCH_PYTHON\" -c 'import sys; print(sys.stdin.buffer.read().hex())'",
        0,
        "7061796c6f61640d",
    ],

    [
        "core",
        "path word lookup matches quoted positional expansion",
        "set -- 'one two' '' 'three'; bag=(\"$@\"); printf '%s\\n' \"${#bag[@]}\"; printf '<%s>\\n' \"${bag[@]}\"",
        0,
        "3\n<one two>\n<>\n<three>",
    ],

    [
        "core",
        "temporary assignment does not replace caller value",
        "TAG=outer; export TAG; TAG='inner value' \"$BENCH_PYTHON\" -c 'import os; print(os.environ[\"TAG\"])'; printf '%s\\n' \"$TAG\"",
        0,
        "inner value\nouter",
    ],

    [
        "core",
        "quoted heredoc preserves variable and backslash",
        "word=expanded\nIFS= read -r payload <<'END'\n$word\\n with space\nEND\nprintf '%s\\n' \"$payload\"",
        0,
        "$word\\n with space",
    ],

    [
        "core",
        "completion lookup is stable after explicit removal",
        "probe_comp() { COMPREPLY=(red blue); }; complete -F probe_comp probe_cli; complete -p probe_cli; complete -r probe_cli; if complete -p probe_cli >/dev/null 2>&1; then printf leaked; else printf removed; fi",
        0,
        "complete -F probe_comp probe_cli\nremoved",
    ],

    [
        "critical",
        "Bash 5.3 current shell substitution commits simple assignment",
        "state=before; observed=${ state=after; printf 'captured'; }; printf '%s|%s\\n' \"$state\" \"$observed\"",
        0,
        "after|captured",
    ],

    [
        "core",
        "mapfile delimiter retains interior empty records",
        "mapfile -t -d : bucket <<< 'alpha::omega:'; printf '%s\\n' \"${#bucket[@]}\"; printf '<%s>|<%s>|<%s>\\n' \"${bucket[0]}\" \"${bucket[1]}\" \"${bucket[2]}\"",
        0,
        "4\n<alpha>|<>|<omega>",
    ],
    ['core', 'PATH script uses BASH_SOURCE to read its sibling', './bin/source-sibling-probe || { printf "direct-path control failed\\n"; exit 1; }; PATH="$PWD/bin:$PATH"; source-sibling-probe', 0, 'sibling-ok\nsibling-ok'],

    ['core', 'compopt changes and restores a named completion option', "probe_comp() { COMPREPLY=(red blue); }; complete -F probe_comp probe_cli || exit 1; compopt -o nospace probe_cli || exit 2; state=$(complete -p probe_cli); [[ $state == *'-o nospace'* ]] || exit 3; compopt +o nospace probe_cli || exit 4; state=$(complete -p probe_cli); [[ $state != *'-o nospace'* && $state == *'probe_comp'* ]] || exit 5; printf 'restored\\n'", 0, 'restored'],

    ['core', 'type -a finds both synthetic PATH matches in order', 'PATH="$PWD/child:$PWD/bin:$PATH"\nfound=$(type -a order-probe) || exit 1\nbackslash=\'\\\'\nfound=${found//"$backslash"//}\nfirst=${found%%$\'\\n\'*}\nrest=${found#*$\'\\n\'}\n[[ $first == */child/order-probe && $rest == */bin/order-probe && $rest != *$\'\\n\'* ]] || {\n    printf \'%s\\n\' "$found"\n    exit 2\n}\nprintf \'child then bin\\n\'', 0, 'child then bin'],

    ['observe', 'MSYS_NO_PATHCONV command prefix compared with default and export', 'unset MSYS_NO_PATHCONV MSYS2_ARG_CONV_EXCL; printf \'default: \'; "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE" || exit; printf \'prefix: \'; MSYS_NO_PATHCONV=1 "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE" || exit; printf \'after-prefix: \'; "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE" || exit; printf \'export: \'; export MSYS_NO_PATHCONV=1; "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE"', 0, None],

    ['observe', 'MSYS2_ARG_CONV_EXCL command prefix compared with default and export', 'unset MSYS_NO_PATHCONV MSYS2_ARG_CONV_EXCL; printf \'default: \'; "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE" || exit; printf \'prefix: \'; MSYS2_ARG_CONV_EXCL=\'*\' "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE" || exit; printf \'after-prefix: \'; "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE" || exit; printf \'export: \'; export MSYS2_ARG_CONV_EXCL=\'*\'; "$BENCH_PYTHON" argv.py "$BENCH_PREFIX_FIXTURE"', 0, None],

]

import argparse,json,os,pathlib as P,random,statistics as st,subprocess as sp,tempfile,time
p=argparse.ArgumentParser()
p.add_argument("--shell",required=True);p.add_argument("--name",required=True)
p.add_argument("--flags",default="");p.add_argument("--mode",choices=("functional","speed"),default="functional")
p.add_argument("--repeat",type=int,default=11)
p.add_argument("--dest",required=True)
a=p.parse_args()
import sys
root=P.Path(tempfile.mkdtemp(prefix="shellcase-",dir=P.Path(a.dest).resolve().parent)).resolve()
env={k:v for k,v in os.environ.items() if not k.upper().startswith('GIT_')}
for x in ["ENV","BASH_ENV","CDPATH","GLOBIGNORE","SHELLOPTS","BASHOPTS","SILL_NO_TOOLS","RIPGREP_CONFIG_PATH","MSYS2_ARG_CONV_EXCL","MSYS2_ENV_CONV_EXCL","SHELLTRIAL_MARKER"]:env.pop(x,None)
env["LC_ALL"]="C.UTF-8"
env["BENCH_PYTHON"]=P.Path(sys.executable).as_posix()
# Keep a real scratch file as the same MSYS-style argv input for all four calls.
env["BENCH_PREFIX_FIXTURE"]="/" + root.drive[0].lower() + root.as_posix()[2:] + "/top.txt"
env["BENCH_PWSH"]="C:/Program Files/PowerShell/pwsh.exe"
env["BENCH_GIT"]="C:/Program Files/Git/cmd/git.exe"
env["npm_config_cache"]=str(root/"npm-cache")
env["npm_config_offline"]="true"
for d in ["child/deep","bin"]:(root/d).mkdir(parents=True,exist_ok=True)
files={"top.txt":"ok\n","child/one.txt":"one\n","child/deep/tree.txt":"deep\n","argv.py":"import sys,json; print(json.dumps(sys.argv[1:]))\n","hello.cmd":"@echo off\r\necho %1\r\nexit /b 7\r\n","bin/dual":"#!/bin/sh\nprintf 'extensionless\\n'\n","bin/dual.bat":"@echo off\r\necho batch\r\n","bin/launcher":"#!/bin/sh\ncase \"$0\" in */launcher|*\\\\launcher) printf resolved;; *) printf unresolved;; esac\n","Makefile":"all:\n\t@echo make-ok\n","package.json":'{"name":"shelltrial","version":"1.0.0","scripts":{"probe":"node -e \\"console.log(123)\\""}}',"probe.ps1":"param([string]$x)\r\n[Console]::WriteLine($x)\r\nexit 3\r\n","timing.ps1":"[Console]::WriteLine(42)\r\n","timing.sh":"n=0; for ((i=0;i<1000;i++)); do ((n+=i)); done; printf '%s\\n' \"$n\"\n","crlf.sh":"printf 'yes\\n'\r\n","путь x.fixture":"value\n","start-env.sh":"export SHELLTRIAL_MARKER=yes\n"}
files.update({
    'bin/source-sibling-probe': '#!/bin/bash\nbackslash=\'\\\'\nsource_path=${BASH_SOURCE[0]//"$backslash"//}\ncase "$source_path" in\n    */source-sibling-probe) ;;\n    *) printf \'BASH_SOURCE=%s\\n\' "$source_path"; exit 1 ;;\nesac\nIFS= read -r value < "${source_path%/*}/source-sibling-data.txt" || exit 2\nprintf \'%s\\n\' "$value"\n',
    'bin/source-sibling-data.txt': 'sibling-ok\n',
    'bin/order-probe': "#!/bin/sh\nprintf 'bin\\n'\n",
    'child/order-probe': "#!/bin/sh\nprintf 'child\\n'\n",
})
for n,v in files.items():(root/n).write_bytes(v.encode("utf-8"))
for f in ("bin/dual","bin/launcher","bin/source-sibling-probe","bin/order-probe","child/order-probe"):(root/f).chmod(0o755)
exe=[a.shell,*a.flags.split()]
def run(args,extra=None):
 process_env=dict(env,**(extra or {}))
 start=time.perf_counter_ns()
 r=sp.run([*exe,*args],cwd=root,env=process_env,stdin=sp.DEVNULL,capture_output=True,timeout=8,creationflags=sp.CREATE_NO_WINDOW)
 def norm(b):
  for enc in ("utf-8","cp1251"):
   try:return b.decode(enc).replace("\r\n","\n").strip()
   except UnicodeDecodeError:pass
  return b.decode("utf-8","replace").replace("\r\n","\n").strip()
 return dict(rc=r.returncode,out=norm(r.stdout),err=norm(r.stderr),ms=round((time.perf_counter_ns()-start)/1e6,2))
result={}
if a.mode=="functional":
 for row in CASES:
  group,name,code,rc,expected,*opts=row
  try:
   r=run(["-c",code],{"BASH_ENV":(root/"start-env.sh").as_posix()} if opts else None)
   state="observation" if group=="observe" else "pass" if (rc is None or (r["rc"]!=0 if rc=="nonzero" else r["rc"]==rc)) and (expected is None or r["out"]==expected) else "different"
  except (OSError,sp.TimeoutExpired) as e:
   r={"error":type(e).__name__};state="error"
  result[name]=dict(group=group,state=state,expected=expected,expected_rc=rc,**r)
else:
 bench={"startup":(["-c","true"],0,""),"loop-file":(["timing.sh"],0,"499500"),"git-exe":(["-c",'"$BENCH_GIT" --version'],0,"git version"),"pwsh7":(["-c",'"$BENCH_PWSH" -NoLogo -NoProfile -NonInteractive -File ./timing.ps1'],0,"42")}
 if a.repeat<1 or a.repeat>31:raise ValueError("repeat out of bounds")
 samples={k:[] for k in bench}; errors={}
 rng=random.Random(2864)
 for i in range(2+a.repeat):
  ks=list(bench);rng.shuffle(ks)
  for k in ks:
   if k in errors:continue
   args,rc,out=bench[k]
   try:
    r=run(args)
    if r["rc"]!=rc or (not r["out"].startswith(out) if out else bool(r["out"])):errors[k]=r
    elif i>=2:samples[k].append(r["ms"])
   except (OSError,sp.TimeoutExpired) as e:errors[k]={"error":type(e).__name__}
 result={k:dict(median=round(st.median(v),2),minimum=min(v),maximum=max(v),samples=v) if v and k not in errors else errors.get(k,{}) for k,v in samples.items()}
j={"shell":a.name,"mode":a.mode,"cases":result}
P.Path(a.dest).write_text(json.dumps(j,ensure_ascii=True,indent=2),encoding="utf-8")
if a.mode=="functional":
 print(a.name, {s:sum(r["state"]==s for r in result.values()) for s in ["pass","different","error","observation"]})
 for n,r in result.items():
  if r["state"] in ("different","error"):print(n,r["group"],r.get("rc"),repr(r.get("out","")[:160]),repr(r.get("err","")[:140]))
else:print(a.name,json.dumps(result))
