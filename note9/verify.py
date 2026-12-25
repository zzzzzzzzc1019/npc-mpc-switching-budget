"""Python 3.10+. Run with assertions. No external packages, MATLAB, or network required."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
import shutil,sys,csv
if not __debug__:raise RuntimeError('Enable assertions')
src=Path(__file__).resolve().parent
with TemporaryDirectory(dir=src) as w:
    tmp=Path(w)
    for f in ('binary.py','grid.py','dual.py','sweep.py','frontier.py','search.py','scores.csv'):
        shutil.copyfile(src/f,tmp/f)
    for f in ['frontier','sweep','search','dual','binary']:
        if '--quick' in sys.argv and f in ('binary','dual'):continue
        run([sys.executable,'-B',f+'.py'],cwd=w,check=True)
    for f in ['critical.csv','witnesses.csv','timing.csv','cross.csv']:
        assert list(csv.reader((tmp/f).read_text().splitlines()))==list(csv.reader((src/f).read_text().splitlines())),f
print('PASS (quick)' if '--quick' in sys.argv else 'PASS (all)')
