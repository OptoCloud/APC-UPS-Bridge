"""Ground pour clean-up, run by route.py after the first zone fill.

KiCad already drops pour islands that touch nothing.  What is left are islands that are
connected, but only through one pad or one via.  For each such island this
  1. adds stitching vias to the pour of the same net on the other layer until it has two, and
  2. if no via fits and the island is small, adds a no-fill rule area so the fragment disappears.
"""
import math

import pcbnew

VIA_D, VIA_DRILL = 0.6, 0.3
RING = 0.45            # via copper radius + margin that must lie inside the pour on both layers
SMALL = 8.0            # mm2: islands below this that cannot be stitched are removed
WANT = 2               # vias per island


def mm(v):
    return pcbnew.FromMM(float(v))


def inside(polys, idx, x, y, r=RING):
    """Centre and a ring of points all inside island idx (idx = -1: any island)."""
    if not polys.Contains(pcbnew.VECTOR2I(mm(x), mm(y)), idx):
        return False
    for k in range(12):
        a = k * math.pi / 6
        if not polys.Contains(pcbnew.VECTOR2I(mm(x + r * math.cos(a)), mm(y + r * math.sin(a))), idx):
            return False
    return True


def islands(board):
    out = []
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for lay in (pcbnew.F_Cu, pcbnew.B_Cu):
            if not z.IsOnLayer(lay):
                continue
            polys = z.GetFilledPolysList(lay)
            for i in range(polys.OutlineCount()):
                o = polys.Outline(i)
                out.append(dict(zone=z, layer=lay, polys=polys, idx=i, area=abs(o.Area()) / 1e12, bbox=o.BBox()))
    return out


def via_points(board, net):
    return [(pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y)) for t in board.GetTracks()
            if t.GetClass() == 'PCB_VIA' and t.GetNetCode() == net]


def count_vias(isl, vias):
    return [v for v in vias if isl['polys'].Contains(pcbnew.VECTOR2I(mm(v[0]), mm(v[1])), isl['idx'])]


PWR = []               # outlines of the power islands on In2: no ground stitching vias through them


def obstacles(board, silk=True):
    PWR[:] = [z.Outline() for z in board.Zones() if z.GetZoneName().startswith('PWR_')]
    holes = []      # (x, y, radius) of every drilled hole
    boxes = []      # SMD pad boxes on either side, grown
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            holes.append((pcbnew.ToMM(t.GetPosition().x), pcbnew.ToMM(t.GetPosition().y), VIA_DRILL / 2))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            p = pad.GetPosition()
            d = pad.GetDrillSize()
            if d.x > 0:
                holes.append((pcbnew.ToMM(p.x), pcbnew.ToMM(p.y), pcbnew.ToMM(max(d.x, d.y)) / 2))
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                continue                   # bare hole: the round hole test above is enough
            bb = pad.GetBoundingBox()
            g = 0.3 + VIA_D / 2 + 0.1
            boxes.append((pcbnew.ToMM(bb.GetLeft()) - g, pcbnew.ToMM(bb.GetTop()) - g,
                          pcbnew.ToMM(bb.GetRight()) + g, pcbnew.ToMM(bb.GetBottom()) + g))
    if not silk:
        return holes, boxes
    layers = (pcbnew.B_SilkS,) if silk == 'bottom' else (pcbnew.F_SilkS, pcbnew.B_SilkS)
    for d in board.GetDrawings():          # keep vias out from under silkscreen text
        if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() in layers:
            bb = d.GetBoundingBox()
            g = VIA_D / 2 + 0.2
            boxes.append((pcbnew.ToMM(bb.GetLeft()) - g, pcbnew.ToMM(bb.GetTop()) - g,
                          pcbnew.ToMM(bb.GetRight()) + g, pcbnew.ToMM(bb.GetBottom()) + g))
    if silk == 'bottom':
        return holes, boxes
    for fp in board.GetFootprints():       # and from under reference designators on silkscreen
        r = fp.Reference()
        if r.GetLayer() == pcbnew.F_SilkS:
            bb = r.GetBoundingBox()
            g = VIA_D / 2 + 0.2
            boxes.append((pcbnew.ToMM(bb.GetLeft()) - g, pcbnew.ToMM(bb.GetTop()) - g,
                          pcbnew.ToMM(bb.GetRight()) + g, pcbnew.ToMM(bb.GetBottom()) + g))
    return holes, boxes


def site_ok(x, y, holes, boxes, gap=0.75):
    for o in PWR:
        if o.Contains(pcbnew.VECTOR2I(mm(x), mm(y)), -1, mm(0.7)):
            return False
    for (hx, hy, hr) in holes:
        if math.hypot(x - hx, y - hy) < hr + VIA_DRILL / 2 + gap:
            return False
    for (x0, y0, x1, y1) in boxes:
        if x0 <= x <= x1 and y0 <= y <= y1:
            return False
    return True


def add_via(board, net, x, y):
    v = pcbnew.PCB_VIA(board)
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    v.SetDrill(mm(VIA_DRILL))
    v.SetWidth(pcbnew.F_Cu, mm(VIA_D))
    v.SetNet(net)
    board.Add(v)


def stitch(board, log=print):
    """Add stitching vias.  Returns the number added."""
    added = 0
    holes, boxes = obstacles(board)
    for isl in islands(board):
        z = isl['zone']
        net = z.GetNetCode()
        if isl['area'] > 150:
            continue
        other = z.GetFilledPolysList(pcbnew.B_Cu if isl['layer'] == pcbnew.F_Cu else pcbnew.F_Cu)
        have = count_vias(isl, via_points(board, net))
        need = WANT - len(have)
        if need <= 0:
            continue
        bb = isl['bbox']
        x0, x1 = pcbnew.ToMM(bb.GetLeft()), pcbnew.ToMM(bb.GetRight())
        y0, y1 = pcbnew.ToMM(bb.GetTop()), pcbnew.ToMM(bb.GetBottom())
        cands = []
        y = y0
        while y <= y1:
            x = x0
            while x <= x1:
                if site_ok(x, y, holes, boxes) and inside(isl['polys'], isl['idx'], x, y) and inside(other, -1, x, y):
                    cands.append((x, y))
                x += 0.25
            y += 0.25
        placed = list(have)
        for _ in range(need):
            cands = [c for c in cands if all(math.hypot(c[0] - p[0], c[1] - p[1]) >= 1.5 for p in placed)]
            if not cands:
                break
            if placed:
                c = max(cands, key=lambda q: min(math.hypot(q[0] - p[0], q[1] - p[1]) for p in placed))
            else:
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                c = min(cands, key=lambda q: math.hypot(q[0] - cx, q[1] - cy))
            add_via(board, z.GetNet(), c[0], c[1])
            holes.append((c[0], c[1], VIA_DRILL / 2))
            placed.append(c)
            added += 1
            log('  stitch via %s %s at %.2f, %.2f' % (z.GetZoneName(), board.GetLayerName(isl['layer']), c[0] - 100, c[1] - 60))
    return added


def neat(board, domains, height, hole_centres, ox, oy, pitch=2.0, inset=1.5, hole_r=3.4, ring_r=2.5, ring_n=12, log=print):
    """Regular stitching: a ring of vias around each mounting hole, a via fence along the edges of
    each ground domain (fence positions that would crowd a ring are left out) and an evenly spaced
    grid inside, aligned with the fence.

    domains: [(x_left, x_right)] in board mm.  Positions that hit a pad, a hole or a track are
    skipped, never moved, so the pattern stays regular.
    """
    added = 0
    holes, boxes = obstacles(board, silk=False)         # electrical pattern first; text is fitted afterwards
    zones = [z for z in board.Zones() if not z.GetIsRuleArea() and z.IsOnLayer(pcbnew.F_Cu) and z.IsOnLayer(pcbnew.B_Cu)]

    def try_add(x, y, placed, spacing=1.4, gap=0.75, rr=RING):
        ax, ay = x + ox, y + oy
        if any(math.hypot(x - p[0], y - p[1]) < spacing for p in placed):
            return False
        if not site_ok(ax, ay, holes, boxes, gap):
            return False
        for z in zones:
            if inside(z.GetFilledPolysList(pcbnew.F_Cu), -1, ax, ay, rr) and inside(z.GetFilledPolysList(pcbnew.B_Cu), -1, ax, ay, rr):
                add_via(board, z.GetNet(), ax, ay)
                holes.append((ax, ay, VIA_DRILL / 2))
                placed.append((x, y))
                return True
        return False

    for (xl, xr) in domains:
        placed = []
        x0, x1, y0, y1 = xl + inset, xr - inset, inset, height - inset
        nx = max(1, int(round((x1 - x0) / pitch)))
        ny = max(1, int(round((y1 - y0) / pitch)))
        px, py = (x1 - x0) / nx, (y1 - y0) / ny
        xs = [x0 + k * px for k in range(nx + 1)]
        ys = [y0 + k * py for k in range(ny + 1)]
        near = [h for h in hole_centres if xl - 1 < h[0] < xr + 1]

        def clear_of_holes(x, y):
            return all(math.hypot(x - h[0], y - h[1]) >= hole_r - 0.05 for h in near)
        n_r = 0
        for h in near:
            for k in range(ring_n):
                a = 2 * math.pi * (k + 0.5) / ring_n
                if try_add(h[0] + ring_r * math.cos(a), h[1] + ring_r * math.sin(a), placed, 1.0, 0.55, 0.33):
                    n_r += 1
        fence = [(x, y0) for x in xs] + [(x, y1) for x in xs] + [(x0, y) for y in ys[1:-1]] + [(x1, y) for y in ys[1:-1]]
        n_f = 0
        for (x, y) in fence:
            if clear_of_holes(x, y) and try_add(x, y, placed):
                n_f += 1
        n_g = 0
        for iy in range(2, ny - 1, 2):
            for ix in range(2, nx - 1, 2):
                x, y = xs[ix], ys[iy]
                if clear_of_holes(x, y) and try_add(x, y, placed):
                    n_g += 1
        added += n_r + n_f + n_g
        log('  stitching x %.1f..%.1f: %d hole-ring vias, %d edge vias (pitch %.2f x %.2f mm), %d grid vias (pitch %.2f x %.2f mm)'
            % (xl, xr, n_r, n_f, px, py, n_g, 2 * px, 2 * py))
    return added


def prune(board, log=print):
    """Remove small islands that still hang on fewer than two vias.  Returns the number removed."""
    n = 0
    for isl in islands(board):
        z = isl['zone']
        if isl['area'] >= SMALL:
            continue
        if len(count_vias(isl, via_points(board, z.GetNetCode()))) >= WANT:
            continue
        ps = pcbnew.SHAPE_POLY_SET()
        ps.AddOutline(isl['polys'].Outline(isl['idx']))
        ps.Inflate(mm(0.12), pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, mm(0.01))
        ps.Simplify()
        k = pcbnew.ZONE(board)
        ls = pcbnew.LSET()
        ls.AddLayer(isl['layer'])
        k.SetLayerSet(ls)
        n += 1
        k.SetZoneName('NO_FILL_%d' % n)
        k.SetIsRuleArea(True)
        k.SetDoNotAllowZoneFills(True)
        k.SetDoNotAllowTracks(False)
        k.SetDoNotAllowVias(False)
        k.SetDoNotAllowPads(False)
        k.SetDoNotAllowFootprints(False)
        o = k.Outline()
        o.NewOutline()
        src = ps.Outline(0)
        for i in range(src.PointCount()):
            p = src.CPoint(i)
            o.Append(p.x, p.y)
        board.Add(k)
        bb = isl['bbox']
        log('  removed %.1f mm2 fragment of %s on %s near %.1f, %.1f' % (
            isl['area'], z.GetZoneName(), board.GetLayerName(isl['layer']),
            pcbnew.ToMM(bb.GetCenter().x) - 100, pcbnew.ToMM(bb.GetCenter().y) - 60))
    return n


def report(board, log=print):
    for isl in islands(board):
        z = isl['zone']
        nv = len(count_vias(isl, via_points(board, z.GetNetCode())))
        bb = isl['bbox']
        log('  %-13s %-5s %7.1f mm2  vias %2d  centre %.1f, %.1f' % (
            z.GetZoneName(), board.GetLayerName(isl['layer']), isl['area'], nv,
            pcbnew.ToMM(bb.GetCenter().x) - 100, pcbnew.ToMM(bb.GetCenter().y) - 60))


def fit_text(board, ox, oy, length, height, xb, gap, reach=4.0, step=0.25, log=print):
    """Move each text on the back silkscreen to the nearest spot where no drilled hole (via or
    through-hole pad) lies under it.  Nothing electrical is touched.  Text that sits in the
    isolation gap is left alone."""
    holes = []
    for t in board.GetTracks():
        if t.GetClass() == 'PCB_VIA':
            holes.append((pcbnew.ToMM(t.GetPosition().x) - ox, pcbnew.ToMM(t.GetPosition().y) - oy, 0.3))
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            d = pad.GetDrillSize()
            if d.x > 0:
                r = max(pcbnew.ToMM(pad.GetBoundingBox().GetWidth()), pcbnew.ToMM(d.x)) / 2
                holes.append((pcbnew.ToMM(pad.GetPosition().x) - ox, pcbnew.ToMM(pad.GetPosition().y) - oy, r))
    texts = [d for d in board.GetDrawings() if isinstance(d, pcbnew.PCB_TEXT) and d.GetLayer() == pcbnew.B_SilkS]

    def box(t):
        bb = t.GetBoundingBox()
        return (pcbnew.ToMM(bb.GetLeft()) - ox, pcbnew.ToMM(bb.GetTop()) - oy,
                pcbnew.ToMM(bb.GetRight()) - ox, pcbnew.ToMM(bb.GetBottom()) - oy)

    def clear(b, others):
        x0, y0, x1, y1 = b
        if x0 < 0.8 or y0 < 0.8 or x1 > length - 0.8 or y1 > height - 0.8:
            return False
        if x0 < xb + gap / 2 + 0.3 and x1 > xb - gap / 2 - 0.3:          # do not straddle the gap edge
            return False
        for (hx, hy, hr) in holes:
            dx = max(x0 - hx, 0, hx - x1)
            dy = max(y0 - hy, 0, hy - y1)
            if math.hypot(dx, dy) < hr + 0.12:
                return False
        for o in others:
            if x0 < o[2] + 0.3 and o[0] < x1 + 0.3 and y0 < o[3] + 0.3 and o[1] < y1 + 0.3:
                return False
        return True

    placed = []
    n = int(reach / step)
    offs = sorted(((i * step, j * step) for i in range(-n, n + 1) for j in range(-n, n + 1)), key=lambda o: math.hypot(o[0], 1.5 * o[1]))
    art = [t for t in texts if pcbnew.ToMM(t.GetTextHeight()) >= 1.8 or t.GetText() in ('UPS', 'bOoM?')]
    for t in art:                                 # the big artwork stays put; other text keeps clear of it
        placed.append(box(t))
    texts = [t for t in texts if all(t is not q for q in art)]
    for t in sorted(texts, key=lambda q: -q.GetBoundingBox().GetWidth() * q.GetBoundingBox().GetHeight()):
        b = box(t)
        if b[0] > xb - gap / 2 and b[2] < xb + gap / 2:
            continue
        for (dx, dy) in offs:
            nb = (b[0] + dx, b[1] + dy, b[2] + dx, b[3] + dy)
            if clear(nb, placed):
                if dx or dy:
                    t.Move(pcbnew.VECTOR2I(mm(dx), mm(dy)))
                    log("  back text '%s' moved %+.2f, %+.2f mm to clear drilled holes" % (t.GetText(), dx, dy))
                placed.append(nb)
                break
        else:
            placed.append(b)
            log("  back text '%s': no hole-free spot within %.0f mm, left where it was" % (t.GetText(), reach))
