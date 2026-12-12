"""Rasterise an SVG (optionally a crop of it) to PNG with wxPython's nanosvg.

usage: svg2png.py in.svg out.png scale [x0 y0 x1 y1]   (crop in mm) [page_w page_h]
"""
import sys
import wx

app = wx.App(False)
src, dst, scale = sys.argv[1], sys.argv[2], float(sys.argv[3])
w, h = float(sys.argv[8]) if len(sys.argv) > 8 else 297.0, float(sys.argv[9]) if len(sys.argv) > 9 else 210.0
bmp = wx.BitmapBundle.FromSVGFile(src, wx.Size(int(w * scale), int(h * scale))).GetBitmap(wx.Size(int(w * scale), int(h * scale)))
im = bmp.ConvertToImage()
if im.HasAlpha():
    # flatten on white
    bg = wx.Bitmap(im.GetWidth(), im.GetHeight())
    dc = wx.MemoryDC(bg)
    dc.SetBackground(wx.Brush(wx.Colour(255, 255, 255)))
    dc.Clear()
    dc.DrawBitmap(wx.Bitmap(im), 0, 0, True)
    dc.SelectObject(wx.NullBitmap)
    im = bg.ConvertToImage()
if len(sys.argv) > 4:
    x0, y0, x1, y1 = [float(v) * scale for v in sys.argv[4:8]]
    im = im.GetSubImage(wx.Rect(int(x0), int(y0), int(x1 - x0), int(y1 - y0)))
im.SaveFile(dst, wx.BITMAP_TYPE_PNG)
print(w, h, im.GetWidth(), im.GetHeight())
