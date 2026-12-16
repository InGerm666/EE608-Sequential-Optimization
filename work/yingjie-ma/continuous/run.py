"""Run each stage in order. Limit numerical libraries to one thread."""
import hashlib
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'out' / 'continuous'
ROOT = HERE.parents[2]
STEPS = ('pipeline', 'masks', 'local', 'identifiability', 'checks', 'charts')


def digest(paths):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(paths)}


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    env = dict(os.environ, VECLIB_MAXIMUM_THREADS='1', OPENBLAS_NUM_THREADS='1',
               OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', MPLBACKEND='Agg',
               MPLCONFIGDIR=str(OUT / 'mpl'))
    start=perf_counter()
    info={'data':digest((ROOT/'data').glob('*.csv')),
          'scripts':digest([*HERE.glob('*.py'),HERE.parent/'stopping'/'model.py']),
          'complete':False}
    manifest=OUT/'run.json'
    manifest.write_text(json.dumps(info,indent=2))
    before=digest(OUT.glob('*.csv'))
    for stage in STEPS:
        subprocess.run([sys.executable,'-B',HERE/(stage+'.py')],env=env,cwd=ROOT,check=True)
    assert digest((ROOT/'data').glob('*.csv'))==info['data']
    after=digest(OUT.glob('*.csv'))
    mem=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    info.update(complete=True,results=after,seconds=round(perf_counter()-start,2),
                peak_child_MiB=round(mem/(1048576 if sys.platform=='darwin' else 1024),2),
                repeated_csv_match=after==before if before else None)
    manifest.write_text(json.dumps(info,indent=2))
    print(info['seconds'],'s,',info['peak_child_MiB'],'MiB peak. CSVs:',len(after),
          'matched previous:',info['repeated_csv_match'])


if __name__=='__main__':
    main()
