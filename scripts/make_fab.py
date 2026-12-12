"""Produce the fabrication / assembly outputs in fab/ and docs/.

  fab/upsbridge-gerbers.zip      Gerbers + Excellon drill files for JLCPCB
  fab/upsbridge-bom-jlcpcb.csv   BOM in JLCPCB assembly format
  fab/upsbridge-cpl-jlcpcb.csv   component placement list in JLCPCB format
  docs/upsbridge-schematic.pdf, docs/erc.rpt, docs/drc.rpt
"""
import csv
import os
import re
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pcbnew  # noqa: E402

PROJ = os.path.dirname(HERE)
NAME = 'upsbridge'
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PCB = os.path.join(PROJ, NAME + '.kicad_pcb')
SCH = os.path.join(PROJ, NAME + '.kicad_sch')
FAB = os.path.join(PROJ, 'fab')
DOCS = os.path.join(PROJ, 'docs')

# KiCad footprint orientation -> JLCPCB (tape/reel) orientation, degrees added to KiCad's rotation.
# IC / SOT values are from the JLCKicadTools community table (cpl_rotations_db.csv); two-pin
# chip parts need none.  JLCPCB reviews rotations anyway - check their placement preview.
# JLCPCB / LCSC footprints for SOIC, SSOP, SOT-23-5 and SOT-23-6 are drawn with the pins in two horizontal
# rows and pin 1 bottom-left, i.e. KiCad's footprint turned a quarter turn: correction 270.  Three-pin
# SOT-23 is drawn with pin 1 bottom-right: correction 180.  (Owner saw D1 a quarter turn off with 180.)
ROT = [(r'^SOT-23$', 180), (r'^SOT-23-[56]$', 270), (r'^SOIC-', 270), (r'^SSOP-', 270)]
# Per-part overrides, applied after the table above: reference -> degrees added to the rotation.
# Fill these in from what JLCPCB's placement preview shows.
ROT_REF = {'J1': 90}        # preview showed the USB socket opening a quarter turn clockwise from where it belongs
# Through-hole connectors: the KiCad footprint origin is pin 1, but JLCPCB places a part by the centre of
# its own footprint, which is the centre of its copper pads (plain mounting holes do not count).
CENTRE_ON_PADS = ('J1', 'J2')


def run(*a):
    r = subprocess.run([CLI] + list(a), capture_output=True, text=True)
    if r.returncode not in (0,):
        print(r.stdout, r.stderr)
    return r


def main():
    for d in (FAB, DOCS):
        os.makedirs(d, exist_ok=True)
    g = os.path.join(FAB, 'gerbers')
    shutil.rmtree(g, ignore_errors=True)
    os.makedirs(g)
    run('pcb', 'export', 'gerbers', '-o', g + os.sep,
        '-l', 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts',
        '--subtract-soldermask', '--use-drill-file-origin', '--no-netlist', PCB)
    run('pcb', 'export', 'drill', '-o', g + os.sep, '--format', 'excellon', '--drill-origin', 'plot',
        '--excellon-units', 'mm', '--excellon-zeros-format', 'decimal', '--excellon-oval-format', 'alternate',
        '--excellon-separate-th', '--generate-map', '--map-format', 'gerberx2', PCB)
    for f in os.listdir(g):
        if f.endswith('.gbrjob'):
            os.remove(os.path.join(g, f))
    z = os.path.join(FAB, NAME + '-gerbers.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(os.listdir(g)):
            zf.write(os.path.join(g, f), f)
    print('gerbers:', sorted(os.listdir(g)))

    # ---- placement
    board = pcbnew.LoadBoard(PCB)
    aux = board.GetDesignSettings().GetAuxOrigin()
    rows = []
    bom = {}
    for fp in sorted(board.GetFootprints(), key=lambda f: (re.sub(r'\d', '', f.GetReference()), int(re.sub(r'\D', '', f.GetReference()) or 0))):
        ref = fp.GetReference()
        if fp.GetAttributes() & pcbnew.FP_EXCLUDE_FROM_BOM:
            continue
        name = str(fp.GetFPID().GetLibItemName())
        lcsc = fp.GetFieldText('LCSC') if fp.HasField('LCSC') else ''
        mpn = fp.GetFieldText('MPN') if fp.HasField('MPN') else ''
        val = fp.GetValue()
        key = (val, name, lcsc, mpn)
        bom.setdefault(key, []).append(ref)
        pos = fp.GetPosition()
        px, py = pos.x, pos.y
        if ref in CENTRE_ON_PADS:
            xs, ys = [], []
            for pad in fp.Pads():
                if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    continue
                bb = pad.GetBoundingBox()
                xs += [bb.GetLeft(), bb.GetRight()]; ys += [bb.GetTop(), bb.GetBottom()]
            px, py = (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2
        x = pcbnew.ToMM(px - aux.x)
        y = -pcbnew.ToMM(py - aux.y)
        rot = fp.GetOrientationDegrees()
        for pat, corr in ROT:
            if re.match(pat, name):
                rot += corr
        rot = (rot + ROT_REF.get(ref, 0)) % 360
        rows.append([ref, val, name, '%.4fmm' % x, '%.4fmm' % y, 'Top', '%g' % rot])
    with open(os.path.join(FAB, NAME + '-cpl-jlcpcb.csv'), 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['Designator', 'Val', 'Package', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
        w.writerows(rows)
    with open(os.path.join(FAB, NAME + '-bom-jlcpcb.csv'), 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['Comment', 'Designator', 'Footprint', 'JLCPCB Part #', 'MPN'])
        for (val, name, lcsc, mpn), refs in bom.items():
            w.writerow([val, ','.join(refs), name, lcsc, mpn])
    print('cpl rows', len(rows), 'bom lines', len(bom))
    print('parts without LCSC number:', [(k[0], v) for k, v in bom.items() if not k[2]])

    # ---- documents
    run('sch', 'export', 'pdf', '-o', os.path.join(DOCS, NAME + '-schematic.pdf'), SCH)
    r = run('sch', 'erc', '--severity-all', '-o', os.path.join(DOCS, 'erc.rpt'), SCH)
    print(r.stdout.strip().splitlines()[0])
    r = run('pcb', 'drc', '--schematic-parity', '--severity-all', '--all-track-errors', '-o', os.path.join(DOCS, 'drc.rpt'), PCB)
    print(' | '.join(r.stdout.strip().splitlines()[:3]))
    run('pcb', 'export', 'pdf', '-o', os.path.join(DOCS, NAME + '-assembly-top.pdf'), '-l', 'F.Fab,F.SilkS,Edge.Cuts',
        '--mode-single', PCB)


if __name__ == '__main__':
    main()
