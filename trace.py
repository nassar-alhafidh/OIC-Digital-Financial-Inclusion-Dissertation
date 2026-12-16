"""Optional check of the archived JPEG of Essay II Figure 3. Requires Pillow."""
import sys
sys.dont_write_bytecode=True
from checks import ROOT,years,spearman
from PIL import Image
# Pixel rows are measured from the top of the original 800 x 400 raster.
im=Image.open(ROOT/'assets/essay2/fig3.jpeg').convert('RGB')
assert im.size==(800,400)
# Reference gridlines at 1.0, .9, ... .3. Median brightness avoids the blue series.
from statistics import median
rows=[r for r in range(41,335) if 215<median(im.getpixel((i,r))[0]for i in range(80,761,2))<244]
assert rows==[51,88,125,162,199,236,273,310],rows
step=rows[1]-rows[0]
for j,(yr,rho) in enumerate(zip(years,spearman)):
    x=round(99+72.6*j)
    points=[]
    for u in range(x-6,x+7):
        for v in range(40,344):
            r,g,b=im.getpixel((u,v))
            if b-r>100 and g-r>40:points.append(v)
    assert len(points)>30
    observed=sum(points)/len(points)
    expected=rows[0]+step*10*(1-rho)
    print(yr, f'{rho:.6f}  measured={observed:.2f}  expected={expected:.2f}  error={abs(observed-expected):.2f} px')
    assert abs(observed-expected)<1.5
