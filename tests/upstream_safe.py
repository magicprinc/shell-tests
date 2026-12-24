from pathlib import Path
import tempfile, os, sys, shutil, json, subprocess, ast
import argparse
p=argparse.ArgumentParser()
p.add_argument('--upstream',required=True)
p.add_argument('--shell',required=True,action='append')
p.add_argument('--dest',required=True)
a=p.parse_args()
upstream=Path(a.upstream).resolve()
out=Path(a.dest).resolve()
base=Path(tempfile.mkdtemp(prefix='official-safe-',dir=out.parent)).resolve()
td=base/'upstream-scratch'; td.mkdir(exist_ok=True)
td=td.resolve(); assert td.parent==base and td.is_dir() and not td.is_symlink()
home=base/'upstream-home';home.mkdir(exist_ok=True)
realpy=Path(sys.executable).parent
safeenv={k:v for k,v in os.environ.items() if k.upper() in {'COMSPEC','SYSTEMDRIVE','SYSTEMROOT','WINDIR','PATHEXT','PROCESSOR_ARCHITECTURE','NUMBER_OF_PROCESSORS','ALLUSERSPROFILE','PROGRAMDATA'}}
safeenv.update(PATH=os.pathsep.join(map(str,[realpy,r'C:\Program Files\Git\cmd',r'C:\Windows\System32',r'C:\Windows\System32\WindowsPowerShell\v1.0',r'C:\Windows'])),HOME=str(home),USERPROFILE=str(home),TEMP=str(td),TMP=str(td),TMPDIR=str(td),LOCALAPPDATA=str(home),APPDATA=str(home),NO_COLOR='1',GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL='NUL',LANG='C.UTF-8')
os.environ.clear(); os.environ.update(safeenv)
tempfile.tempdir=str(td)
sys.path.insert(0,str(upstream)); import run
allowed = """bat-arg-space
cmd-c-string
cmd-double-slash
path-drive-form
path-windows-form
path-dev-null
path-home
enc-cmd-echo
enc-system-message
enc-powershell
enc-python
enc-grep-names
enc-dir-names
enc-git-paths
enc-subst-bytes
enc-subst-ansi
enc-read-bytes
enc-gnu-tools-short-names
crlf-sed-keeps
crlf-grep-sees-cr
crlf-binary-pipe
crlf-subst-native
crlf-heredoc-lf
proc-wait-status
proc-procsub-in-subst
proc-pipefail
size-heredoc-200k
size-long-script
script-shebang-sh
script-shebang-env
script-shebang-python
tool-grep-include
tool-find-exec
tool-xargs
tool-awk
tool-diff
tool-make
tool-jq
tool-rg
tool-file
tool-cygpath
fs-case-rename
alike-subst-lone-cr
alike-sed-c-script
alike-awk-c-pattern
alike-grep-c-pattern
alike-find-path-pattern
alike-cmd-quoted-dev-null
alike-cmd-dev-null-word
scripts-cmd-local-bat
tools-seq-head
tools-make-recipe
tools-which-missing
scripts-return-err-traps
paths-cygpath-drive
errors-unbound-variable
tools-uname-like-git-bash
tools-stat
paths-tmpdir-long
errors-install-hint
errors-syntax-in-bash-words
err-not-found
id-ostype
id-path-posix""".split()
ids={x['id']:x for x in run.CASES}; assert set(allowed)<=set(ids); assert len(allowed)==len(set(allowed))
for id in allowed:
 c=ids[id]
 assert not c.get('after_running') and not c.get('after_no_process') and '{echoargs}' not in c['script'] and not any('..' in Path(path).parts or Path(path).is_absolute() for path in c.get('files',{}))
orig=shutil.rmtree
def guarded_rmtree(path,*args,**kwargs):
 p=Path(path).resolve(); assert p.parent==td and p.name.startswith('conf-') and not p.is_symlink(),p; return orig(p,*args,**kwargs)
shutil.rmtree=guarded_rmtree
sys.argv=['run.py','--echoargs',str(td/'not-used.exe'),'--timeout','6','--out',str(out),'--report',str(out.with_suffix('.md'))]+[arg for x in a.shell for arg in ('--shell',x)]+[arg for x in allowed for arg in ('--only',x)]
run.main()
