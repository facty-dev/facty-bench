import sys, json
sys.path.insert(0, '.')
from pathlib import Path
from bench.transfer import run_stock, run_facty

labels = json.loads(Path('corpus/expressjs-express/labels.json').read_text())
cases = sorted(c for c in Path('corpus/expressjs-express/cases').iterdir() if c.name in labels)
rows, skipped = [], []
for case in cases:
    try:
        stock = run_stock(case)
    except Exception as e:
        skipped.append((case.name, 'stock', str(e)[:60])); continue
    try:
        facty = run_facty(case)
    except Exception as e:
        skipped.append((case.name, 'facty', str(e)[:60])); continue
    exp = labels[case.name]
    rows.append((case.name, exp['verdict'], stock['verdict'], facty['verdict']))
n = len(rows)
for name, idx in (('stock', 2), ('facty', 3)):
    ok = sum(1 for r in rows if r[idx] == r[1])
    fb = sum(1 for r in rows if r[idx] == 'blocked' and r[1] == 'ready')
    miss = sum(1 for r in rows if r[idx] != 'blocked' and r[1] == 'blocked')
    print(f"{name}: acc={ok/max(1,n):.3f} false-blocks={fb} misses={miss} (n={n})")
dis = [(r[0], r[2], r[3], r[1]) for r in rows if r[2] != r[3]]
vr = sum(1 for c, s, f, e in dis if f == e and s != e)
sr = sum(1 for c, s, f, e in dis if s == e and f != e)
print(f"disagreements: {len(dis)}  facty-right: {vr}  stock-right: {sr}")
for c, s, f, e in dis[:10]:
    print(f"  {c:<20} stock={s:<8} facty={f:<8} label={e}")
print(f"skipped: {skipped}")
print("TRANSFERFULL")
