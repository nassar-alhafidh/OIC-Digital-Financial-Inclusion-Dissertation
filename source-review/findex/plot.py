"""Optional rebuild of the included vector figure. Pass a Liberation Serif font folder if needed."""
import sys,csv
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
h=Path(__file__).resolve().parent
font=Path(sys.argv[1])if len(sys.argv)>1 else Path('/usr/share/fonts/truetype/liberation')
for n,s in [('R','Regular'),('B','Bold')]:pdfmetrics.registerFont(TTFont(n,str(font/f'LiberationSerif-{s}.ttf')))
with (h/'matches.csv').open(encoding='utf-8') as f:
    rows=[r for r in csv.DictReader(f)if r['year']=='2024' and r['status']=='matched']
assert len(rows)==31
p=Canvas(str(h.parents[1]/'assets/synthesis/findex.pdf'),pagesize=(422,247),invariant=1)
p.setTitle('DFI and digital payment participation ranks in 2024')
p.setAuthor('Thesis calculations using Essay I and Global Findex 2025')
ink=HexColor('#19242e');accent=HexColor('#005d64'); grey=HexColor('#65717d');faint=HexColor('#d9dfe2')
def x(r):return 44+(int(r)-1)*11.9
def y(r):return 229-(int(r)-1)*6.45
def text(a,b,s,face='R',size=10,col=ink,align='center'):
    p.setFillColor(col);p.setFont(face,size)
    {'center':p.drawCentredString,'left':p.drawString,'right':p.drawRightString}[align](a,b,s)
def marker(a,b,flag):
    p.setFillColor(accent if flag else grey)
    p.setStrokeColorRGB(1,1,1);p.setLineWidth(.85)
    if flag:
        p.rect(a-3.8,b-3.8,7.6,7.6,fill=1)
    else:p.circle(a,b,3,fill=1)
for t in [1,5,10,15,20,25,31]:
    p.setLineWidth(.48);p.setStrokeColor(faint)
    p.line(x(1),y(t),x(31),y(t));p.line(x(t),y(1),x(t),y(31))
    text(x(t),20,str(t));text(34,y(t)-3,str(t),align='right')
p.setStrokeColor(grey);p.setLineWidth(.85);p.setDash(3,3);p.line(x(1),y(1),x(31),y(31));p.setDash()
text(222,4,'DFI rank','B',11)
p.saveState();p.translate(12,132);p.rotate(90);text(0,0,'Digital payment participation rank','B',11);p.restoreState()
offsets={'SEN':(6,-9),'SAU':(-7,1),'MYS':(7,-2),'UGA':(7,-3),'JOR':(7,2),'TUR':(-6,-2),'GIN':(6,-5),'BEN':(6,-4)}
for r in rows:
    a=x(r['dfi_rank']);b=y(r['payment_rank']);flag=r['essay2_screen']=='1'
    marker(a,b,flag)
    if r['code']in offsets:
        dx,dy=offsets[r['code']]
        text(a+dx,b+dy,r['economy'],'B'if flag else 'R',10.6,accent if flag else ink,'left' if dx>0 else 'right')
marker(64,81,True);text(73,78,'Meets the Essay II criteria','R',10,ink,'left')
marker(64,62,False);text(73,59,'Other matched economy','R',10,ink,'left')
p.save()
