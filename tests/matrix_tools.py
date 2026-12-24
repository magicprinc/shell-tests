"""Synthetic Windows checks; the test data and fixture setup are local."""

CASES = [
    [
        "critical",
        "Python Unicode sequence and argparse",
        "\"$BENCH_PYTHON\" './code space/cli.py' --name 'Аргумент с пробелами' --path './code space/input-файл.txt'",
        0,
        "Аргумент с пробелами|тест",
    ],

    [
        "critical",
        "Python captures child's exact stdin and exit status",
        "\"$BENCH_PYTHON\" './code space/parent.py'",
        0,
        "12|hello child|marker",
    ],

    [
        "critical",
        "Python writes bytes then reads through pipe",
        "\"$BENCH_PYTHON\" -c 'import sys; sys.stdout.buffer.write(bytes(range(256))*513)' | \"$BENCH_PYTHON\" './code space/check.py'",
        0,
        "exact:131328",
    ],

    [
        "tools",
        "Python create activate and use isolated venv",
        "\"$BENCH_PYTHON\" -m venv --without-pip './code space/venv' && source './code space/venv/Scripts/activate' && python -c 'import sys; print(sys.prefix!=sys.base_prefix)'",
        0,
        "True",
    ],

    [
        "tools",
        "Node standalone ES module on Unicode path",
        "node './code space/тест.mjs' 'ж x' '' 'x\\\\y'",
        0,
        "[\"ж x\",\"\",\"x\\\\\\\\y\"]",
    ],

    [
        "critical",
        "Node stdin binary integrity through Python",
        "\"$BENCH_PYTHON\" -c 'import sys; sys.stdout.buffer.write(bytes(range(256))*513)' | node './code space/verify.mjs'",
        0,
        "node-exact:131328",
    ],

    [
        "tools",
        "npm run from directory with spaces",
        "cd './code space' && npm run --silent probe",
        0,
        "npm-ok",
    ],

    [
        "tools",
        "Groovy 6 standalone launcher and script arguments",
        "groovy './code space/probe.groovy' 'путь с пробелом' 'a&b'",
        0,
        "groovy:путь с пробелом|a&b",
    ],

    [
        "critical",
        "Groovy UTF-8 output through node-generated stdin",
        "node -e 'process.stdout.write(JSON.stringify({s:\"кириллица\"}))' | groovy './code space/pipeline.groovy'",
        0,
        "json:кириллица",
    ],

    [
        "tools",
        "JBang offline dependency-free Java script and Unicode argument",
        "jbang --offline --quiet './code space/JBangProbe.java' 'ж x'",
        0,
        "jbang:ж x",
    ],

    [
        "tools",
        "Gradle offline build and actual Java class execution",
        "cd './code space' && gradle --offline --no-daemon --no-watch-fs --max-workers=1 --console=plain -q classes && java -cp build/classes/java/main Hello",
        0,
        "gradle-java-ok",
    ],

    [
        "critical",
        "prefix redirection preserves command-substitution input",
        "printf 'before\\n' > './code space/prefix.txt'; > './code space/prefix.txt' printf '%s\\n' \"$(cat './code space/prefix.txt')\"; cat './code space/prefix.txt'",
        0,
        "before",
    ],

    [
        "critical",
        "missing optimized file substitution recoverable",
        "if v=$(<__nonexistent_shell_trial__); then echo WRONG; else printf 'caught=%s\\n' \"$?\"; fi; echo survived",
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

work=root/"code space";work.mkdir()
fixtures={
"cli.py":"import argparse,pathlib,sys\np=argparse.ArgumentParser();p.add_argument('--name');p.add_argument('--path');a=p.parse_args();sys.stdout.buffer.write((a.name+'|'+pathlib.Path(a.path).read_text(encoding='utf-8')).encode('utf-8'))\n",
"input-файл.txt":"тест",
"parent.py":"import subprocess,sys\np=subprocess.run([sys.executable,'-c','import sys; print(sys.stdin.read()); print(\"marker\",file=sys.stderr); sys.exit(12)'],input=b'hello child',capture_output=True,timeout=5); print(f'{p.returncode}|{p.stdout.decode().strip()}|{p.stderr.decode().strip()}')\n",
"check.py":"import sys\nb=sys.stdin.buffer.read();print(('exact:' if b==bytes(range(256))*513 else 'corrupt:')+str(len(b)))\n",
"тест.mjs":"process.stdout.write(JSON.stringify(process.argv.slice(2)))\n",
"verify.mjs":"const parts=[]; for await (const b of process.stdin) parts.push(b); const data=Buffer.concat(parts); const good=data.length===256*513 && data.every((v,i)=>v===i%256); console.log((good?'node-exact:':'node-corrupt:')+data.length)\n",
"package.json":'{"name":"shell-trial-offline","version":"1.0.0","scripts":{"probe":"node -e \\"console.log(\\\\\\"npm-ok\\\\\\")\\""}}',
"probe.groovy":"System.out.write(('groovy:' + args.join('|')).getBytes('UTF-8')); System.out.flush()\n",
"pipeline.groovy":"def m=new groovy.json.JsonSlurper().parseText(System.in.getText('UTF-8')); System.out.write(('json:'+m.s).getBytes('UTF-8')); System.out.flush()\n",
"JBangProbe.java":"import java.nio.charset.StandardCharsets; public class JBangProbe { public static void main(String[] args) throws Exception { System.out.write((\"jbang:\"+args[0]).getBytes(StandardCharsets.UTF_8)); } }\n",
"settings.gradle":"rootProject.name = 'shell-trial'\n",
"build.gradle":"plugins { id 'java' }\n",
"gradle.properties":"org.gradle.jvmargs=-Xmx256m -Dfile.encoding=UTF-8\norg.gradle.vfs.watch=false\n",
"src/main/java/Hello.java":"public class Hello { public static void main(String[] args) { System.out.println(\"gradle-java-ok\"); } }\n"}
for n,v in fixtures.items():
 f=work/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v.encode("utf-8"))
groovy=os.environ.get("BENCH_GROOVY_BIN","")
if groovy: env["PATH"]=groovy+os.pathsep+env["PATH"]
env["GRADLE_USER_HOME"]=str(P.Path(a.dest).parent/"isolated-gradle-home")
env["JBANG_DIR"]=str(root/"jbang-home")
env["JBANG_CACHE_DIR"]=str(root/"jbang-cache")
env["JAVA_HOME"]=os.environ.get("JAVA_HOME","").replace("/",chr(92))

exe=[a.shell,*a.flags.split()]
def run(args,extra=None):
 # Invoke the selected executable directly, keeping raw exit status and streams separate.
 process_env=dict(env,**(extra or {}))
 start=time.perf_counter_ns()
 r=sp.run([*exe,*args],cwd=root,env=process_env,stdin=sp.DEVNULL,capture_output=True,timeout=75,creationflags=sp.CREATE_NO_WINDOW)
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
