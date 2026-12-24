"""Windows-safe probes inspired by the public brush v0.5.0 compatibility cases."""

# POSIX requires failure on the left stage, not a particular nonzero code.
CASES = [
    [
        "critical",
        "builtin producer writes a full pipe",
        "produce(){ for ((i=0;i<128;i++)); do printf '%01024d' 0; done; }; produce | \"$BENCH_PYTHON\" -c 'import sys; d=sys.stdin.buffer.read(); print(\"complete\" if d==b\"0\"*131072 else \"corrupt\")'",
        0,
        "complete",
    ],

    [
        "critical",
        "failed parameter expansion stays in its pipeline stage",
        "unset BENCH_ABSENT; printf '%s' \"${BENCH_ABSENT:?marker}\" | cat; p=(\"${PIPESTATUS[@]}\"); if [[ ${p[0]} != 0 && ${p[1]} == 0 ]]; then printf resumed; else printf 'wrong-status:%s,%s\\n' \"${p[0]}\" \"${p[1]}\"; exit 3; fi",
        0,
        "resumed",
    ],

    [
        "critical",
        "quoted here document inside command substitution",
        "v=$(cat <<'DOC'\n) keep the \" and $literal\nDOC\n)\nprintf '<%s>\\n' \"$v\"",
        0,
        "<) keep the \" and $literal>",
    ],

    [
        "core",
        "adjacent IFS delimiters keep the inside empty field",
        "IFS=:; v='top::bottom:'; set -- $v; printf '%s <%s> <%s> <%s>\\n' \"$#\" \"$1\" \"$2\" \"$3\"",
        0,
        "3 <top> <> <bottom>",
    ],

    [
        "critical",
        "fixed-width UTF-8 read keeps the next field",
        "printf 'Жя界\\n' | { IFS= read -r -N 2 pair; r=$?; IFS= read -r rest; printf '%s|<%s>|<%s>\\n' \"$r\" \"$pair\" \"$rest\"; }",
        0,
        "0|<Жя>|<界>",
    ],

    [
        "core",
        "local inheritance keeps integer type and parent value",
        "declare -i n=7; f(){ local -I n; n+=5; printf 'inner=%s\\n' \"$n\"; }; f; printf 'outer=%s\\n' \"$n\"",
        0,
        "inner=12\nouter=7",
    ],

    [
        "observe",
        "qualified CMD suffix lookup under Windows PATHEXT",
        "\"./dir with space/portprobe.cmd\"; explicit=$?; \"./dir with space/portprobe\"; implicit=$?; printf 'explicit=%s implicit=%s\\n' \"$explicit\" \"$implicit\"",
        None,
        None,
    ],

    [
        "core",
        "source return restores caller arguments",
        "set -- caller; . ./probe.sh callee; r=$?; printf 'caller=%s status=%s\\n' \"$1\" \"$r\"",
        0,
        "source=callee\ncaller=caller status=37",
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
# Keep inherited Git settings from redirecting fixture writes.
env={k:v for k,v in os.environ.items() if not k.upper().startswith("GIT_")}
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
# These files belong only to this run's fresh scratch folder.
(root/"dir with space").mkdir()
(root/"dir with space/portprobe.cmd").write_bytes(b"@echo off\r\nexit /b 23\r\n")
(root/"probe.sh").write_bytes(b"printf 'source=%s\\n' \"$1\"\nreturn 37\n")
exe=[a.shell,*a.flags.split()]
def run(args,extra=None):
 process_env=dict(env,**(extra or {}))
 start=time.perf_counter_ns()
 # Use files for capture: a stalled child must not keep our read pipe open.
 with tempfile.TemporaryFile(dir=root) as out_file, tempfile.TemporaryFile(dir=root) as err_file:
  with sp.Popen([*exe,*args],cwd=root,env=process_env,stdin=sp.DEVNULL,stdout=out_file,stderr=err_file,creationflags=sp.CREATE_NO_WINDOW) as child:
   try:
    return_code=child.wait(timeout=8)
   except sp.TimeoutExpired:
    if child.poll() is None:
     # Stop only descendants of this test's still-running process.
     taskkill=P.Path(os.environ["SystemRoot"])/"System32"/"taskkill.exe"
     sp.run([str(taskkill),"/PID",str(child.pid),"/T","/F"],stdin=sp.DEVNULL,stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=5,creationflags=sp.CREATE_NO_WINDOW)
     if child.poll() is None:
      child.kill()
     child.wait()
    raise
  out_file.seek(0)
  err_file.seek(0)
  output_bytes=out_file.read()
  error_bytes=err_file.read()
 def norm(b):
  for enc in ("utf-8","cp1251"):
   try:return b.decode(enc).replace("\r\n","\n").strip()
   except UnicodeDecodeError:pass
  return b.decode("utf-8","replace").replace("\r\n","\n").strip()
 return dict(rc=return_code,out=norm(output_bytes),err=norm(error_bytes),ms=round((time.perf_counter_ns()-start)/1e6,2))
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
