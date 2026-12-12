"""Build upsbridge.kicad_pcb (placement, outline, zones, keepout, silkscreen) from the
schematic netlist.  Routing is added afterwards by route.py.

Board coordinates below are in mm with (0,0) at the top-left board corner.
"""
import json
import os
import subprocess
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sexp import parse, find, first  # noqa: E402

PROJ = os.path.dirname(HERE)
NAME = 'upsbridge'
KICAD = r"C:\Program Files\KiCad\10.0"
CLI = os.path.join(KICAD, 'bin', 'kicad-cli.exe')
FPDIR = os.path.join(KICAD, 'share', 'kicad', 'footprints')

OX, OY = 100.0, 60.0          # board origin on the page
L, W = 61.5, 30.0             # board size
XB = 35.0                     # isolation barrier centre line (under the body of U2)
GAP = 6.2                     # keepout width (>= 4 mm required; U2 pad rows are 7.25 mm apart)
HOLE_KEEP = 0.4               # copper clearance around the M3 holes (owner request: pour up to the holes)
HOLE_RING_R = 2.4             # radius of the via ring around each mounting hole
HOLE_RING_N = 12

# ref: (x, y, rotation)
PLACE = {
    # Layout idea: the two connectors, U1 and U2 sit in one line along the middle of the board.
    # Everything else is in the two 6 mm strips above and below that line, next to the pin it serves.
    'J1': (15.0, 16.25, 180), 'J2': (L - 13.97, 19.445, 90),
    'H1': (3.2, 3.15, 0), 'H2': (3.2, W - 3.15, 0), 'H3': (L - 3.2, 3.15, 0), 'H4': (L - 3.2, W - 3.15, 0),
    'U1': (22.3, 17.0, 270),            # FT231X directly behind J1: USB pins 11/12 bottom left, RXD pin 4 on top
    'U2': (XB, 15.0, 0),                # pins 1-10 (logic side) on the left, 11-20 (RS-232 side) on the right
    # --- below J1 / U1: USB protection, VBUS filter, FT231X decoupling, TXD buffer
    # C19 sits right above D1 and reaches VBUS pin 5 through the gap under the diode body, on the top layer, no via.
    # C3 / C4 stand on end with their signal pad level with D1 pins 6 / 4, ground pads pointing outwards.
    'D1': (13.3, 26.65, 0), 'C19': (13.85, 24.1, 0), 'C3': (16.2, 24.925, 90), 'C4': (16.2, 28.0, 270),
    # VBUS filter in the top strip, in the order the current flows: C18 / FB1 -> 5V_F -> straight on to the switch
    # (Q1), and FB1 -> R14 -> +5V with C1, C2.  +5V then drops to U1 pin 15 on the bottom layer.
    'C18': (18.6, 2.3, 0), 'FB1': (18.6, 3.9, 0), 'R14': (18.6, 5.6, 180), 'C1': (15.6, 5.6, 180), 'C2': (15.6, 3.9, 180),
    # C6 hangs directly under pins 13/14 and C5 under ground pin 16, so each pin drops straight into its pad;
    # pin 15 (+5V) runs down the lane between the two capacitors
    'R1': (17.8, 22.0, 90), 'R2': (19.4, 22.0, 90), 'C6': (20.95, 21.975, 270), 'C5': (22.75, 21.975, 90),
    'R6': (25.2, 22.0, 90), 'C17': (25.95, 25.1, 270), 'U5': (28.6, 24.2, 90),
    # --- above U1: RXD divider, power LED, U2 supply (one row of capacitors on a common rail), supply switch
    'R11': (20.0, 12.0, 180), 'R12': (20.0, 10.4, 0), 'R5': (22.9, 9.6, 90), 'D4': (22.9, 6.2, 270),
    'C16': (24.7, 12.0, 270), 'C9': (26.3, 12.0, 270), 'C8': (28.2, 12.0, 270), 'C7': (28.2, 9.0, 90),
    'Q1': (25.5, 8.4, 270), 'R8': (25.5, 5.4, 0), 'C20': (25.5, 3.8, 0), 'R9': (28.6, 5.4, 0),
    'Q2': (29.4, 2.6, 270), 'JP1': (25.5, 1.7, 0), 'R10': (22.0, 2.4, 0),
    'R7': (28.2, 17.2, 270),            # at ROUT, pin 8
    # --- U2 RS-232 side: C11 = V+ to VISO and the VISO decoupling above the chip, C12 = C1 and C13 = C2 beside
    # their pins, C14 = V- below the chip
    'C11': (XB + 5.2, 7.5, 0), 'C10': (XB + 5.2, 5.9, 0), 'C15': (XB + 5.2, 4.3, 0),
    'C12': (XB + 6.8, 12.46, 270), 'C13': (XB + 6.8, 17.54, 270), 'C14': (XB + 5.2, 22.5, 180),
    'R3': (L - 17.4, 4.2, 90), 'D3': (L - 12.5, 4.6, 0), 'TP2': (L - 15.3, 1.45, 0),
    'R4': (L - 17.4, 25.9, 90), 'D2': (L - 12.5, 25.4, 0), 'TP1': (L - 15.3, 28.5, 0), 'TP3': (XB + 5.0, 26.0, 0),
}

USB_NETS = ['GND', '+5V', '+3V3', '/VBUS', '/USB_DP', '/USB_DM', '/UART_TXD', '/UART_RXD', '/5V_SW', '/SLEEP_N',
            '/5V_F', '/TXD_5V', '/RXD_5V', 'unconnected-(U2-NC-Pad1)']
USB_REFS = ('FB1', 'R14', 'J1', 'U1', 'D1', 'Q1', 'Q2', 'JP1', 'R8', 'R9', 'R10', 'R13', 'C20', 'C21',
            'D4', 'R5', 'R6', 'R7', 'R11', 'R12', 'U5')
CU = ('F_Cu', 'In1_Cu', 'In2_Cu', 'B_Cu')        # 4 layers: signals outside, In1 = ground, In2 = power + ground
# Power islands on In2 (the rest of In2 is ground).  The long supply runs go here instead of on the outer layers:
# VBUS from the socket pin up to the filter, +5V from the filter down to the FT231X, switched 5 V from the
# U2 supply capacitors down to the buffer U5.
PWR_ISLANDS = {
    '/VBUS': [(16.1, 0.6), (18.7, 0.6), (18.7, 1.9), (17.1, 1.9), (17.1, 18.0), (14.1, 18.0), (14.1, 15.35), (16.1, 15.35)],
    '+5V': [(17.5, 6.0), (19.3, 6.0), (19.3, 23.0), (23.7, 23.0), (23.7, 25.6), (17.5, 25.6)],
    '/5V_SW': [(25.0, 10.5), (29.3, 10.5), (29.3, 22.7), (25.0, 22.7)],
}


def mm(v):
    return pcbnew.FromMM(float(v))


def P(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


def export_netlist():
    os.makedirs(os.path.join(PROJ, 'out'), exist_ok=True)
    out = os.path.join(PROJ, 'out', NAME + '.net')
    subprocess.run([CLI, 'sch', 'export', 'netlist', '-o', out, os.path.join(PROJ, NAME + '.kicad_sch')],
                   check=True, capture_output=True)
    return parse(open(out, encoding='utf8').read())


def load_fp(fpid):
    lib, name = fpid.split(':')
    d = os.path.join(PROJ, 'lib', 'upsbridge.pretty') if lib == NAME else os.path.join(FPDIR, lib + '.pretty')
    fp = pcbnew.FootprintLoad(d, name)
    assert fp is not None, fpid
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def add_line(board, a, b, layer, width):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a))
    s.SetEnd(P(*b))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)
    return s


def add_arc(board, start, mid, end, layer, width):
    s = pcbnew.PCB_SHAPE(board)
    s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetArcGeometry(P(*start), P(*mid), P(*end))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    board.Add(s)


def add_text(board, txt, x, y, layer, size=1.0, thick=0.15, ang=0, mirror=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(txt)
    t.SetPosition(P(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(thick))
    t.SetTextAngleDegrees(ang)
    if mirror:
        t.SetMirrored(True)
    board.Add(t)
    return t


def add_zone(board, net, pts, layers, name, rule_area=False):
    z = pcbnew.ZONE(board)
    ls = pcbnew.LSET()
    for l in layers:
        ls.AddLayer(l)
    z.SetLayerSet(ls)
    z.SetZoneName(name)
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(mm(OX + x), mm(OY + y))
    if rule_area:
        z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowPads(False)        # no pad reaches the gap; a custom rule checks that
        z.SetDoNotAllowFootprints(False)
    else:
        z.SetNet(net)
        z.SetLocalClearance(mm(0.3))
        z.SetMinThickness(mm(0.6))            # no thin necks or ragged slivers between tracks
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(mm(0.3))
        z.SetThermalReliefSpokeWidth(mm(0.6))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z)
    return z


def place_refs(board):
    """Put each reference designator next to its part where there is room; otherwise keep it on F.Fab only."""
    def box(bb, grow=0.0):
        return (pcbnew.ToMM(bb.GetLeft()) - OX - grow, pcbnew.ToMM(bb.GetTop()) - OY - grow,
                pcbnew.ToMM(bb.GetRight()) - OX + grow, pcbnew.ToMM(bb.GetBottom()) - OY + grow)

    def hit(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
    obst = []
    cy = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        if ref.startswith('H'):
            x, y, _ = PLACE[ref]
            b = (x - 3.6, y - 3.6, x + 3.6, y + 3.6)
        else:
            fp.BuildCourtyardCaches()
            b = box(fp.GetCourtyard(pcbnew.F_CrtYd).BBox(), 0.5 if ref == 'PS1' else 0.15)
        cy[ref] = b
        obst.append(b)
    for t in board.GetDrawings():
        if isinstance(t, pcbnew.PCB_TEXT) and t.GetLayer() == pcbnew.F_SilkS:
            obst.append(box(t.GetBoundingBox(), 0.2))
    obst.append((XB - 0.4, 0, XB + 0.4, W))            # barrier line
    order = sorted(board.GetFootprints(), key=lambda f: -(cy[f.GetReference()][2] - cy[f.GetReference()][0]))
    for fp in order:
        ref = fp.GetReference()
        r = fp.Reference()
        r.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
        r.SetTextThickness(mm(0.15))
        if ref.startswith('H') or ref.startswith('TP'):
            r.SetLayer(pcbnew.F_Fab)
            continue
        l, t, rt, b = cy[ref]
        cx, cyy = (l + rt) / 2, (t + b) / 2
        w, h = 0.95 * len(ref) + 0.3, 1.3
        cands = [(cx, t - h / 2 - 0.1, 0), (cx, b + h / 2 + 0.1, 0), (l - w / 2 - 0.1, cyy, 0), (rt + w / 2 + 0.1, cyy, 0),
                 (l - h / 2 - 0.1, cyy, 90), (rt + h / 2 + 0.1, cyy, 90),
                 (l + w / 2, t - h / 2 - 0.1, 0), (rt - w / 2, t - h / 2 - 0.1, 0),
                 (l + w / 2, b + h / 2 + 0.1, 0), (rt - w / 2, b + h / 2 + 0.1, 0)]
        for (x, y, ang) in cands:
            ww, hh = (w, h) if ang == 0 else (h, w)
            bb = (x - ww / 2, y - hh / 2, x + ww / 2, y + hh / 2)
            if bb[0] < 0.5 or bb[1] < 0.5 or bb[2] > L - 0.5 or bb[3] > W - 0.5:
                continue
            if any(hit(bb, o) for o in obst):
                continue
            r.SetLayer(pcbnew.F_SilkS)
            r.SetPosition(P(x, y))
            r.SetTextAngleDegrees(ang)
            r.SetKeepUpright(True)
            obst.append(bb)
            break
        else:
            r.SetLayer(pcbnew.F_Fab)
            print('  ref', ref, 'kept on F.Fab only (no room on silkscreen)')


def build():
    nl = export_netlist()
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    bds = board.GetDesignSettings()
    bds.SetBoardThickness(mm(1.6))
    bds.SetAuxOrigin(P(0, W))
    bds.SetGridOrigin(P(0, W))
    bds.m_SolderMaskExpansion = 0
    bds.m_SolderMaskMinWidth = mm(0.1)

    # ---- nets
    nets = {}
    padnet = {}
    for n in find(first(nl, 'nets'), 'net'):
        name = first(n, 'name')[1]
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        nets[name] = ni
        for node in find(n, 'node'):
            padnet[(first(node, 'ref')[1], first(node, 'pin')[1])] = (
                ni, first(node, 'pinfunction')[1] if first(node, 'pinfunction') else '',
                first(node, 'pintype')[1] if first(node, 'pintype') else '')

    # ---- footprints
    sheet_uuid = None
    for c in find(first(nl, 'components'), 'comp'):
        ref = first(c, 'ref')[1]
        fpid = first(c, 'footprint')[1]
        fp = load_fp(fpid)
        fp.SetReference(ref)
        fp.SetValue(first(c, 'value')[1])
        ts = first(c, 'tstamps')[1]
        sp = first(c, 'sheetpath')
        fp.SetPath(pcbnew.KIID_PATH('/' + ts))
        fp.SetSheetname(first(sp, 'names')[1] if sp else '/')
        fp.SetSheetfile(NAME + '.kicad_sch')
        for f in find(first(c, 'fields') or ['fields'], 'field'):
            fname = first(f, 'name')[1]
            val = f[2] if len(f) > 2 and not isinstance(f[2], list) else ''
            if fname in ('Footprint', 'Reference', 'Value'):
                continue
            if fp.HasField(fname):
                fp.GetField(fname).SetText(val)
            else:
                fld = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, fname)
                fld.SetText(val)
                fld.SetVisible(False)
                fld.SetLayer(pcbnew.F_Fab)
                fp.Add(fld)
        ds = first(c, 'datasheet')
        if ds and fp.HasField('Datasheet'):
            fp.GetField('Datasheet').SetText(ds[1] if ds[1] != '~' else '')
        dsc = first(c, 'description')
        if dsc and fp.HasField('Description'):
            fp.GetField('Description').SetText(dsc[1])
        x, y, rot = PLACE[ref]
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        attr = fp.GetAttributes()
        if ref.startswith('H') or ref.startswith('TP') or ref.startswith('JP'):
            attr |= pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES
        fp.SetAttributes(attr)
        for pad in fp.Pads():
            key = (ref, pad.GetNumber())
            if key in padnet:
                ni, fn, pt = padnet[key]
                pad.SetNet(ni)
                pad.SetPinFunction(fn)
                pad.SetPinType(pt)
                if ref == 'U2' and fn in ('GND', 'GNDISO'):
                    # the chip sheds its heat (about 0.5 W) through the ground pins: solid joins to the pours
                    pad.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
        board.Add(fp)

    # ---- outline (rounded corners r = 1 mm)
    r = 1.0
    k = r * (1 - 0.70710678)
    E = pcbnew.Edge_Cuts
    add_line(board, (r, 0), (L - r, 0), E, 0.1)
    add_line(board, (L, r), (L, W - r), E, 0.1)
    add_line(board, (L - r, W), (r, W), E, 0.1)
    add_line(board, (0, W - r), (0, r), E, 0.1)
    add_arc(board, (0, r), (k, k), (r, 0), E, 0.1)
    add_arc(board, (L - r, 0), (L - k, k), (L, r), E, 0.1)
    add_arc(board, (L, W - r), (L - k, W - k), (L - r, W), E, 0.1)
    add_arc(board, (r, W), (k, W - k), (0, W - r), E, 0.1)

    # ---- zones and the isolation keepout
    g = GAP / 2
    cu = [getattr(pcbnew, n) for n in CU]
    add_zone(board, nets['GND'], [(-1, -1), (XB - g, -1), (XB - g, W + 1), (-1, W + 1)], cu, 'GND_POUR')
    add_zone(board, nets['ISO_GND'], [(XB + g, -1), (L + 1, -1), (L + 1, W + 1), (XB + g, W + 1)], cu, 'ISO_GND_POUR')
    add_zone(board, None, [(XB - g, -1), (XB + g, -1), (XB + g, W + 1), (XB - g, W + 1)], cu, 'ISO_GAP', rule_area=True)
    for net, pts in PWR_ISLANDS.items():
        z = add_zone(board, nets[net], pts, [pcbnew.In2_Cu], 'PWR_' + net.strip('/+'))
        z.SetAssignedPriority(2)                       # cuts its shape out of the ground pour on In2
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)

    # ---- silkscreen
    F, B = pcbnew.F_SilkS, pcbnew.B_SilkS
    for (y1, y2) in ((0.7, 8.0), (22.0, 26.6)):
        add_line(board, (XB, y1), (XB, y2), F, 0.3)
    add_line(board, (XB, 0.7), (XB, 29.3), B, 0.3)
    add_text(board, 'ISOLATION', XB - 0.7, 28.0, F, 1.0, 0.15)
    add_text(board, 'UPSBridge', 11.4, 2.3, F, 1.0, 0.15)
    add_text(board, 'rev ' + REV, 12.0, 4.0, F, 1.0, 0.15)
    add_text(board, 'UPS_RX', L - 10.9, 1.45, F, 1.0, 0.15)
    add_text(board, 'UPS_TX', L - 10.9, 28.5, F, 1.0, 0.15)
    add_text(board, 'ISO_GND', XB + 7.0, 28.6, F, 1.0, 0.15)
    place_refs(board)
    # bottom side copies
    # board name along the edge under the USB socket
    add_text(board, 'UPSBridge rev ' + REV, 4.6, 15.0, B, 1.2, 0.2, ang=90, mirror=True)
    add_text(board, 'NOT ETHERNET', L - 14.5, 23.6, B, 1.0, 0.15, mirror=True)
    add_text(board, '1=TX 6=GND 7=RX', L - 14.5, 27.4, B, 1.0, 0.15, mirror=True)
    # ---- owner-requested bottom artwork (deliberately terrible), as large as each side allows
    for txt, y, ang in (('sLoPpEd', 3.2, 3), ('bY cLaUdE', 7.4, -2), ('hope my', 11.6, 3), ('ups', 15.8, -4),
                        ('doesnt', 20.0, 2), ('explode', 24.4, -3)):
        add_text(board, txt, 23.4 if txt == 'hope my' else 21.8, y, B, 2.4, 0.36, ang=ang, mirror=True)
    import math
    cx, cy, k = XB + 7.7, 4.9, 0.72              # crooked UPS in the strip above the jack pins, bOoM? beside it
    box = [(-2.9, -2.7), (3.2, -3.1), (2.8, 3.2), (-3.2, 2.8), (-2.9, -2.7)]
    for p0, p1 in zip(box, box[1:]):
        add_line(board, (cx + k * p0[0], cy + k * p0[1]), (cx + k * p1[0], cy + k * p1[1]), B, 0.25)
    add_text(board, 'UPS', cx, cy - 1.15 * k, B, 1.0, 0.15, ang=-7, mirror=True)
    for ex in (-1.2, 1.3):                        # dead eyes (below the label)
        for (x0, y0, x1, y1) in ((ex - 0.35, 0.5, ex + 0.35, 1.2), (ex - 0.35, 1.2, ex + 0.35, 0.5)):
            add_line(board, (cx + k * x0, cy + k * y0), (cx + k * x1, cy + k * y1), B, 0.2)
    mouth = [(-1.4, 2.3), (-0.6, 1.7), (0.6, 1.8), (1.4, 2.4)]
    for p0, p1 in zip(mouth, mouth[1:]):
        add_line(board, (cx + k * p0[0], cy + k * p0[1]), (cx + k * p1[0], cy + k * p1[1]), B, 0.2)
    for n, (r0, r1) in enumerate([(4.4, 5.3), (4.6, 5.0), (4.3, 5.4), (4.7, 5.2), (4.4, 5.4), (4.5, 4.9),
                                  (4.3, 5.3), (4.6, 5.4), (4.4, 5.0), (4.5, 5.4), (4.3, 5.1), (4.6, 5.3)]):
        a = math.radians(n * 30 + (7 if n % 2 else -9))
        add_line(board, (cx + k * r0 * math.cos(a), cy + k * r0 * math.sin(a)),
                 (cx + k * r1 * math.cos(a), cy + k * r1 * math.sin(a)), B, 0.2)
    add_text(board, 'bOoM?', cx + 8.1, cy + 0.3, B, 1.8, 0.27, ang=7, mirror=True)
    add_text(board, 'ISOLATION - NO COPPER', XB - 1.6, 15.0, B, 1.0, 0.15, ang=90, mirror=True)
    return board


def write_project():
    """Project file with JLCPCB-derived constraints, net classes and library tables."""
    pro = {
        "meta": {"filename": NAME + ".kicad_pro", "version": 3},
        "board": {
            "design_settings": {
                "rules": {
                    "min_clearance": 0.127,
                    "min_track_width": 0.127,
                    "min_connection": 0.127,
                    "min_via_diameter": 0.6,
                    "min_via_annular_width": 0.15,
                    "min_through_hole_diameter": 0.3,
                    "min_hole_to_hole": 0.45,
                    "min_hole_clearance": 0.3,
                    "min_copper_edge_clearance": 0.3,
                    "min_silk_clearance": 0.15,
                    "min_text_height": 1.0,
                    "min_text_thickness": 0.15,
                    "min_resolved_spokes": 1,
                    "solder_mask_to_copper_clearance": 0.0,
                    "use_height_for_length_calcs": True
                },
                "track_widths": [0.0, 0.25, 0.4],
                "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.6, "drill": 0.3}],
            }
        },
        "net_settings": {
            "classes": [
                {"name": "Default", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
                 "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0,
                 "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647},
                {"name": "USB_SIDE", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3,
                 "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 0},
                {"name": "ISO_SIDE", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.6, "via_drill": 0.3,
                 "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 1},
            ],
            "meta": {"version": 4},
            "netclass_patterns": [],
        },
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "sheets": [],
        "text_variables": {},
    }
    return pro


REV = 'A'

if __name__ == '__main__':
    import parts
    REV = parts.REV
    b = build()
    names = sorted(str(n) for n in b.GetNetsByName().keys() if str(n))
    pro = write_project()
    pats = []
    for n in names:
        usb = n in USB_NETS or any('(%s-' % r in n for r in USB_REFS)
        pats.append({"netclass": "USB_SIDE" if usb else "ISO_SIDE", "pattern": n})
    pro['net_settings']['netclass_patterns'] = pats
    out = os.path.join(PROJ, NAME + '.kicad_pcb')
    pcbnew.SaveBoard(out, b)
    json.dump(pro, open(os.path.join(PROJ, NAME + '.kicad_pro'), 'w'), indent=2)
    print('saved', out, 'footprints', len(b.GetFootprints()), 'nets', len(names))
    for n in names:
        print('  ', n)
