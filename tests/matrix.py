"""Synthetic Windows checks; the test data and fixture setup are local."""

CASES = [
    [
        "core",
        "literal argv and UTF-8",
        "\"$BENCH_PYTHON\" argv.py 'a b' '' 'x\\y' '\"q\"' '*' 'ЖЯ'",
        0,
        "[\"a b\", \"\", \"x\\\\y\", \"\\\"q\\\"\", \"*\", \"\\u0416\\u042f\"]",
    ],

    [
        "core",
        "for and arithmetic",
        "n=0; for ((i=0;i<1000;i++)); do ((n+=i)); done; printf '%s\\n' \"$n\"",
        0,
        "499500",
    ],

    [
        "core",
        "if and case fallthrough",
        "if false; then printf wrong; elif true; then printf ok; fi; case z in z) printf a ;;& z) printf b ;& q) printf c ;; esac",
        0,
        "okabc",
    ],

    [
        "core",
        "brace sequence",
        "printf '%s ' {01..05..2}",
        0,
        "01 03 05",
    ],

    [
        "core",
        "index, negative and size",
        "a=(one 'two words' three); printf '%s|%s|%s' \"${#a[@]}\" \"${a[1]}\" \"${a[-1]}\"",
        0,
        "3|two words|three",
    ],

    [
        "core",
        "associative literal",
        "declare -A a=([x]=1 ['a b']=2); printf '%s' \"${a['a b']}\"",
        0,
        "2",
    ],

    [
        "critical",
        "associative dynamic unset",
        "declare -A m=([key]=value); k=key; unset 'm[$k]'; printf '%s' \"${#m[@]}\"",
        0,
        "0",
    ],

    [
        "critical",
        "declare -g scope",
        "x=outer; f() { local x=inner; declare -g x=new; printf '%s\\n' \"$x\"; }; f; printf '%s\\n' \"$x\"",
        0,
        "inner\nnew",
    ],

    [
        "core",
        "nameref",
        "a=ok; declare -n b=a; printf '%s' \"$b\"",
        0,
        "ok",
    ],

    [
        "critical",
        "unicode length",
        "s=ЖЯ; printf '%s' \"${#s}\"",
        0,
        "2",
    ],

    [
        "core",
        "unicode slice",
        "s=aЖЯb; printf '%s' \"${s:1:2}\"",
        0,
        "ЖЯ",
    ],

    [
        "core",
        "parameter replace",
        "x=abcabc; printf '%s' \"${x//b/X}\"",
        0,
        "aXcaXc",
    ],

    [
        "core",
        "arithmetic expansion",
        "printf '%s' \"$((2**5+3))\"",
        0,
        "35",
    ],

    [
        "core",
        "regex match",
        "[[ abc42 =~ ([0-9]+) ]]; printf '%s' \"${BASH_REMATCH[1]}\"",
        0,
        "42",
    ],

    [
        "critical",
        "nounset assignment in same expansion",
        "unset X; set -u; printf '%s' \"a=${X:=v} b=$X\"",
        0,
        "a=v b=v",
    ],

    [
        "core",
        "negative nounset stops",
        "unset NO_SUCH_SILL_PROBE; set -u; printf '%s' \"$NO_SUCH_SILL_PROBE\"; echo reached",
        "nonzero",
        "",
    ],

    [
        "core",
        "errexit stops",
        "set -e; false; echo reached",
        "nonzero",
        "",
    ],

    [
        "core",
        "pipefail",
        "set -o pipefail; (exit 7) | true; printf '%s' \"$?\"",
        0,
        "7",
    ],

    [
        "core",
        "PIPESTATUS",
        "(exit 7) | (exit 8) | true; printf '%s ' \"${PIPESTATUS[@]}\"",
        0,
        "7 8 0",
    ],

    [
        "core",
        "lastpipe",
        "shopt -s lastpipe; printf 'ok\\n' | read x; printf '%s' \"$x\"",
        0,
        "ok",
    ],

    [
        "core",
        "trap exit",
        "trap 'echo bye' EXIT; exit 9",
        9,
        "bye",
    ],

    [
        "core",
        "trap err",
        "trap 'echo err' ERR; false; echo more",
        0,
        "err\nmore",
    ],

    [
        "core",
        "subshell cwd",
        "x=$PWD; (cd child); [[ $PWD == \"$x\" ]] && echo yes",
        0,
        "yes",
    ],

    [
        "core",
        "nullglob",
        "shopt -s nullglob; a=(zzz*.txt); echo ${#a[@]}",
        0,
        "0",
    ],

    [
        "critical",
        "nullglob bare bracket",
        "shopt -s nullglob; [ x = y ]; printf '%s|' \"$?\"; [ 1 -eq 1 ]; printf '%s|' \"$?\"; [ -f top.txt ]; printf '%s' \"$?\"",
        0,
        "1|0|0",
    ],

    [
        "critical",
        "globstar",
        "shopt -s globstar; printf '%s\\n' **/*.txt",
        0,
        "child/deep/tree.txt\nchild/one.txt\ntop.txt",
    ],

    [
        "core",
        "failglob",
        "shopt -s failglob; echo zzz*.txt",
        "nonzero",
        "",
    ],

    [
        "core",
        "extglob",
        "shopt -s extglob; eval 'case repo.zip in !(*.txt)) echo yes;; esac'",
        0,
        "yes",
    ],

    [
        "core",
        "read IFS",
        "IFS=: read -r a b <<< 'foo:bar baz'; printf '%s|%s' \"$a\" \"$b\"",
        0,
        "foo|bar baz",
    ],

    [
        "core",
        "read three chars",
        "read -r -N 3 x <<< 'ab cd'; printf '[%s]' \"$x\"",
        0,
        "[ab ]",
    ],

    [
        "core",
        "getopts",
        "set -- -p 'a b'; while getopts 'p:' o; do printf '%s|%s' \"$o\" \"$OPTARG\"; done",
        0,
        "p|a b",
    ],

    [
        "core",
        "mapfile delimiter",
        "mapfile -d : -t a <<< 'x:y'; printf '%s|%s' \"${a[0]}\" \"${a[1]}\"",
        0,
        "x|y",
    ],

    [
        "core",
        "quoted heredoc",
        "read -r x <<'EOF'\n$a quoted\nEOF\nprintf '%s' \"$x\"",
        0,
        "$a quoted",
    ],

    [
        "core",
        "process substitution",
        "read -r x < <(printf 'ok\\n'); printf '%s' \"$x\"",
        0,
        "ok",
    ],

    [
        "core",
        "capture trailing newline",
        "x=$(printf 'ok\\n\\n'); printf '[%s]' \"$x\"",
        0,
        "[ok]",
    ],

    [
        "critical",
        "capture short file",
        "printf '[%s]' \"$(< top.txt)\"",
        0,
        "[ok]",
    ],

    [
        "core",
        "declare uppercase",
        "declare -u a=ok; printf '%s' \"$a\"",
        0,
        "OK",
    ],

    [
        "core",
        "printf quoting round trip",
        "printf -v x '%q' 'a b $c'; eval \"set -- $x\"; printf '[%s]' \"$1\"",
        0,
        "[a b $c]",
    ],

    [
        "core",
        "fixed descriptor builtin",
        "exec 3< top.txt; read -r -u 3 x; printf '%s' \"$x\"",
        0,
        "ok",
    ],

    [
        "core",
        "dynamic descriptor builtin",
        "exec {f}< top.txt; read -r -u \"$f\" x; printf '%s' \"$x\"",
        0,
        "ok",
    ],

    [
        "critical",
        "fast background wait",
        "(exit 12)& child=$!; wait \"$child\"; printf '%s' \"$?\"",
        0,
        "12",
    ],

    [
        "core",
        "wait -n",
        "(sleep 0.1; exit 12)& wait -n; printf '%s' \"$?\"",
        0,
        "12",
    ],

    [
        "core",
        "BASH_ENV starter",
        "printf '%s' \"$SHELLTRIAL_MARKER\"",
        0,
        "yes",
        "init",
    ],

    [
        "core",
        "native Python environment",
        "X_AUDIT='a b' \"$BENCH_PYTHON\" -c 'import os; print(os.environ[\"X_AUDIT\"])'",
        0,
        "a b",
    ],

    [
        "windows",
        "native API-like argument stays literal",
        "\"$BENCH_PYTHON\" argv.py '/api/v2/orders'",
        0,
        "[\"/api/v2/orders\"]",
    ],

    [
        "windows",
        "native .cmd status",
        "./hello.cmd plain; printf 'rc=%s' \"$?\"",
        0,
        "plain\nrc=7",
    ],

    [
        "windows",
        "MSYS cmd double slash",
        "cmd //c echo native-hi",
        0,
        "native-hi",
    ],

    [
        "windows",
        "PowerShell argument and status",
        "\"$BENCH_PWSH\" -NoLogo -NoProfile -NonInteractive -File ./probe.ps1 'a b'; printf 'rc=%s' \"$?\"",
        0,
        "a b\nrc=3",
    ],

    [
        "windows",
        "binary pipe 256 bytes",
        "\"$BENCH_PYTHON\" -c 'import sys; sys.stdout.buffer.write(bytes(range(256)))' | \"$BENCH_PYTHON\" -c 'import sys; print(len(sys.stdin.buffer.read()))'",
        0,
        "256",
    ],

    [
        "windows",
        "Unicode and space in path",
        "read -r x < './путь x.fixture'; printf '%s' \"$x\"",
        0,
        "value",
    ],

    [
        "windows",
        "subshell reads CRLF file",
        "source ./crlf.sh",
        0,
        "yes",
    ],

    [
        "windows",
        "dev null",
        "printf hi >/dev/null && wc -c </dev/null",
        0,
        "0",
    ],

    [
        "tools",
        "GNU grep regex",
        "printf 'abc42\\nxx\\n' | grep -Ex '[[:alpha:]]+[0-9]+'",
        0,
        "abc42",
    ],

    [
        "tools",
        "sed multiline",
        "printf 'foo\\nbar\\n' | sed -n 'N;s/\\n/ /p'",
        0,
        "foo bar",
    ],

    [
        "tools",
        "awk 2nd field",
        "printf 'x,42\\ny,12\\n' | awk -F, 'NR==1 {print $2}'",
        0,
        "42",
    ],

    [
        "tools",
        "jq unicode",
        "jq -n --arg x 'ЖЯ' '$x|length'",
        0,
        "2",
    ],

    [
        "tools",
        "rg exact match",
        "rg --no-config -l ok top.txt",
        0,
        "top.txt",
    ],

    [
        "tools",
        "make local",
        "make --no-print-directory -f Makefile",
        0,
        "make-ok",
    ],

    [
        "tools",
        "git --version",
        "git --version",
        0,
        None,
    ],

    [
        "tools",
        "node Unicode",
        "node -e 'console.log(process.argv[1])' 'ж x'",
        0,
        "ж x",
    ],

    [
        "tools",
        "npm local script",
        "npm run --silent probe",
        0,
        "123",
    ],

    [
        "observe",
        "pwd native flag",
        "pwd -W",
        None,
        None,
    ],

    [
        "observe",
        "POSIX shell identity and path lookup",
        "command -v bash; command -v ssh; command -v grep; command -v rg; command -v awk; printf 'OSTYPE=%s MACHTYPE=%s\\n' \"$OSTYPE\" \"$MACHTYPE\"",
        None,
        None,
    ],

    [
        "observe",
        "regular file permissions",
        "ls -l top.txt | cut -c1-10; stat -c %a top.txt; test -x top.txt; printf 'x=%s' \"$?\"",
        None,
        None,
    ],

    [
        "observe",
        "launcher when two variants coexist",
        "PATH=\"$PWD/bin:$PATH\"; command -v dual; dual",
        None,
        None,
    ],

    [
        "core",
        "path-resolved extensionless script",
        "PATH=\"$PWD/bin:$PATH\"; launcher",
        0,
        "resolved",
    ],

    [
        "observe",
        "Bash 5.3 no-fork substitution",
        "x=${ printf abc; }; printf '%s' \"$x\"",
        None,
        None,
    ],

    [
        "observe",
        "CRLF sourced direct",
        "source crlf.sh",
        None,
        None,
    ],

    [
        "observe",
        "completion registration noninteractive",
        "f(){ COMPREPLY=(alpha); }; complete -F f item; complete -p item",
        None,
        None,
    ],

    [
        "observe",
        "NO_PROXY exact pass-through only",
        "NO_PROXY='::1,10.0.0.0/8' \"$BENCH_PYTHON\" -c 'import os; print(os.environ[\"NO_PROXY\"])'",
        None,
        None,
    ],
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
# Do not let a parent Git session redirect our scratch repository or index.
env={k:v for k,v in os.environ.items() if not k.upper().startswith('GIT_')}
for x in ["ENV","BASH_ENV","CDPATH","GLOBIGNORE","SHELLOPTS","BASHOPTS","SILL_NO_TOOLS","RIPGREP_CONFIG_PATH","MSYS2_ARG_CONV_EXCL","MSYS2_ENV_CONV_EXCL","SHELLTRIAL_MARKER"]:env.pop(x,None)
env["LC_ALL"]="C.UTF-8"
env["BENCH_PYTHON"]=P.Path(sys.executable).as_posix()
env["BENCH_PWSH"]=os.environ.get("BENCH_PWSH", "C:/Program Files/PowerShell/pwsh.exe")
env["BENCH_GIT"]=os.environ.get("BENCH_GIT", "C:/Program Files/Git/cmd/git.exe")
env["npm_config_cache"]=str(root/"npm-cache")
env["npm_config_offline"]="true"
for d in ["child/deep","bin"]:(root/d).mkdir(parents=True,exist_ok=True)
files={"top.txt":"ok\n","child/one.txt":"one\n","child/deep/tree.txt":"deep\n","argv.py":"import sys,json; print(json.dumps(sys.argv[1:]))\n","hello.cmd":"@echo off\r\necho %1\r\nexit /b 7\r\n","bin/dual":"#!/bin/sh\nprintf 'extensionless\\n'\n","bin/dual.bat":"@echo off\r\necho batch\r\n","bin/launcher":"#!/bin/sh\ncase \"$0\" in */launcher|*\\\\launcher) printf resolved;; *) printf unresolved;; esac\n","Makefile":"all:\n\t@echo make-ok\n","package.json":'{"name":"shelltrial","version":"1.0.0","scripts":{"probe":"node -e \\"console.log(123)\\""}}',"probe.ps1":"param([string]$x)\r\n[Console]::WriteLine($x)\r\nexit 3\r\n","timing.ps1":"[Console]::WriteLine(42)\r\n","timing.sh":"n=0; for ((i=0;i<1000;i++)); do ((n+=i)); done; printf '%s\\n' \"$n\"\n","crlf.sh":"printf 'yes\\n'\r\n","путь x.fixture":"value\n","start-env.sh":"export SHELLTRIAL_MARKER=yes\n"}
for n,v in files.items():(root/n).write_bytes(v.encode("utf-8"))
for f in ("bin/dual","bin/launcher"):(root/f).chmod(0o755)
exe=[a.shell,*a.flags.split()]
def run(args,extra=None):
 # Invoke the selected executable directly, keeping raw exit status and streams separate.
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
