"""Extract a zip safely: regular files only, no paths that climb out. python -I unzip.py <zip> <out>"""
import os, sys, zipfile
arc, out = sys.argv[1], sys.argv[2]
root = os.path.realpath(out)
os.makedirs(out, exist_ok=True)
n = 0
with zipfile.ZipFile(arc) as z:
    bad = z.testzip()
    if bad:
        raise SystemExit(f'corrupt member: {bad}')
    for m in z.infolist():
        p = os.path.realpath(os.path.join(out, m.filename))
        if not (p == root or p.startswith(root + os.sep)):
            print('skip (outside):', m.filename); continue
        if m.is_dir():
            os.makedirs(p, exist_ok=True); continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with z.open(m) as f, open(p, 'wb') as g:
            while True:
                b = f.read(1 << 20)
                if not b: break
                g.write(b)
        n += 1
print(n, 'files')
