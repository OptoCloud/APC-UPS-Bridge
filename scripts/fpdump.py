import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import *
FP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
for a in sys.argv[1:]:
    l, n = a.split(':')
    path = os.path.join(FP, l + '.pretty', n + '.kicad_mod') if l != 'upsbridge' else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'upsbridge.pretty', n + '.kicad_mod')
    d = parse(open(path, encoding='utf8').read())
    print('==', a)
    for p in find(d, 'pad'):
        at = first(p, 'at'); sz = first(p, 'size'); dr = first(p, 'drill')
        print('  pad', repr(p[1]), p[2], p[3], 'at', [str(x) for x in at[1:]], 'size', [str(x) for x in sz[1:]], 'drill', [str(x) for x in dr[1:]] if dr else None)
    xs = []; ys = []
    for k in ('fp_line', 'fp_rect', 'fp_poly'):
        for g in find(d, k):
            lay = first(g, 'layer')[1]
            if lay not in ('F.CrtYd', 'F.Fab'):
                continue
            pts = [first(g, 'start'), first(g, 'end')] if k != 'fp_poly' else find(first(g, 'pts'), 'xy')
            for q in pts:
                if q: xs.append((lay, float(q[1]))); ys.append((lay, float(q[2])))
    for lay in ('F.Fab', 'F.CrtYd'):
        x = [v for l2, v in xs if l2 == lay]; y = [v for l2, v in ys if l2 == lay]
        if x: print('  ', lay, 'x', min(x), max(x), 'y', min(y), max(y))
