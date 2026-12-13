"""Extract a tar archive safely into a folder: regular files and folders only, no links, no paths
that climb out. python -I untar.py <archive> <out folder>"""
import os, sys, tarfile
arc, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
root = os.path.realpath(out)
n = 0
with tarfile.open(arc) as t:
    for m in t:
        p = os.path.realpath(os.path.join(out, m.name))
        if not (p == root or p.startswith(root + os.sep)):
            print('skip (outside):', m.name); continue
        if m.isdir():
            os.makedirs(p, exist_ok=True)
        elif m.isfile():
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with t.extractfile(m) as f, open(p, 'wb') as g:
                while True:
                    b = f.read(1 << 20)
                    if not b: break
                    g.write(b)
            n += 1
        else:
            print('skip (not a file):', m.name)
print(n, 'files')
