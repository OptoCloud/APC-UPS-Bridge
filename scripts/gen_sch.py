"""Generate upsbridge.kicad_sch and lib/upsbridge.kicad_sym.

Coordinates in this file are in units of 2.54 mm ("u") on an A4 sheet.
Run with KiCad's bundled python:  python gen_sch.py
"""
import copy
import os
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sexp import Sym, parse, dump, find, first  # noqa: E402
import parts  # noqa: E402

PROJ = os.path.dirname(HERE)
NAME = 'upsbridge'
SYMDIR = r"C:\Program Files\KiCad\10.0\share\kicad\symbols"
U = 2.54
NS = uuid.UUID('6f0f4c5e-3b0a-4e0e-9d55-75707362726a')


def uid(key):
    return str(uuid.uuid5(NS, key))


ROOT_UUID = uid('root-sheet')
S = Sym

# ----------------------------------------------------------------- libraries
_libs = {}


def lib(name):
    if name not in _libs:
        _libs[name] = parse(open(os.path.join(SYMDIR, name + '.kicad_sym'), encoding='utf8').read())
    return _libs[name]


def font(size=1.27, hide=False, justify=None):
    e = [S('effects'), [S('font'), [S('size'), size, size]]]
    if justify:
        e.append([S('justify')] + [S(j) for j in justify.split()])
    return e


def prop(name, value, x=0, y=0, ang=0, hide=False, justify=None):
    p = [S('property'), name, value, [S('at'), x, y, ang]]
    if hide:
        p.append([S('hide'), S('yes')])
    p.append(font(justify=justify))
    return p


def pin(etype, x, y, ang, length, name, number):
    return [S('pin'), S(etype), S('line'), [S('at'), x, y, ang], [S('length'), length],
            [S('name'), name, font()], [S('number'), number, font()]]


def rect(x1, y1, x2, y2, fill='background', width=0.254):
    return [S('rectangle'), [S('start'), x1, y1], [S('end'), x2, y2],
            [S('stroke'), [S('width'), width], [S('type'), S('default')]], [S('fill'), [S('type'), S(fill)]]]


def pline(pts, width=0, typ='default'):
    return [S('polyline'), [S('pts')] + [[S('xy'), x, y] for x, y in pts],
            [S('stroke'), [S('width'), width], [S('type'), S(typ)]], [S('fill'), [S('type'), S('none')]]]


def base_symbol(name, ref, footprint, datasheet, desc, extra=()):
    return [S('symbol'), name, *extra,
            [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes')], [S('on_board'), S('yes')]]


def make_custom_lib():
    """Project symbol library: isolated transceiver and the isolated-side ground symbol."""
    syms = []
    # --- ADM3251E isolated RS-232 transceiver with integrated isolated supply (pins from data sheet rev G, table 8)
    s = base_symbol('ADM3251E', 'U', '', '', '')
    s += [prop('Reference', 'U', -15.24, 21.59, justify='left'),
          prop('Value', 'ADM3251E', 15.24, 21.59, justify='right'),
          prop('Footprint', 'Package_SO:SOIC-20W_7.5x12.8mm_P1.27mm', 0, -38.1, hide=True),
          prop('Datasheet', parts.DS['ADM3251E'], 0, -40.64, hide=True),
          prop('Description', 'Isolated single-channel RS-232 line driver/receiver with isoPower, 2.5 kV rms, SOIC-20W', 0, 0, hide=True),
          prop('ki_keywords', 'isolated RS-232 isoPower', 0, 0, hide=True),
          prop('ki_fp_filters', 'SOIC*7.5x12.8mm*P1.27mm*', 0, 0, hide=True)]
    s.append([S('symbol'), 'ADM3251E_0_1', rect(-15.24, 20.32, 15.24, -30.48),
              pline([(0, 20.32), (0, -30.48)], 0.15, 'dash')])
    s.append([S('symbol'), 'ADM3251E_1_1',
              pin('passive', -17.78, 7.62, 0, 2.54, 'NC', '1'),
              pin('power_in', -17.78, 17.78, 0, 2.54, 'VCC', '2'),
              pin('power_in', -17.78, 15.24, 0, 2.54, 'VCC', '3'),
              pin('power_in', -12.7, -33.02, 90, 2.54, 'GND', '4'),
              pin('power_in', -10.16, -33.02, 90, 2.54, 'GND', '5'),
              pin('power_in', -7.62, -33.02, 90, 2.54, 'GND', '6'),
              pin('power_in', -5.08, -33.02, 90, 2.54, 'GND', '7'),
              pin('output', -17.78, -12.7, 0, 2.54, 'ROUT', '8'),
              pin('input', -17.78, 0, 0, 2.54, 'TIN', '9'),
              pin('power_in', -2.54, -33.02, 90, 2.54, 'GND', '10'),
              pin('power_in', 7.62, -33.02, 90, 2.54, 'GNDISO', '11'),
              pin('passive', 17.78, -27.94, 180, 2.54, 'V-', '12'),
              pin('passive', 17.78, -22.86, 180, 2.54, 'C2-', '13'),
              pin('passive', 17.78, -15.24, 180, 2.54, 'C2+', '14'),
              pin('input', 17.78, -10.16, 180, 2.54, 'RIN', '15'),
              pin('output', 17.78, -7.62, 180, 2.54, 'TOUT', '16'),
              pin('passive', 17.78, -2.54, 180, 2.54, 'C1-', '17'),
              pin('passive', 17.78, 5.08, 180, 2.54, 'C1+', '18'),
              pin('passive', 17.78, 10.16, 180, 2.54, 'V+', '19'),
              pin('power_out', 17.78, 15.24, 180, 2.54, 'VISO', '20')])
    syms.append(s)
    # --- ground symbol for the isolated domain
    syms.append(clone_power('GND', 'ISO_GND'))
    return syms


def get_lib_symbol(libname, sname):
    for s in find(lib(libname), 'symbol'):
        if s[1] == sname:
            return s
    raise KeyError(libname + ':' + sname)


def flatten(libname, sname):
    """Return a self-contained copy of a library symbol (resolving 'extends')."""
    s = copy.deepcopy(get_lib_symbol(libname, sname))
    ext = first(s, 'extends')
    if ext:
        base = flatten(libname, ext[1])
        props = {p[1]: p for p in find(s, 'property')}
        out = []
        for item in base:
            if isinstance(item, list) and item[0] == 'property':
                if item[1] in props:
                    out.append(props.pop(item[1]))
                else:
                    out.append(item)
            elif isinstance(item, list) and item[0] == 'symbol':
                item[1] = sname + item[1][len(base[1]):]
                out.append(item)
            else:
                out.append(item)
        # derived-only properties go before the first unit
        idx = next(i for i, it in enumerate(out) if isinstance(it, list) and it[0] == 'symbol')
        out[idx:idx] = list(props.values())
        out[1] = sname
        s = out
    return s


def clone_power(src, new):
    s = flatten('power', src)
    s[1] = new
    for item in s:
        if isinstance(item, list) and item[0] == 'property':
            if item[1] == 'Value':
                item[2] = new
            if item[1] == 'Description':
                item[2] = 'Power symbol creates a global label with name "%s" (isolated UPS-side domain)' % new
        if isinstance(item, list) and item[0] == 'symbol':
            item[1] = new + item[1][len(src):]
    if new == 'ISO_GND':
        # distinct graphic: bar ground instead of the triangle
        for item in s:
            if isinstance(item, list) and item[0] == 'symbol' and item[1].endswith('_0_1'):
                item[2:] = [pline([(0, 0), (0, -1.27)]), pline([(-1.27, -1.27), (1.27, -1.27)], 0.254),
                            pline([(-0.762, -1.905), (0.762, -1.905)], 0.254),
                            pline([(-0.254, -2.54), (0.254, -2.54)], 0.254)]
    return s


CUSTOM = {s[1]: s for s in make_custom_lib()}


def libsym(lib_id):
    l, n = lib_id.split(':')
    if l == NAME:
        return copy.deepcopy(CUSTOM[n])
    return flatten(l, n)


# ----------------------------------------------------------------- schematic model
items = []          # raw s-expr items
used = {}           # lib_id -> flattened symbol
comps = {}          # ref -> dict
wire_ends = set()
pwr_n = [0]


def mm(v):
    return round(v * U, 4)


def sym_pins(lib_id):
    s = used.setdefault(lib_id, libsym(lib_id))
    out = {}
    for u in find(s, 'symbol'):
        for p in find(u, 'pin'):
            at = first(p, 'at')
            out[first(p, 'number')[1]] = (float(at[1]), float(at[2]))
    return s, out


def xf(px, py, rot, mirror):
    """Library (y-up) offset -> sheet (y-down) offset."""
    # KiCad rotates first, then mirrors in sheet coordinates ('x' flips y, 'y' flips x)
    if rot == 0:
        x, y = px, -py
    elif rot == 90:
        x, y = -py, -px
    elif rot == 180:
        x, y = -px, py
    elif rot == 270:
        x, y = py, px
    else:
        raise ValueError(rot)
    if mirror == 'y':
        x = -x
    if mirror == 'x':
        y = -y
    return x, y


def place(ref, lib_id, value, x, y, rot=0, mirror=None, footprint='', fields=None,
          ref_at=None, val_at=None, bom=True, hide_value=False, hide_ref=False, tjust=None):
    s, pins = sym_pins(lib_id)
    lp = {p[1]: p for p in find(s, 'property')}
    fields = dict(fields or {})

    def pat(name, override, dflt_hide=False):
        if override is not None:
            return mm(x + override[0]), mm(y + override[1])
        a = first(lp[name], 'at')
        dx, dy = xf(float(a[1]), float(a[2]), rot, mirror)
        return round(mm(x) + dx, 4), round(mm(y) + dy, 4)

    tang = 90 if rot in (90, 270) else 0   # field angle is relative to the symbol
    c = [S('symbol'), [S('lib_id'), lib_id], [S('at'), mm(x), mm(y), rot]]
    if mirror:
        c.append([S('mirror'), S(mirror)])
    c += [[S('unit'), 1], [S('exclude_from_sim'), S('no')], [S('in_bom'), S('yes' if bom else 'no')],
          [S('on_board'), S('yes')], [S('dnp'), S('no')], [S('uuid'), uid('sym-' + ref)]]
    rx, ry = pat('Reference', ref_at)
    vx, vy = pat('Value', val_at)
    is_pwr = ref.startswith('#')
    c.append(prop('Reference', ref, rx, ry, tang, hide=is_pwr or hide_ref, justify=tjust))
    c.append(prop('Value', value, vx, vy, tang, hide=hide_value, justify=tjust))
    fp = footprint or (lp['Footprint'][2] if 'Footprint' in lp else '')
    c.append(prop('Footprint', fp, mm(x), mm(y), 0, hide=True))
    c.append(prop('Datasheet', fields.pop('Datasheet', lp['Datasheet'][2] if 'Datasheet' in lp else ''), mm(x), mm(y), 0, hide=True))
    c.append(prop('Description', lp['Description'][2] if 'Description' in lp else '', mm(x), mm(y), 0, hide=True))
    for k, v in fields.items():
        c.append(prop(k, v, mm(x), mm(y), 0, hide=True))
    for num in pins:
        c.append([S('pin'), num, [S('uuid'), uid('pin-%s-%s' % (ref, num))]])
    c.append([S('instances'), [S('project'), NAME, [S('path'), '/' + ROOT_UUID, [S('reference'), ref], [S('unit'), 1]]]])
    items.append(c)
    absp = {}
    for num, (px, py) in pins.items():
        dx, dy = xf(px, py, rot, mirror)
        absp[num] = (round((mm(x) + dx) / U, 3), round((mm(y) + dy) / U, 3))
    comps[ref] = dict(pins=absp, lib_id=lib_id)
    return absp


def P(ref, num):
    return comps[ref]['pins'][str(num)]


def W(*pts):
    for a, b in zip(pts, pts[1:]):
        assert a[0] == b[0] or a[1] == b[1], ('diagonal wire', a, b)
        items.append([S('wire'), [S('pts'), [S('xy'), mm(a[0]), mm(a[1])], [S('xy'), mm(b[0]), mm(b[1])]],
                      [S('stroke'), [S('width'), 0], [S('type'), S('default')]],
                      [S('uuid'), uid('w-%s-%s' % (a, b))]])
        wire_ends.add(tuple(a))
        wire_ends.add(tuple(b))


def J(x, y):
    items.append([S('junction'), [S('at'), mm(x), mm(y)], [S('diameter'), 0], [S('color'), 0, 0, 0, 0],
                  [S('uuid'), uid('j-%s-%s' % (x, y))]])


def NC(pt):
    items.append([S('no_connect'), [S('at'), mm(pt[0]), mm(pt[1])], [S('uuid'), uid('nc-%s-%s' % pt)]])
    wire_ends.add(tuple(pt))


def PWR(name, x, y, rot=0):
    pwr_n[0] += 1
    lib_id = ('upsbridge:' if name.startswith('ISO_') else 'power:') + name
    ref = ('#FLG%02d' if name == 'PWR_FLAG' else '#PWR%02d') % pwr_n[0]
    place(ref, lib_id, name, x, y, rot)


def LABEL(name, x, y, ang=0, justify='left bottom'):
    items.append([S('label'), name, [S('at'), mm(x), mm(y), ang], font(justify=justify),
                  [S('uuid'), uid('l-%s-%s-%s' % (name, x, y))]])


def TEXT(t, x, y, size=1.27, justify='left bottom', ang=0):
    items.append([S('text'), t, [S('exclude_from_sim'), S('no')], [S('at'), mm(x), mm(y), ang],
                  [S('effects'), [S('font'), [S('size'), size, size]], [S('justify')] + [S(j) for j in justify.split() if j != 'center']],
                  [S('uuid'), uid('t-%s-%s-%s' % (t[:20], x, y))]])


def LINE(pts, width=0.3, typ='dash'):
    items.append([S('polyline'), [S('pts')] + [[S('xy'), mm(a), mm(b)] for a, b in pts],
                  [S('stroke'), [S('width'), width], [S('type'), S(typ)]], [S('uuid'), uid('pl-%s' % (pts,))]])


def part(key):
    """(value, footprint, fields) from the parts table."""
    p = parts.PARTS[key]
    f = {'LCSC': p.get('lcsc', ''), 'MPN': p.get('mpn', ''), 'Manufacturer': p.get('mfr', '')}
    if p.get('ds'):
        f['Datasheet'] = p['ds']
    return p['value'], p['fp'], f


def cap(ref, key, x, ytop, side='r'):
    """Vertical capacitor with its top pin at (x, ytop)."""
    v, fp, f = part(key)
    dx = 0.8 if side == 'r' else -0.8
    j = 'left' if side == 'r' else 'right'
    place(ref, 'Device:C', v, x, ytop + 1.5, footprint=fp, fields=f,
          ref_at=(dx, -0.45), val_at=(dx, 0.45), tjust=j)


def res_h(ref, key, xleft, y, above=True):
    """Horizontal resistor, left pin at (xleft, y)."""
    v, fp, f = part(key)
    o = -1 if above else 1
    place(ref, 'Device:R', v, xleft + 1.5, y, rot=90, footprint=fp, fields=f,
          ref_at=(-0.9, 0.75 * o), val_at=(1.0, 0.75 * o))


# ================================================================= the design
def build():
    # ---------------- J1 USB-B
    v, fp, f = part('J1')
    place('J1', 'Connector:USB_B', v, 8, 28, footprint=fp, fields=f, ref_at=(-1.5, -4.5), val_at=(-1.5, -3.7), tjust='left')
    W(P('J1', 4), (8, 33))
    W(P('J1', 'SH'), (7, 36))
    W((7, 36), (10, 36))                 # shield tied straight to GND (owner's decision, R13 link removed)
    W((10, 36), (10, 33), (8, 33))
    J(8, 33)
    W((8, 33), (8, 33.5))
    PWR('GND', 8, 33.5)
    # VBUS -> ferrite -> +5V rail
    W(P('J1', 1), (12, 26), (12, 18), (14, 18), (16, 18), (18, 18), (20, 18))
    J(14, 18)
    J(18, 18)
    cap('C18', 'C_10n', 14, 18, side='l')
    PWR('GND', 14, 21)
    cap('C19', 'C_100n', 18, 18)
    PWR('GND', 18, 21)
    LABEL('VBUS', 12.3, 18)
    v, fp, f = part('FB1')
    place('FB1', 'Device:FerriteBead_Small', v, 21, 18, rot=90, footprint=fp, fields=f, ref_at=(-1.5, -2.6), val_at=(-1.5, -1.8))
    # R14 damps the ferrite + C1 resonance at plug-in (simulated: 7.2 V peak without it)
    res_h('R14', 'R_2R2', 22, 18, above=True)
    # 5V_F: after the ferrite, before R14.  U2 is fed from here so its supply current (up to 145 mA)
    # does not flow through the 2.2 ohm damping resistor.  +5V (behind R14) feeds only U1.
    W((22, 18), (22, 15))
    J(22, 18)
    LABEL('5V_F', 22, 15, ang=90)
    W((25, 18), (26, 18), (28, 18), (30, 18), (33, 18), (35, 18), (37, 18), (37, 24))
    for x in (26, 28, 30, 33, 35):
        J(x, 18)
    cap('C1', 'C_4u7', 26, 18, side='l')
    PWR('GND', 26, 21)
    cap('C2', 'C_100n', 28, 18)
    PWR('GND', 28, 21)
    PWR('PWR_FLAG', 30, 18)
    PWR('+5V', 33, 18)
    cap('C5', 'C_100n', 35, 18, side='l')
    PWR('GND', 35, 21)

    # ---------------- D1 USBLC6
    v, fp, f = part('D1')
    place('D1', 'Power_Protection:USBLC6-2SC6', v, 16, 28, footprint=fp, fields=f, ref_at=(-1.0, -1.7), val_at=(-0.5, 3.4), tjust='right')
    W(P('D1', 5), (16, 18))
    J(16, 18)
    PWR('GND', 16, 31)
    W(P('J1', 3), P('D1', 1))          # D+ in
    W(P('J1', 2), P('D1', 3))          # D- in
    # D+ : D1.6 -> U1.5, D- : D1.4 -> U1.6.  CH340 data sheet V3D: "Connect directly to the D+/D- data
    # line of the USB bus without a series resistor"; the USB pull-up is built in.
    W(P('D1', 6), (30, 28), (30, 29), (34, 29))
    LABEL('USB_DP', 18.3, 28)
    W(P('D1', 4), (28, 29), (28, 30), (34, 30))
    LABEL('USB_DM', 18.3, 29)

    # ---------------- U1 CH340C (5 V supply, built-in clock; pins from WCH data sheet V3D, SOP-16 column)
    v, fp, f = part('U1')
    place('U1', 'Interface_USB:CH340C', v, 38, 30, footprint=fp, fields=f, ref_at=(-3, -6.6), val_at=(1, 6.6), tjust='left')
    assert P('U1', 5) == (34, 29) and P('U1', 6) == (34, 30) and P('U1', 16) == (37, 24) and P('U1', 4) == (38, 24), comps['U1']['pins']
    assert P('U1', 2) == (42, 26) and P('U1', 3) == (42, 27) and P('U1', 13) == (42, 33) and P('U1', 15) == (34, 27), comps['U1']['pins']
    assert P('U1', 1) == (38, 36), comps['U1']['pins']
    # V3: internal 3.3 V node, 100 nF to ground when VCC = 5 V
    W(P('U1', 4), (38, 20), (40, 20))
    LABEL('V3', 38, 22, ang=90)
    cap('C6', 'C_100n', 40, 20)
    PWR('GND', 40, 23)
    W(P('U1', 1), (38, 37))
    PWR('GND', 38, 37)
    # R232 = 0: no inversion of RXD (the pin is read once after power-on and has only a weak pull-down)
    W(P('U1', 15), (33, 27))
    PWR('GND', 33, 27)
    # DTR# is read as a configuration input during enumeration: a 4.7k pull-down makes the chip ask the
    # host for a larger supply current in its configuration descriptor (the board draws 120 to 160 mA)
    W(P('U1', 13), (48, 33))
    LABEL('DTR_CFG', 43.3, 33)
    res_h('R1', 'R_4k7', 48, 33, above=True)
    W((51, 33), (52, 33))
    PWR('GND', 52, 33)
    for n in (7, 8, 9, 10, 11, 12, 14):
        NC(P('U1', n))
    # TXD and RXD are 5 V CMOS levels, the same as U2 (TIN high threshold 0.7 x VCC): no level shifting
    W(P('U1', 2), (46, 26), (46, 24), (48, 24), (59, 24))
    J(48, 24)
    LABEL('UART_TXD', 49.3, 24)
    v, fp, f = part('R_10k')
    place('R6', 'Device:R', v, 48, 22.5, footprint=fp, fields=f, ref_at=(0.7, -0.4), val_at=(0.7, 0.4), tjust='left')
    PWR('+5V', 48, 21)
    W(P('U1', 3), (47, 27), (47, 29), (59, 29))
    LABEL('UART_RXD', 49.3, 29)

    # ---------------- U2 ADM3251E
    v, fp, f = part('U2')
    place('U2', 'upsbridge:ADM3251E', v, 66, 24, footprint=fp, fields=f, ref_at=(-5.5, -8.6), val_at=(4.5, -8.6))
    assert P('U2', 2) == (59, 17) and P('U2', 3) == (59, 18) and P('U2', 9) == (59, 24) and P('U2', 8) == (59, 29), comps['U2']['pins']
    assert P('U2', 20) == (73, 18) and P('U2', 16) == (73, 27) and P('U2', 15) == (73, 28) and P('U2', 11) == (69, 37), comps['U2']['pins']
    W(P('U2', 3), (58, 18), (58, 17))
    W((55, 17), (58, 17), (59, 17))
    J(58, 17)
    LABEL('5V_F', 55, 17)
    NC(P('U2', 1))
    # logic-side grounds
    for n, x in ((4, 61), (5, 62), (6, 63), (7, 64), (10, 65)):
        assert P('U2', n) == (x, 37), (n, P('U2', n))
        W(P('U2', n), (x, 38))
    W((61, 38), (62, 38), (63, 38), (64, 38), (65, 38))
    for x in (62, 63, 64):
        J(x, 38)
    PWR('GND', 63, 38)
    # isolated side: VISO decoupling and the four charge pump capacitors (data sheet figure 14)
    W(P('U2', 11), (69, 38))
    PWR('ISO_GND', 69, 38)
    W(P('U2', 20), (77, 18), (81, 18), (85, 18))
    J(77, 18)
    J(81, 18)
    LABEL('VISO', 73.3, 18)
    cap('C11', 'C_100n', 77, 18)                            # C3 in the data sheet: V+ to VISO
    W(P('U2', 19), (75, 20), (75, 21), (77, 21))
    cap('C10', 'C_100n', 81, 18)
    PWR('ISO_GND', 81, 21)
    cap('C15', 'C_10n', 85, 18)
    PWR('ISO_GND', 85, 21)
    W(P('U2', 18), (75, 22))                                # C1
    W(P('U2', 17), (75, 25))
    cap('C12', 'C_100n', 75, 22)
    W(P('U2', 14), (75, 30))                                # C2
    W(P('U2', 13), (75, 33))
    cap('C13', 'C_100n', 75, 30)
    W(P('U2', 12), (75, 35))                                # C4: V- to ISO_GND
    cap('C14', 'C_100n', 75, 35)
    PWR('ISO_GND', 75, 38)

    # ---------------- RS-232 side: series R, TVS, jack
    v, fp, f = part('J2')
    place('J2', 'Connector:8P8C', v, 110, 34, mirror='y', footprint=fp, fields=f, ref_at=(0, -7.3), val_at=(0, -6.5))
    assert P('J2', 7) == (106, 31) and P('J2', 1) == (106, 37), (P('J2', 7), P('J2', 1))
    W(P('U2', 16), (92, 27), (92, 31), (95, 31))
    LABEL('RS232_TX', 79, 27)
    res_h('R3', 'R_100', 95, 31, above=True)
    W((98, 31), (99, 31), (101, 31), P('J2', 7))
    J(99, 31)
    J(101, 31)
    LABEL('UPS_RX', 101.4, 31)
    W(P('U2', 15), (90, 28), (90, 37), (95, 37))
    LABEL('RS232_RX', 79, 28)
    res_h('R4', 'R_100', 95, 37, above=True)
    W((98, 37), (99, 37), (101, 37), P('J2', 1))
    J(99, 37)
    J(101, 37)
    LABEL('UPS_TX', 101.4, 37)
    v, fp, f = part('D3')
    place('D3', 'Diode:SMAJ15CA', v, 101, 32.5, rot=270, footprint=fp, fields=f, ref_at=(-0.7, -0.4), val_at=(-0.7, 0.4), tjust='right')
    v, fp, f = part('D2')
    place('D2', 'Diode:SMAJ15CA', v, 101, 38.5, rot=270, footprint=fp, fields=f, ref_at=(-0.7, -0.2), val_at=(-0.7, 0.6), tjust='right')
    PWR('ISO_GND', 101, 40)
    W(P('J2', 6), (105, 32), (105, 34), (105, 40), (101, 40))
    W((101, 34), (105, 34))
    J(105, 34)
    for n in (2, 3, 4, 5, 8):
        NC(P('J2', n))
    tp = parts.PARTS['TP']
    place('TP2', 'Connector:TestPoint', 'UPS_RX', 99, 31, footprint=tp['fp'], bom=False, ref_at=(0, -2.9), val_at=(0, -2.2))
    place('TP1', 'Connector:TestPoint', 'UPS_TX', 99, 37, footprint=tp['fp'], bom=False, ref_at=(0, -2.9), val_at=(0, -2.2))

    # ---------------- U2 supply decoupling, LED (rev E: no supply switch, U2 is powered whenever VBUS is)
    # C7, C8 stay directly on 5V_F at the U2 pins.  The two bulk capacitors hang behind R15: with no
    # soft-start switch they are hot-plugged with the cable, and without R15 the ferrite + cable inductance
    # rings 5V_F to 6.2 V on a 5.25 V port (simulated; U2 absolute maximum 6 V).  With 1 ohm: 5.3 V.
    W((41, 48), (42, 48), (44, 48), (47, 48), (49, 48))
    for x in (42, 44, 47):
        J(x, 48)
    LABEL('5V_F', 41, 48, ang=180, justify='right bottom')
    PWR('PWR_FLAG', 42, 48)
    cap('C7', 'C_100n', 44, 48)
    PWR('GND', 44, 51)
    cap('C8', 'C_10n', 47, 48)
    PWR('GND', 47, 51)
    res_h('R15', 'R_1R0', 49, 48, above=True)
    W((52, 48), (54, 48), (57, 48), (60, 48))
    for x in (54, 57):
        J(x, 48)
    LABEL('5V_B', 52.2, 48)
    cap('C9', 'C_4u7', 54, 48)
    PWR('GND', 54, 51)
    cap('C16', 'C_4u7', 57, 48)
    PWR('GND', 57, 51)
    TEXT('C7, C8 sit at U2 pins 3/4. C9, C16 (bulk) behind R15,\nwhich damps the plug-in ring. No supply switch: U2 runs\n'
         'whenever the cable is in, also in USB suspend (about 113 mA).', 41, 57.5, 1.27, 'left top')
    # power indicator (USB side: VISO must not power external parts)
    v, fp, f = part('R_1k')
    place('R5', 'Device:R', v, 60, 49.5, footprint=fp, fields=f, ref_at=(0.7, -0.4), val_at=(0.7, 0.4), tjust='left')
    v, fp, f = part('LED')
    place('D4', 'Device:LED', v, 60, 53.5, rot=90, footprint=fp, fields=f, ref_at=(-1.7, -0.4), val_at=(-1.7, 0.4))
    W((60, 51), (60, 52))
    W((60, 55), (60, 56))
    PWR('GND', 60, 56)

    # ---------------- test point + mounting holes
    place('TP3', 'Connector:TestPoint', 'ISO_GND', 96, 52, footprint=tp['fp'], bom=False, ref_at=(0, -2.9), val_at=(0, -2.2))
    W((96, 52), (96, 53))
    PWR('ISO_GND', 96, 53)
    W((96, 52), (98, 52))
    J(96, 52)
    PWR('PWR_FLAG', 98, 52)
    mh = parts.PARTS['MH']
    for i, x in enumerate((101, 104, 107, 110)):
        place('H%d' % (i + 1), 'Mechanical:MountingHole', 'M3', x, 52, footprint=mh['fp'], bom=False,
              ref_at=(0, -1.6), val_at=(0, 1.6))

    # ---------------- annotation
    LINE([(66, 10), (66, 15.5)])
    LINE([(66, 39.5), (66, 62)])
    TEXT('ISOLATION BARRIER', 66, 9.6, 1.8, 'center bottom')
    TEXT('USB side: +5V / GND', 34, 9.6, 2.2, 'center bottom')
    TEXT('UPS side: VISO / ISO_GND', 88, 9.6, 2.2, 'center bottom')
    TEXT('GND and ISO_GND are separate domains and must never be connected.\n'
         'Only U2 (ADM3251E) bridges the barrier: data and power, 2.5 kV rms.', 66, 63.5, 1.5, 'center top')
    TEXT('J2 pin 1 = UPS TX (RS-232 out of UPS)\nJ2 pin 6 = ISO_GND\nJ2 pin 7 = UPS RX (RS-232 into UPS)\n'
         'Straight-through patch cable to the\nAPC Smart-UPS RJ45 serial port\n(replaces cable 940-0625A).', 97, 43, 1.27, 'left top')
    TEXT('U2 makes its own isolated 5 V (VISO) and the RS-232\nlevels (charge pump C12, C13, C11, C14 = C1..C4 of the\n'
         'data sheet). VISO must not power anything else.\nC10, C15 at pins 20/11.', 68, 44, 1.27, 'left top')
    TEXT('C5 at U1 pin 16 (VCC), C6 at U1 pin 4 (V3). USB D+ / D- go straight from D1 to U1.\n'
         'C18 at J1, C19 at D1 pin 5. Shield tied directly to GND.\n'
         'R6 holds TXD at idle (mark) while the CH340C is in reset (its TXD is only a weak high then).\n'
         'The CH340C has no serial number: every board looks the same to the host.', 8, 39.5, 1.27, 'left top')


def check():
    bad = []
    pinpts = {}
    for ref, c in comps.items():
        for n, pt in c['pins'].items():
            pinpts.setdefault(pt, []).append((ref, n))
    for pt, lst in pinpts.items():
        if pt in wire_ends or len(lst) > 1:
            continue
        if lst[0][0].startswith('H'):
            continue
        bad.append((pt, lst))
    for b in bad:
        print('UNCONNECTED PIN', b)
    return not bad


def write():
    build()
    ok = check()
    os.makedirs(os.path.join(PROJ, 'lib'), exist_ok=True)
    libf = [S('kicad_symbol_lib'), [S('version'), 20241209], [S('generator'), 'upsbridge_gen'],
            [S('generator_version'), '9.0']] + list(CUSTOM.values())
    open(os.path.join(PROJ, 'lib', NAME + '.kicad_sym'), 'w', encoding='utf8', newline='\n').write(dump(libf) + '\n')
    ls = [S('lib_symbols')]
    for lib_id, s in used.items():
        s = copy.deepcopy(s)
        s[1] = lib_id
        ls.append(s)
    sch = [S('kicad_sch'), [S('version'), 20250114], [S('generator'), 'eeschema'], [S('generator_version'), '9.0'],
           [S('uuid'), ROOT_UUID], [S('paper'), 'A4'],
           [S('title_block'), [S('title'), 'UPSBridge - isolated USB to RS-232 adapter for APC Smart-UPS'],
            [S('date'), parts.DATE], [S('rev'), parts.REV],
            [S('comment'), 1, 'USB-B -> CH340C -> ADM3251E (isolated RS-232 with isoPower) -> RJ45 (1=TX 6=GND 7=RX)'],
            [S('comment'), 2, 'Isolated supply: inside U2. USB 5 V -> ferrite -> U2 VCC (always on)']],
           ls] + items + [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]], [S('embedded_fonts'), S('no')]]
    open(os.path.join(PROJ, NAME + '.kicad_sch'), 'w', encoding='utf8', newline='\n').write(dump(sch) + '\n')
    print('wrote schematic,', len(comps), 'symbols; pin check', 'OK' if ok else 'FAILED')


if __name__ == '__main__':
    write()
