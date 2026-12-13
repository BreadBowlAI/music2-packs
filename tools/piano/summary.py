import csv, statistics as st, sys
rows = list(csv.DictReader(open(sys.argv[1])))
for vel in sorted(set(r['vel'] for r in rows), key=float):
    rr = [r for r in rows if r['vel'] == vel]
    c = [float(r['cents']) for r in rr if r['cents']]
    l = [float(r['lufs400']) for r in rr]
    lm = [float(r['lufs400']) for r in rr if int(r['key']) <= 84]
    pk = [float(r['peak_db']) for r in rr]
    print(f"vel {vel}: cents median {st.median(c):+.1f}, worst {max(c, key=abs):+.1f}, over 5: {sum(abs(v)>5 for v in c)}, unmeasured {sum(1 for r in rr if not r['cents'])}; lufs400 {min(l):.1f}..{max(l):.1f} (to C6 {min(lm):.1f}..{max(lm):.1f}, sd {st.pstdev(lm):.2f}) median {st.median(l):.1f}; peak median {st.median(pk):.1f} max {max(pk):.1f}; click start max {max(float(r['click_start']) for r in rr):.1f} end max {max(float(r['click_end']) for r in rr):.1f}")
    for r in rr:
        if r['cents'] and abs(float(r['cents'])) > 5: print('   off:', r['name'], r['cents'])
