"""Synthetic Windows checks; the test data and fixture setup are local."""

CASES = [
    [
        "critical",
        "large stdout and stderr independently captured",
        "\"$BENCH_PYTHON\" inspect.py flood; rc=$?; printf 'rc=%s\\n' \"$rc\"",
        0,
        "BEGIN\nEND\nrc=7",
    ],

    [
        "critical",
        "large multi-stage pipe with status and complete bytes",
        "set -o pipefail; \"$BENCH_PYTHON\" inspect.py emit | \"$BENCH_PYTHON\" inspect.py xor | \"$BENCH_PYTHON\" inspect.py countsum; printf 'pipeline=%s\\n' \"$?\"",
        0,
        "262144:descending\npipeline=0",
    ],

    [
        "critical",
        "PowerShell binary in the middle of pipe",
        "set -o pipefail; \"$BENCH_PYTHON\" inspect.py emit | \"$BENCH_PWSH\" -NoProfile -NonInteractive -File ./binary-copy.ps1 | \"$BENCH_PYTHON\" inspect.py countsum; echo \"pipeline=$?\"",
        0,
        "262144:ascending\npipeline=0",
    ],

    [
        "critical",
        "Bash here-doc to native PowerShell reads exactly",
        "\"$BENCH_PWSH\" -NoProfile -NonInteractive -File ./read-lines.ps1 <<'EOF'\nalpha beta\nthird\nEOF",
        0,
        "2|alpha beta|third",
    ],

    [
        "core",
        "complex pipeline grep sed awk sort uniq jq",
        "printf '%s\\n' 'bad=19' 'ok=2' 'ok=1' 'ok=2' 'ok=3' | grep -E '^ok=' | sed 's/^ok=//' | awk '{ if ($1 >= 2) print $1 }' | sort -n | uniq -c | jq -Rsc '[split(\"\\n\")[] | select(length>0) | split(\" \") | map(select(length>0)|tonumber)]' ",
        0,
        "[[2,2],[1,3]]",
    ],

    [
        "critical",
        "failed middle process and PIPESTATUS",
        "set -o pipefail; printf 'hi\\n' | \"$BENCH_PYTHON\" inspect.py middle | \"$BENCH_PYTHON\" inspect.py text; printf '%s|' \"$?\"; printf '%s' \"${PIPESTATUS[*]}\"",
        0,
        "prefix:hi\n23|0",
    ],

    [
        "critical",
        "capture pipeline status vector before any commands",
        "set -o pipefail; printf 'hi\\n' | \"$BENCH_PYTHON\" inspect.py middle | \"$BENCH_PYTHON\" inspect.py text; p=(\"$?\" \"${PIPESTATUS[@]}\"); printf '%s\\n' \"${p[*]}\"",
        0,
        "prefix:hi\n23 0 23 0",
    ],

    [
        "critical",
        "append then separate fd and redirect order",
        "\"$BENCH_PYTHON\" inspect.py mix >cap.out 2>cap.err; \"${BENCH_PYTHON}\" inspect.py mix >>cap.out 2>>cap.err; \"$BENCH_PYTHON\" inspect.py redir",
        0,
        "OUT|OUT|ERR|ERR",
    ],

    [
        "critical",
        "merge fd 2 when fd 1 is captured",
        "\"$BENCH_PYTHON\" inspect.py mix > cap.out 2>&1; \"$BENCH_PYTHON\" inspect.py read cap.out",
        0,
        "OUT\nERR",
    ],

    [
        "core",
        "redirect order preserve original stdout",
        "\"$BENCH_PYTHON\" inspect.py mix 2>&1 >cap.out; \"$BENCH_PYTHON\" inspect.py read cap.out",
        0,
        "ERR\nOUT",
    ],

    [
        "critical",
        "producer completes when downstream reads briefly",
        "\"$BENCH_PYTHON\" inspect.py emit | \"$BENCH_PYTHON\" inspect.py early; echo \"last=$?\"",
        0,
        "17:136\nlast=0",
    ],

    [
        "critical",
        "JSON quoted argument with Unicode across native runtime",
        "\"$BENCH_PYTHON\" inspect.py json '{\"message\":\"слово и кавычка \\\"\",\"path\":\"C:\\\\work x\"}'",
        0,
        "слово и кавычка \"|C:\\work x",
    ],

    [
        "critical",
        "PowerShell receives special native args including empty",
        "\"$BENCH_PWSH\" -NoLogo -NoProfile -NonInteractive -File ./psargv.ps1 'x y' '' 'x&y' 'path\\with space' 'привет'",
        0,
        "5|[x y]|[]|[x&y]|[path\\with space]|[привет]",
    ],

    [
        "critical",
        "Native Python supplies 8KB exact argv",
        "printf -v x '%08000d' 0; \"$BENCH_PYTHON\" inspect.py length \"$x\"",
        0,
        "8000",
    ],

    [
        "critical",
        "NUL separators preserve filenames and whitespace",
        "\"$BENCH_PYTHON\" inspect.py nul | \"$BENCH_PYTHON\" inspect.py checknul",
        0,
        "2|file one|папка.txt",
    ],

    [
        "core",
        "process substitution native compare",
        "diff <(printf 'a\\n') <(printf 'a\\n'); printf 'rc=%s\\n' \"$?\"",
        0,
        "rc=0",
    ],

    [
        "core",
        "diff negative preserves status",
        "diff <(printf 'a\\n') <(printf 'b\\n') >/dev/null; printf 'rc=%s\\n' \"$?\"",
        0,
        "rc=1",
    ],

    [
        "critical",
        "Unicode path copy and exact binary verification",
        "cp './путь x.fixture' './новое x.fixture' && \"$BENCH_PYTHON\" inspect.py read './новое x.fixture'",
        0,
        "value",
    ],

    [
        "critical",
        "repeat temp output has latest bytes",
        "printf 'old\\n' > './atomic x.tmp'; printf 'new\\n' > './new x.tmp'; mv -f './new x.tmp' './atomic x.tmp'; \"$BENCH_PYTHON\" inspect.py read './atomic x.tmp'",
        0,
        "new",
    ],

    [
        "core",
        "read-only Git fixture NUL path response",
        "\"$BENCH_GIT\" ls-files -z | \"$BENCH_PYTHON\" inspect.py tracked",
        0,
        "tracked|команда x.txt",
    ],

    [
        "critical",
        "git diff added object names with spaces and pipeline",
        "set -o pipefail; \"$BENCH_GIT\" diff --cached --name-only -z | \"$BENCH_PYTHON\" inspect.py tracked; printf 'gitpipe=%s\\n' \"$?\"",
        0,
        "tracked|команда x.txtgitpipe=0",
    ],

    [
        "core",
        "nonexistent external returns Bash status",
        "command __audit_does_not_exist__; printf '%s\\n' \"$?\"",
        0,
        "127",
    ],

    [
        "core",
        "stderr through PowerShell explicit encoding",
        "\"$BENCH_PWSH\" -NoProfile -NonInteractive -File ./stderr.ps1 2>&1 | \"$BENCH_PYTHON\" inspect.py text",
        0,
        "код stderr",
    ],

    [
        "critical",
        "output from PowerShell then restored Bash capture",
        "out=$(\"$BENCH_PWSH\" -NoProfile -NonInteractive -File ./text.ps1); printf '[%s]' \"$out\"",
        0,
        "[строка 1\nстрока 2]",
    ],

    [
        "core",
        "xargs preserves spaces via NUL delimiter",
        "printf 'one two\\0three\\0' | xargs -0 \"$BENCH_PYTHON\" argv.py",
        0,
        "[\"one two\", \"three\"]",
    ],

    [
        "core",
        "pipeline assignment via Bash lastpipe",
        "shopt -s lastpipe; printf 'x:y\\n' | awk -F: '{print $2}' | read -r value; printf '<%s>' \"$value\"",
        0,
        "<y>",
    ],

    [
        "core",
        "pipe quoted fd through nested shell executable",
        "printf 'a b\\n' | \"$BENCH_PYTHON\" inspect.py text | { IFS= read -r s; printf '<%s>' \"$s\"; }",
        0,
        "<a b>",
    ],

    [
        "critical",
        "exec replacement does not continue subshell",
        "(exec \"$BENCH_PYTHON\" -c 'import sys; sys.exit(23)'; echo SHOULD_NOT_RUN); echo subshell=$?",
        0,
        "subshell=23",
    ],

    [
        "critical",
        "read preserves US control-field delimiter",
        "IFS=$'\\x1f' read -r key value <<< $'id\\x1fname'; printf 'key=<%s> value=<%s>\\n' \"$key\" \"$value\"",
        0,
        "key=<id> value=<name>",
    ],

    [
        "critical",
        "missing file cat substitution recoverable control",
        "if v=$(cat __nonexistent_shell_trial__); then echo WRONG; else printf 'caught=%s\\n' \"$?\"; fi; echo survived",
        0,
        "caught=1\nsurvived",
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

helper=r'''import sys,pathlib,json,hashlib
a=sys.argv[1]
i=sys.stdin.buffer;o=sys.stdout.buffer;e=sys.stderr.buffer
if a=="emit":o.write(bytes(range(256))*1024)
elif a=="xor":o.write(bytes(v^255 for v in i.read()))
elif a=="countsum":
 b=i.read()
 want=bytes(range(256))*1024
 label="ascending" if b==want else "descending" if b==want[::-1] else "CORRUPT"
 print(f"{len(b)}:{label}")
elif a=="early":
 b=i.read(17)
 rest=i.read()
 print(f"{len(b)}:{sum(b)}")
elif a=="flood":
 o.write(b"BEGIN\n");o.flush()
 e.write(b"z"*131072);e.flush()
 o.write(b"END\n");o.flush()
 raise SystemExit(7)
elif a=="middle":
 o.write(b"prefix:"+i.read());o.flush()
 e.write(b"mid-stderr\n");e.flush()
 raise SystemExit(23)
elif a=="text":o.write(i.read())
elif a=="mix":
 o.write(b"OUT\n");o.flush()
 e.write(b"ERR\n");e.flush()
elif a=="redir":
 print("|".join((pathlib.Path("cap.out").read_text()+pathlib.Path("cap.err").read_text()).splitlines()))
elif a=="read":o.write(pathlib.Path(sys.argv[2]).read_bytes())
elif a=="json":
 d=json.loads(sys.argv[2])
 o.write((d["message"]+"|"+d["path"]).encode("utf-8"))
elif a=="length":print(len(sys.argv[2]))
elif a=="nul":o.write("file one\0папка.txt\0".encode("utf-8"))
elif a=="checknul":
 b=i.read()
 o.write(("2|"+"|".join(s for s in b.decode("utf-8").split("\0") if s)).encode("utf-8"))
elif a=="tracked":
 b=i.read()
 o.write(("tracked|"+"|".join(s for s in b.decode("utf-8").split("\0") if s)).encode("utf-8"))
'''
fixtures={
"inspect.py":helper,
"binary-copy.ps1":"$i=[Console]::OpenStandardInput(); $o=[Console]::OpenStandardOutput(); $i.CopyTo($o); $o.Flush()\r\n",
"read-lines.ps1":"$i=[Console]::In; $a=$i.ReadLine(); $b=$i.ReadLine(); $c=$i.ReadLine(); [Console]::WriteLine(('{0}|{1}|{2}' -f (2+ [int]($null -ne $c)), $a,$b))\r\n",
"psargv.ps1":"[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false); [Console]::WriteLine(('{0}|{1}' -f $args.Count, (($args | ForEach-Object { '['+$_+']' }) -join '|')))\r\n",
"stderr.ps1":"[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false); [Console]::Error.WriteLine('код stderr')\r\n",
"text.ps1":"[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false); [Console]::WriteLine('строка 1'); [Console]::WriteLine('строка 2')\r\n",
"команда x.txt":"hello\n"}
for n,v in fixtures.items():
 pth=root/n
 pth.write_bytes((b"\xef\xbb\xbf" if n.endswith(".ps1") else b"")+v.encode("utf-8"))
env.update({"GIT_CONFIG_NOSYSTEM":"1","GIT_CONFIG_GLOBAL":str(root/"empty-gitconfig"),"GIT_TERMINAL_PROMPT":"0"})
for g in [["init","-q"],["add","--","команда x.txt"]]:
 sp.run([env["BENCH_GIT"],"-c","core.hooksPath=NUL",*g],cwd=root,env=env,stdin=sp.DEVNULL,check=True,capture_output=True,timeout=8)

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
   if name=="large stdout and stderr independently captured" and r["err"]!="z"*131072: raise AssertionError("stderr bytes incomplete")
   state="observation" if group=="observe" else "pass" if (rc is None or (r["rc"]!=0 if rc=="nonzero" else r["rc"]==rc)) and (expected is None or r["out"]==expected) else "different"
  except (OSError,sp.TimeoutExpired,AssertionError) as e:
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
