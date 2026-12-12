"""Grid router for the UPSBridge board.

Loads the placed board written by gen_pcb.py, routes every net with an A* search on a
0.05 mm grid (signals on the two outer layers, 45-degree moves, through vias; the two inner layers are ground planes), drops a via to the ground
plane next to every SMD ground pad, fills the zones and saves the board.

The isolation gap is a hard obstacle on both layers, so nothing can be routed across it.
"""
import heapq
import math
import os
import sys

import numpy as np
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_pcb as G  # noqa: E402

RES = 0.05
NX = int(round(G.L / RES)) + 1
NY = int(round(G.W / RES)) + 1
N = NX * NY
CL = 0.2 + 0.03                 # routed clearance (net class clearance is 0.2)
CLASSES = {'s': 0.125, 'p': 0.2, 'v': 0.3}   # half widths: signal, power, via
VIA_D, VIA_DRILL = 0.6, 0.3
EDGE = 0.3
GAP_HALF = G.GAP / 2

own = {c: [np.zeros((NY, NX), np.int32), np.zeros((NY, NX), np.int32)] for c in CLASSES}
holeblock = np.zeros((NY, NX), bool)
YY, XX = np.mgrid[0:NY, 0:NX]


def window(x0, y0, x1, y1):
    ix0 = max(0, int(math.floor(x0 / RES)))
    ix1 = min(NX - 1, int(math.ceil(x1 / RES)))
    iy0 = max(0, int(math.floor(y0 / RES)))
    iy1 = min(NY - 1, int(math.ceil(y1 / RES)))
    return ix0, iy0, ix1, iy1


def claim(arr, sl, mask, net):
    a = arr[sl]
    if net < 0:
        a[mask] = -1
    else:
        a[mask & (a == 0)] = net
        a[mask & (a != net)] = -1


def mark(shape, layers, net, extra=0.0):
    """shape: ('rect', x0,y0,x1,y1) | ('circ', x,y,r) | ('seg', x0,y0,x1,y1,hw)"""
    for c, hw in CLASSES.items():
        infl = CL + hw + extra
        if shape[0] == 'rect':
            _, x0, y0, x1, y1 = shape
            wx = window(x0 - infl, y0 - infl, x1 + infl, y1 + infl)
        elif shape[0] == 'circ':
            _, x, y, r = shape
            wx = window(x - r - infl, y - r - infl, x + r + infl, y + r + infl)
        else:
            _, x0, y0, x1, y1, r = shape
            wx = window(min(x0, x1) - r - infl, min(y0, y1) - r - infl, max(x0, x1) + r + infl, max(y0, y1) + r + infl)
        ix0, iy0, ix1, iy1 = wx
        if ix1 < ix0 or iy1 < iy0:
            continue
        sl = (slice(iy0, iy1 + 1), slice(ix0, ix1 + 1))
        px = XX[sl] * RES
        py = YY[sl] * RES
        if shape[0] == 'rect':
            dx = np.maximum(np.maximum(x0 - px, px - x1), 0)
            dy = np.maximum(np.maximum(y0 - py, py - y1), 0)
            m = np.hypot(dx, dy) <= infl
        elif shape[0] == 'circ':
            m = np.hypot(px - x, py - y) <= r + infl
        else:
            vx, vy = x1 - x0, y1 - y0
            ll = vx * vx + vy * vy
            if ll == 0:
                d = np.hypot(px - x0, py - y0)
            else:
                t = np.clip(((px - x0) * vx + (py - y0) * vy) / ll, 0, 1)
                d = np.hypot(px - (x0 + t * vx), py - (y0 + t * vy))
            m = d <= r + infl
        for l in layers:
            claim(own[c][l], sl, m, net)


def block_hole(x, y, r):
    ix0, iy0, ix1, iy1 = window(x - r, y - r, x + r, y + r)
    sl = (slice(iy0, iy1 + 1), slice(ix0, ix1 + 1))
    holeblock[sl] |= np.hypot(XX[sl] * RES - x, YY[sl] * RES - y) <= r


# ------------------------------------------------------------------ board model
board = pcbnew.LoadBoard(os.path.join(G.PROJ, G.NAME + '.kicad_pcb'))
for t in list(board.GetTracks()):
    board.Remove(t)

netcode = {}
netobj = {}
for name, ni in board.GetNetsByName().items():
    name = str(name)
    if name:
        netcode[name] = ni.GetNetCode() + 1
        netobj[name] = ni

pads = {}      # (ref, num) -> dict


def bmm(v, o):
    return pcbnew.ToMM(v) - o


for fp in board.GetFootprints():
    ref = fp.GetReference()
    for pad in fp.Pads():
        bb = pad.GetBoundingBox()
        x0, y0, x1, y1 = bmm(bb.GetLeft(), G.OX), bmm(bb.GetTop(), G.OY), bmm(bb.GetRight(), G.OX), bmm(bb.GetBottom(), G.OY)
        cx, cy = bmm(pad.GetPosition().x, G.OX), bmm(pad.GetPosition().y, G.OY)
        tht = pad.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH)
        npth = pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
        layers = (0, 1) if tht else (0,)
        net = str(pad.GetNetname())
        code = netcode.get(net, -1)
        drill = pcbnew.ToMM(pad.GetDrillSize().x) if tht else 0
        if npth:
            keep = G.HOLE_KEEP if ref.startswith('H') else 0.3
            mark(('circ', cx, cy, drill / 2), (0, 1), -1, extra=keep - CL + 0.05)
            block_hole(cx, cy, drill / 2 + 0.45 + VIA_DRILL / 2 + 0.05)
            continue
        if pad.GetShape(pcbnew.F_Cu) == pcbnew.PAD_SHAPE_CIRCLE:
            shape = ('circ', cx, cy, (x1 - x0) / 2)
        else:
            shape = ('rect', x0, y0, x1, y1)
        mark(shape, layers, code)
        if not tht:
            # no via in or against a surface-mount pad, not even one of the same net: an open via
            # hole there wicks solder off the pad (weak joints, tombstoned 0603 parts)
            g = VIA_D / 2 + 0.15
            ix0, iy0, ix1, iy1 = window(x0 - g, y0 - g, x1 + g, y1 + g)
            holeblock[iy0:iy1 + 1, ix0:ix1 + 1] = True
        if tht:
            block_hole(cx, cy, drill / 2 + 0.45 + VIA_DRILL / 2 + 0.05)
        if pad.GetNumber():
            pads.setdefault((ref, pad.GetNumber()), []).append(
                dict(x=cx, y=cy, layers=layers, net=net, box=(x0, y0, x1, y1), tht=tht))

# board edge and isolation gap: blocked for everything
for c, hw in CLASSES.items():
    e = EDGE + hw + 0.05
    g = GAP_HALF + hw + 0.02
    px = XX * RES
    py = YY * RES
    m = (px < e) | (px > G.L - e) | (py < e) | (py > G.W - e) | ((px > G.XB - g) & (px < G.XB + g))
    for l in (0, 1):
        own[c][l][m] = -1

tracks = []     # (net, layer, x0,y0,x1,y1,width)
vias = []       # (net, x, y)
tree = {}       # net -> set of (layer, iy, ix)

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
VIA_COST = 260            # a via costs about as much as 13 mm of detour (two vias: a straight run on the back wins)
TURN = 4


def cell(x, y):
    return int(round(y / RES)), int(round(x / RES))


def astar(net, cls, starts, targets, allow_via=True, bottom_cost=1.0, via_cost=VIA_COST, layers_ok=(0, 1)):
    """starts: list of (layer, iy, ix); targets: set of (layer, iy, ix).  Returns list of nodes."""
    code = netcode[net]
    hw_maps = []
    for l in (0, 1):
        a = own[cls][l]
        hw_maps.append(((a == 0) | (a == code)).tobytes())
    va = [((own['v'][l] == 0) | (own['v'][l] == code)) for l in (0, 1)]
    viaok = (va[0] & va[1] & ~holeblock).tobytes()
    tl = list(targets)
    # heuristic sample points
    samp = tl if len(tl) <= 12 else [tl[i] for i in range(0, len(tl), max(1, len(tl) // 12))]

    def h(iy, ix):
        best = 1 << 30
        for (_, ty, tx) in samp:
            dx = abs(tx - ix)
            dy = abs(ty - iy)
            d = 10 * max(dx, dy) + 4 * min(dx, dy)
            if d < best:
                best = d
        return best
    openq = []
    g = {}
    parent = {}
    for (l, iy, ix) in starts:
        s = (l, iy, ix, -1)
        g[s] = 0
        heapq.heappush(openq, (h(iy, ix), 0, s))
    closed = set()
    count = 0
    while openq:
        f, gc, s = heapq.heappop(openq)
        if s in closed:
            continue
        closed.add(s)
        l, iy, ix, d = s
        if (l, iy, ix) in targets:
            path = [s]
            while s in parent:
                s = parent[s]
                path.append(s)
            return [(p[0], p[1], p[2]) for p in reversed(path)]
        count += 1
        if count > 3000000:
            break
        pm = hw_maps[l]
        lc = bottom_cost if l == 1 else 1.0
        for nd, (dx, dy) in enumerate(DIRS):
            jx, jy = ix + dx, iy + dy
            if jx < 0 or jy < 0 or jx >= NX or jy >= NY:
                continue
            if not pm[jy * NX + jx] and (l, jy, jx) not in targets:
                continue
            step = (14 if dx and dy else 10) * lc
            if d != -1 and nd != d:
                dd = abs(nd - d)
                dd = min(dd, 8 - dd)
                step += TURN * dd * dd
            ns = (l, jy, jx, nd)
            ng = gc + step
            if ng < g.get(ns, 1 << 60):
                g[ns] = ng
                parent[ns] = s
                heapq.heappush(openq, (ng + h(jy, jx), ng, ns))
        if allow_via and viaok[iy * NX + ix] and (1 - l) in layers_ok:
            ns = (1 - l, iy, ix, -1)
            ng = gc + via_cost
            if ng < g.get(ns, 1 << 60):
                g[ns] = ng
                parent[ns] = s
                heapq.heappush(openq, (ng + h(iy, ix), ng, ns))
    return None


def commit(net, path, width, pad_from=None, pad_to=None):
    """Turn a node path into track segments / vias and mark them as obstacles."""
    code = netcode[net]
    t = tree.setdefault(net, set())
    pts = []     # (layer, x, y)
    for (l, iy, ix) in path:
        pts.append((l, ix * RES, iy * RES))
        t.add((l, iy, ix))
    segs = []
    # exact pad centres at both ends
    if pad_from is not None and (abs(pad_from['x'] - pts[0][1]) > 1e-6 or abs(pad_from['y'] - pts[0][2]) > 1e-6):
        segs.append((pts[0][0], pad_from['x'], pad_from['y'], pts[0][1], pts[0][2]))
    i = 0
    while i < len(pts) - 1:
        l, x, y = pts[i]
        l2, x2, y2 = pts[i + 1]
        if l2 != l:
            vias.append((net, x, y))
            for ll in (0, 1):
                mark(('circ', x, y, VIA_D / 2), (ll,), code)
            block_hole(x, y, VIA_DRILL / 2 + 0.45 + VIA_DRILL / 2 + 0.05)
            i += 1
            continue
        j = i + 1
        dx, dy = round(x2 - x, 6), round(y2 - y, 6)
        while j + 1 < len(pts) and pts[j + 1][0] == l and \
                (round(pts[j + 1][1] - pts[j][1], 6), round(pts[j + 1][2] - pts[j][2], 6)) == (dx, dy):
            j += 1
        segs.append((l, x, y, pts[j][1], pts[j][2]))
        i = j
    if pad_to is not None and (abs(pad_to['x'] - pts[-1][1]) > 1e-6 or abs(pad_to['y'] - pts[-1][2]) > 1e-6):
        segs.append((pts[-1][0], pts[-1][1], pts[-1][2], pad_to['x'], pad_to['y']))
    for (l, x0, y0, x1, y1) in segs:
        tracks.append((net, l, x0, y0, x1, y1, width))
        mark(('seg', x0, y0, x1, y1, width / 2), (l,), code)
    # where the new path lands in the middle of an existing segment, split that segment so
    # both become end-to-end joints (KiCad reports a T-joint in mid-segment as a dangling end)
    for (l, x, y) in (pts[0], pts[-1]):
        split_at(net, l, x, y)


def split_at(net, l, x, y):
    for i, (n, tl, x0, y0, x1, y1, w) in enumerate(tracks):
        if n != net or tl != l:
            continue
        vx, vy = x1 - x0, y1 - y0
        ll = vx * vx + vy * vy
        if ll < 1e-9:
            continue
        t = ((x - x0) * vx + (y - y0) * vy) / ll
        if t <= 1e-6 or t >= 1 - 1e-6:
            continue
        if math.hypot(x0 + t * vx - x, y0 + t * vy - y) > 1e-6:
            continue
        tracks[i] = (n, tl, x0, y0, x, y, w)
        tracks.append((n, tl, x, y, x1, y1, w))
        return


def pad_nodes(p):
    iy, ix = cell(p['x'], p['y'])
    return [(l, iy, ix) for l in p['layers']]


def get_pad(spec):
    ref, num = spec.split('.')
    return pads[(ref, num)][0]


failed = []


def route_net(net, order=None, width=0.25, **kw):
    """Connect the pads of a net one after another to the growing tree."""
    cls = 'p' if width > 0.3 else 's'
    plist = [(k, p) for k, lst in pads.items() for p in lst if p['net'] == net]
    if order:
        chosen = [get_pad(s) for s in order]
        for s, c in zip(order, chosen):
            assert c['net'] == net, (net, s, c['net'])
        rest = [p for _, p in plist if all(p is not c for c in chosen)]
    else:
        chosen = [plist[0][1]]
        rest = [p for _, p in plist[1:]]
    # fresh=True: a local group of pads joined only to each other (the rest of the net is reached through a plane)
    if kw.pop('fresh', False):
        t, rest = set(), []
    else:
        t = tree.setdefault(net, set())
    first = chosen[0]
    t.update(pad_nodes(first))
    todo = chosen[1:]
    connected = [first]
    while todo or rest:
        if todo:
            p = todo.pop(0)
        else:
            # nearest remaining pad to anything connected
            p = min(rest, key=lambda q: min(math.hypot(q['x'] - c['x'], q['y'] - c['y']) for c in connected))
            rest.remove(p)
        starts = pad_nodes(p)
        if any(s in t for s in starts):
            connected.append(p)
            continue
        path = astar(net, cls, starts, t, **kw)
        if path is None and cls == 'p':
            path = astar(net, 's', starts, t, **kw)
            w = 0.25
        else:
            w = width
        if path is None:
            failed.append((net, p))
            print('  FAILED', net, 'pad at', round(p['x'], 2), round(p['y'], 2))
            continue
        commit(net, path, w, pad_from=p)
        t.update(starts)
        t.update(path)
        connected.append(p)


def via_at(net, spec, x, y, width=0.25):
    """Straight stub from a pad to a via at a chosen spot (for pads that tracks would otherwise wall in)."""
    p = get_pad(spec)
    assert p['net'] == net, (net, spec)
    iy0, ix0 = cell(p['x'], p['y'])
    iy1, ix1 = cell(x, y)
    n = max(abs(ix1 - ix0), abs(iy1 - iy0))
    path = [(0, int(round(iy0 + (iy1 - iy0) * k / n)), int(round(ix0 + (ix1 - ix0) * k / n))) for k in range(n + 1)]
    commit(net, path + [(1, iy1, ix1)], width, pad_from=p)
    tree.setdefault(net, set()).update(pad_nodes(p))


def ground_vias(net, skip=(), only=None):
    """Short stub + via to the plane for every SMD pad of a ground net."""
    code = netcode[net]
    for (ref, num), lst in sorted(pads.items()):
        for p in lst:
            if p['net'] != net or p['tht'] or ref in skip or (only and ref not in only):
                continue
            va = [((own['v'][l] == 0) | (own['v'][l] == code)) for l in (0, 1)]
            ok = va[0] & va[1] & ~holeblock
            iy, ix = cell(p['y'] and p['x'], p['y'])
            iy, ix = cell(p['x'], p['y'])
            # candidate via sites near the pad, cheapest first
            r = int(3.0 / RES)
            y0, y1, x0, x1 = max(0, iy - r), min(NY, iy + r + 1), max(0, ix - r), min(NX, ix + r + 1)
            sub = ok[y0:y1, x0:x1]
            ys, xs = np.nonzero(sub)
            if len(ys) == 0:
                failed.append((net, p))
                print('  NO VIA SITE', ref, num)
                continue
            d = np.hypot(ys + y0 - iy, xs + x0 - ix)
            # keep the via off the pad itself (no via-in-pad): at least 0.55 mm from the pad box
            bx0, by0, bx1, by1 = p['box']
            px, py = (xs + x0) * RES, (ys + y0) * RES
            ddx = np.maximum(np.maximum(bx0 - px, px - bx1), 0)
            ddy = np.maximum(np.maximum(by0 - py, py - by1), 0)
            far = np.hypot(ddx, ddy) >= 0.45
            idx = np.argsort(d)
            done = False
            tried = 0
            for k in idx:
                if not far[k]:
                    continue
                tried += 1
                if tried > 320:
                    break
                if tried % 8 != 1:
                    continue
                tgt = {(0, int(ys[k] + y0), int(xs[k] + x0))}
                path = astar(net, 's', [(0, iy, ix)], tgt, allow_via=False)
                if path is None:
                    continue
                if len(path) * RES > 6.0:
                    continue
                last = path[-1]
                commit(net, path + [(1, last[1], last[2])], 0.3, pad_from=p)
                done = True
                break
            if not done:
                # no free via site close by: tie the pad to the nearest ground copper instead
                tgt = set(tree.get(net, ())) - {(0, iy, ix)}
                path = astar(net, 's', [(0, iy, ix)], tgt) if tgt else None
                if path is None:
                    failed.append((net, p))
                    print('  GROUND VIA FAILED', ref, num)
                else:
                    commit(net, path, 0.3, pad_from=p)
                    print('  ground pad', ref, num, 'tied to existing ground track (no via site)')


def write_board():
    for (net, l, x0, y0, x1, y1, w) in tracks:
        if abs(x0 - x1) < 1e-6 and abs(y0 - y1) < 1e-6:
            continue
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(G.P(x0, y0))
        t.SetEnd(G.P(x1, y1))
        t.SetWidth(G.mm(w))
        t.SetLayer(pcbnew.F_Cu if l == 0 else pcbnew.B_Cu)
        t.SetNet(netobj[net])
        board.Add(t)
    for (net, x, y) in vias:
        v = pcbnew.PCB_VIA(board)
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetPosition(G.P(x, y))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetDrill(G.mm(VIA_DRILL))
        v.SetWidth(pcbnew.F_Cu, G.mm(VIA_D))
        v.SetNet(netobj[net])
        board.Add(v)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    # pour clean-up: stitch weakly tied islands to the other layer, drop fragments that cannot be stitched
    import stitch
    hc = [(G.PLACE[h][0], G.PLACE[h][1]) for h in ('H1', 'H2', 'H3', 'H4')]
    if stitch.neat(board, [(0.3, G.XB - GAP_HALF), (G.XB + GAP_HALF, G.L - 0.3)], G.W, hc, G.OX, G.OY,
                   ring_r=G.HOLE_RING_R, ring_n=G.HOLE_RING_N, hole_r=G.HOLE_RING_R + 1.0):
        filler.Fill(board.Zones())
    for _ in range(3):
        if not stitch.stitch(board):
            break
        filler.Fill(board.Zones())
    for _ in range(3):
        if not stitch.prune(board):
            break
        filler.Fill(board.Zones())
    # vias stay where the circuit wants them; the lettering on the back is nudged into the spaces between them
    stitch.fit_text(board, G.OX, G.OY, G.L, G.W, G.XB, G.GAP)
    print('pour islands after clean-up:')
    stitch.report(board)
    pro = os.path.join(G.PROJ, G.NAME + '.kicad_pro')
    keep = open(pro).read()
    pcbnew.SaveBoard(os.path.join(G.PROJ, G.NAME + '.kicad_pcb'), board)
    open(pro, 'w').write(keep)


def main():
    import plan
    plan.run(sys.modules[__name__])
    print('tracks', len(tracks), 'vias', len(vias), 'failed', len(failed))
    write_board()


if __name__ == '__main__':
    main()
