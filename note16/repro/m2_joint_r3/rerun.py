"""Full replay of the 33 short-block certificates, in independent PowerShell processes."""
import concurrent.futures,subprocess,pathlib,sys,json,time
root=pathlib.Path(__file__).resolve().parent
if not __debug__:raise RuntimeError()
def verify(i):
    r=subprocess.run(['pwsh','-NoProfile','-File',str(root/'high'/'reproduce.ps1'),'-Index',str(i),'-InputTable',str(root/'tails'/'input.txt')],capture_output=True)
    if r.returncode or ('Verified rectangle %d/33 '%i).encode() not in r.stdout:raise RuntimeError(i,r.stderr[-640:])
    return r.stdout.decode().strip()
t=time.monotonic()
with concurrent.futures.ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 3) as pool:
    a=list(pool.map(verify,range(1,34)))
out=dict(verified=len(a),seconds=time.monotonic()-t,rectangles=a)
(root/'short_replay.json').write_text(json.dumps(out,indent=1))
print('Verified',len(a),'time',round(out['seconds'],2))
