"""Render board layers to PNG. usage: view.py name layers [x0 y0 x1 y1 scale] [--mirror]  (board mm)"""
import subprocess, sys, os
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
a = [x for x in sys.argv[1:] if not x.startswith('--')]
name, layers = a[0], a[1]
x0, y0, x1, y1, s = [float(v) for v in (a[2:7] if len(a) >= 7 else (-2, -2, 76, 32, 16))]
svg = os.path.join(PROJ, 'out', name + '.svg')
cmd = [CLI, 'pcb', 'export', 'svg', '--mode-single', '--layers', layers, '--page-size-mode', '0',
       '--exclude-drawing-sheet', '-o', svg, os.path.join(PROJ, 'upsbridge.kicad_pcb')]
subprocess.run(cmd, check=True, capture_output=True)
subprocess.run([sys.executable, os.path.join(PROJ, 'scripts', 'svg2png.py'), svg, os.path.join(PROJ, 'out', name + '.png'),
                str(s), str(x0 + 100), str(y0 + 60), str(x1 + 100), str(y1 + 60)], check=True)
