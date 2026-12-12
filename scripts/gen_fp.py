"""Generate the two project footprints in lib/upsbridge.pretty.

1. Converter_DCDC_Mornsun_B05xxS-1WR3_SIP4
   From the Mornsun B_S-1WR3 datasheet (2026.09.07-A/7, page 6): four pins on a
   2.54 mm pitch, hole dia 1.00 mm, case 11.60 x 6.00 mm, pin 1 centre 1.99 mm
   from the case end, pin row 0.90 mm from one long edge.  Origin is midway
   between pins 2 and 3 so the part can be centred on the isolation barrier.
   Pads 2 and 3 are ovals offset outwards so a track can leave each pad
   outside a 4.2 mm wide keepout centred on the origin.

2. RJ45_8P8C_THT_54602-908LF
   Hole pattern of Amphenol/FCI drawing C-BMJ-0102 (same as KiCad's
   RJ45_Amphenol_54602-x08_Horizontal, from which it is derived) with the pin
   holes opened from 0.76 to 0.90 mm so that the in-stock HCTL HC-RJ45-058-1-6
   (drawing asks for 1.0 mm holes) also fits.
"""
import os
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sexp import Sym as S, parse, dump, find, first  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), 'lib', 'upsbridge.pretty')
KFP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
NS = uuid.UUID('6f0f4c5e-3b0a-4e0e-9d55-75707362726b')


def uid(k):
    return str(uuid.uuid5(NS, k))


def line(x1, y1, x2, y2, layer, w):
    return [S('fp_line'), [S('start'), x1, y1], [S('end'), x2, y2],
            [S('stroke'), [S('width'), w], [S('type'), S('solid')]], [S('layer'), layer],
            [S('uuid'), uid('l%s%s%s%s%s' % (x1, y1, x2, y2, layer))]]


def rect(x1, y1, x2, y2, layer, w):
    return [line(x1, y1, x2, y1, layer, w), line(x2, y1, x2, y2, layer, w),
            line(x2, y2, x1, y2, layer, w), line(x1, y2, x1, y1, layer, w)]


def text_prop(name, val, x, y, layer, hide=False, size=1.0):
    p = [S('property'), name, val, [S('at'), x, y, 0], [S('layer'), layer]]
    if hide:
        p.append([S('hide'), S('yes')])
    p += [[S('uuid'), uid('p' + name)],
          [S('effects'), [S('font'), [S('size'), size, size], [S('thickness'), 0.15]]]]
    return p


def mornsun():
    name = 'Converter_DCDC_Mornsun_B05xxS-1WR3_SIP4'
    bx1, bx2, by1, by2 = -5.8, 5.8, -5.1, 0.9
    fp = [S('footprint'), name, [S('version'), 20241229], [S('generator'), 'upsbridge_gen'],
          [S('generator_version'), '9.0'], [S('layer'), 'F.Cu'],
          [S('descr'), 'Mornsun B_S-1WR3 1 W isolated DC-DC, SIP-4, 11.6x6.0x10.16 mm, '
                       'origin between pins 2 and 3, pads 2/3 offset outwards for an isolation gap '
                       '(https://www.mornsun-power.com/public/uploads/pdf/B_S-1WR3.pdf)'],
          [S('tags'), 'Mornsun B0505S-1WR3 SIP-4 isolated DC-DC'],
          text_prop('Reference', 'REF**', 0, -6.1, 'F.SilkS'),
          text_prop('Value', name, 0, 2.6, 'F.Fab'),
          text_prop('Datasheet', 'https://www.mornsun-power.com/public/uploads/pdf/B_S-1WR3.pdf', 0, 0, 'F.Fab', hide=True),
          text_prop('Description', '1 W isolated unregulated DC-DC converter, SIP-4', 0, 0, 'F.Fab', hide=True),
          [S('attr'), S('through_hole')]]
    # fabrication outline with pin-1 chamfer
    c = 1.0
    pts = [(bx1 + c, by2), (bx2, by2), (bx2, by1), (bx1, by1), (bx1, by2 - c), (bx1 + c, by2)]
    for a, b in zip(pts, pts[1:]):
        fp.append(line(a[0], a[1], b[0], b[1], 'F.Fab', 0.1))
    # silkscreen: body outline, broken around the pads along the pin edge
    s = 0.12
    sx1, sx2, sy1, sy2 = bx1 - s, bx2 + s, by1 - s, by2 + s
    fp += [line(sx1, sy1, sx2, sy1, 'F.SilkS', s), line(sx1, sy1, sx1, sy2, 'F.SilkS', s),
           line(sx2, sy1, sx2, sy2, 'F.SilkS', s)]
    fp += [line(sx1, sy2, -4.85, sy2, 'F.SilkS', s), line(4.85, sy2, sx2, sy2, 'F.SilkS', s)]
    # pin 1 marker
    fp.append(line(-6.3, 0.6, -6.3, -0.6, 'F.SilkS', 0.2))
    # courtyard
    fp += rect(bx1 - 0.25, by1 - 0.25, bx2 + 0.25, 1.4, 'F.CrtYd', 0.05)
    fp.append([S('fp_text'), S('user'), '${REFERENCE}', [S('at'), 0, -2.5, 0], [S('layer'), 'F.Fab'],
               [S('uuid'), uid('reftext')],
               [S('effects'), [S('font'), [S('size'), 1, 1], [S('thickness'), 0.15]]]])

    def pad(num, x, shape, sx, sy, off=0.0):
        d = [S('drill'), 1.0]
        if off:
            d.append([S('offset'), off, 0])
        return [S('pad'), num, S('thru_hole'), S(shape), [S('at'), x, 0], [S('size'), sx, sy], d,
                [S('layers'), '*.Cu', '*.Mask'], [S('remove_unused_layers'), S('no')],
                [S('uuid'), uid('pad' + num)]]
    fp += [pad('1', -3.81, 'rect', 1.5, 2.2),
           pad('2', -1.27, 'oval', 2.2, 1.5, -0.35),
           pad('3', 1.27, 'oval', 2.2, 1.5, 0.35),
           pad('4', 3.81, 'oval', 1.5, 2.2)]
    fp.append([S('embedded_fonts'), S('no')])
    # Murata CRE1 SIP-4 body is within 0.1 mm of this part; used for rendering only
    fp.append([S('model'), '${KICAD10_3DMODEL_DIR}/Converter_DCDC.3dshapes/Converter_DCDC_Murata_CRE1xxxxxxSC_THT.step',
               [S('offset'), [S('xyz'), -3.81, 0, 0]], [S('scale'), [S('xyz'), 1, 1, 1]],
               [S('rotate'), [S('xyz'), 0, 0, -90]]])
    return name, fp


def rj45():
    name = 'RJ45_8P8C_THT_54602-908LF'
    src = os.path.join(KFP, 'Connector_RJ.pretty', 'RJ45_Amphenol_54602-x08_Horizontal.kicad_mod')
    fp = parse(open(src, encoding='utf8').read())
    fp[1] = name
    for it in fp[1:]:
        if not isinstance(it, list):
            continue
        if it[0] == 'descr':
            it[1] = ('8P8C unshielded modular jack without magnetics, hole pattern of Amphenol 54602-x08 '
                     '(drawing C-BMJ-0102), pin holes 0.9 mm so HCTL HC-RJ45-058-1-6 also fits')
        if it[0] == 'property' and it[1] == 'Value':
            it[2] = name
        if it[0] == 'pad' and it[2] == 'thru_hole':
            first(it, 'size')[1:] = [1.6, 1.6]
            first(it, 'drill')[1:] = [0.9]
    return name, clip_silk(fp, 'y', 13.55)


def clip_silk(fp, axis, limit):
    """Drop / shorten front-face silkscreen lines that would hang over the board edge."""
    keep = [fp[0]]
    for it in fp[1:]:
        if isinstance(it, list) and it[0] == 'fp_line' and first(it, 'layer')[1] == 'F.SilkS':
            s, e = first(it, 'start'), first(it, 'end')
            i = 1 if axis == 'x' else 2
            a, b = float(s[i]), float(e[i])
            if a > limit and b > limit:
                continue
            s[i] = min(a, limit)
            e[i] = min(b, limit)
        keep.append(it)
    return keep


def usbb():
    """KiCad USB_B_OST_USB-B1HSxx_Horizontal re-used for XUNPU USB-B10-BRW.

    The XUNPU drawing gives the identical land pattern (4 x 0.92 mm holes on 2.50 x 2.00 mm,
    2 x 2.30 mm shell holes 12.04 mm apart, 2.71 mm from the nearer pin row).  Only the
    front-edge silkscreen is trimmed so it does not run over the board edge.
    """
    name = 'USB_B_THT_Horizontal_USB-B10-BRW'
    src = os.path.join(KFP, 'Connector_USB.pretty', 'USB_B_OST_USB-B1HSxx_Horizontal.kicad_mod')
    fp = parse(open(src, encoding='utf8').read())
    fp[1] = name
    for it in fp[1:]:
        if isinstance(it, list) and it[0] == 'property' and it[1] == 'Value':
            it[2] = name
        if isinstance(it, list) and it[0] == 'descr':
            it[1] = 'USB Type-B receptacle, through-hole, horizontal; XUNPU USB-B10-BRW (same land pattern as OST USB-B1HSxx)'
    return name, clip_silk(fp, 'x', 14.6)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fp in (mornsun(), rj45(), usbb()):
        open(os.path.join(OUT, name + '.kicad_mod'), 'w', encoding='utf8', newline='\n').write(dump(fp) + '\n')
        print('wrote', name)
