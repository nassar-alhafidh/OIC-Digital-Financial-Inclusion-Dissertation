"""Optional rebuild of thesis display copies from the checked tables and data."""
import sys
sys.dont_write_bytecode=True
from checks import *
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor,Color
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
font=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/usr/share/fonts/truetype/liberation')
for n,s in [('R','Regular'),('B','Bold')]:fm.registerFont(TTFont(n,str(font/f'LiberationSans-{s}.ttf')))
ink='#162d41';blue='#215983';teal='#006862';amber='#a34b13';gray='#516577';white='#ffffff';rule='#d4dfe5';mist='#eef4f6'
def start(n,h,title):
    global p
    p=Canvas(str(ROOT/f'assets/thesis/figure-{n:02}.pdf'),pagesize=(428,h),invariant=1)
    p.setTitle(title);p.setAuthor('Thesis figure adapted from Essay I' if n<5 else 'Thesis figure adapted from Essay II')
def col(v):return HexColor(v) if isinstance(v,str)else v
def text(x,y,t,size=10,f='R',c=ink,align='c'):
    p.setFillColor(col(c));p.setFont(f,size)
    w=fm.stringWidth(t,f,size)
    assert x-{'c':.5,'l':0,'r':1}[align]*w>-.2 and x+{'c':.5,'l':1,'r':0}[align]*w<428.2,(x,t,size,w)
    {'c':p.drawCentredString,'r':p.drawRightString,'l':p.drawString}[align](x,y,t)
def line(a,b,u,v,c=rule,w=.55):
    p.setStrokeColor(col(c));p.setLineWidth(w);p.line(a,b,u,v)
def rect(x,y,w,h,c):
    p.setFillColor(col(c));p.rect(x,y,w,h,stroke=0,fill=1)
def dot(x,y,r,c):
    p.setFillColor(col(c));p.circle(x,y,r,stroke=0,fill=1)
def poly(pts,c):
    q=p.beginPath();q.moveTo(*pts[0])
    for xy in pts[1:]:q.lineTo(*xy)
    q.close();p.setFillColor(col(c));p.drawPath(q,fill=1,stroke=0)
def arrow(x,y,u,v):
    line(x,y,u,v,gray,.9);dx,dy=(u-x)/math.hypot(u-x,v-y),(v-y)/math.hypot(u-x,v-y)
    poly([(u,v),(u-4*dx+2*dy,v-4*dy-2*dx),(u-4*dx-2*dy,v-4*dy+2*dx)],gray)
def workflow():
    start(1,231,'DFI measurement and internal validation')
    def block(x,y,name,rows,colour=blue):
        bg={teal:'#e5f3f0',amber:'#fff2e4',blue:'#edf3f8'}[colour]
        width=132;rect(x-66,y-22,width,44,bg);rect(x-66,y+20,width,2,colour)
        text(x,y+7,name,10.3,'B',colour)
        for j,s in enumerate(rows):text(x,y-5-11*j,s,9.65)
    a,b,c=67,214,361
    block(a,207,'1   Data collection',['40 OIC economies','2015–2024'])
    block(b,207,'2   Panel preparation',['Cleaning, imputation,','consistency and outliers'])
    block(c,207,'3   Standardisation',['Z-scores for the','six DFI indicators'])
    arrow(a+67,207,b-67,207);arrow(b+67,207,c-67,207);arrow(c,184,c,175)
    block(c,152,'4   PCA diagnostics',['Correlations, KMO and','Bartlett’s test'])
    block(b,152,'5   PCA extraction',['Component loadings','and indicator weights'])
    block(a,152,'6   DFI score',['Weighted index on','a 0–100 scale'],teal)
    arrow(c-67,152,b+67,152);arrow(b-67,152,a+67,152)
    line(a,130,a,122,gray,.9);line(a,122,c,122,gray,.9)
    for x in (a,b,c):arrow(x,122,x,113)
    block(a,90,'Internal checks',['Temporal stability, ranks','and distributions'],amber)
    block(b,90,'Model recovery',['Tree-based estimates','of the PCA score'],amber)
    block(c,90,'Feature attribution',['Global and local','SHAP attribution'],amber)
    for x in (a,b,c):line(x,68,x,59,gray,.9)
    line(a,59,c,59,gray,.9);arrow(b,59,b,48)
    rect(1,2,426,45,ink)
    text(214,29,'Combined evidence on the reliability of the DFI index',11,'B',white)
    text(214,13,'Implications for digital financial inclusion policy in OIC economies',10,'R',white)
    p.save()
def heatmap():
    start(4,303,'Pearson correlations for six DFI indicators')
    labels=['Agents','ATMs','Internet','Accounts','Trans.','Value/GDP']
    for i,row in enumerate(C):
        y=227-i*37
        text(71,y+14,labels[i],10.2,'B',ink,'r')
        text(105+58*i,276,labels[i],10,'B')
        for j,v in enumerate(row):
            x=76+j*58
            def fill(v):
                target=col('#993606'if v>0 else '#115e9a')
                a=abs(v)**.74
                return Color(*(1-(1-k)*a for k in target.rgb()))
            rect(x,y,57,36,fill(v))
            text(x+28.5,y+14,f'{v:.3f}'.replace('-','−'),11,'B' if i==j else 'R',white if abs(v)>.56 else ink)
    for i in range(240):rect(131+i*.95,21,1.75,8,fill((i-119.5)/119.5))
    for x,s in [(131,'−1'),(245,'0'),(359,'+1')]:text(x,8,s,10,'B')
    text(123,21,'Negative',10,'R',blue,'r');text(368,21,'Positive',10,'R',amber,'l')
    p.save()
def memory():
    start(7,206,'Spearman rank correlation with 2015')
    text(6,191,'Spearman rank correlation with 2015',11,'B',ink,'l')
    text(423,191,'40 economies',10,'R',gray,'r')
    x=lambda i:37+40.65*i
    y=lambda v:23+145*v
    for i in range(6):
        v=i*.2;line(30,y(v),412,y(v));text(24,y(v)-3,f'{v:.1f}',10,'R',gray,'r')
    for i,v in enumerate(spearman):
        if i:line(x(i-1),y(spearman[i-1]),x(i),y(v),teal,1.8)
        dot(x(i),y(v),3.4,teal)
        text(x(i),y(v)+8,f'{v:.3f}',10,'B',teal)
        text(x(i),6,str(years[i]),10,'R',ink)
    p.save()
def channels():
    start(8,342,'Channel visibility across 40 economies in 2024')
    def marker(a,b,k):
        if k==0:dot(a,b,3.1,blue)
        if k==1:rect(a-3,b-3,6,6,amber)
        if k==2:poly([(a-3.4,b),(a,b+3.4),(a+3.4,b),(a,b-3.4)],teal)
        if k==3:poly([(a-3.6,b-2.9),(a+3.6,b-2.9),(a,b+3.6)],'#784b70')
    x=lambda v:35+(v+1.4)*108
    y=lambda v:127+70*v
    text(3,329,'Mobile money visibility',10.7,'B',ink,'l')
    for i in range(-2,5):
        a=x(i/2);line(a,77,a,301);text(a,63,f'{i/2:.1f}'.replace('-','−'),9.3,'R',gray)
    for i in range(-1,6):
        b=y(i/2);line(33,b,414,b);text(28,b-3,f'{i/2:.1f}'.replace('-','−'),9.4,'R',gray,'r')
    p.setDash(3,2);line(x(0),77,x(0),302,gray,.9);line(33,y(0),414,y(0),gray,.9);p.setDash()
    text(221,47,'Bank-led digital visibility',10.7,'B')
    for i,s in enumerate(['Mobile money visible','Bank-led screen','Hybrid or transitional','Low on both proxies']):
        a=[6,125,221,333][i]
        marker(a,313,i);text(a+6,310,s,9.25,'R',ink,'l')
    pts={}
    for name,(b,m)in proxy.items():
        a,v=x(b),y(m)
        k=0 if name in mobile else 1 if name in flags else 3 if name in low else 2
        marker(a,v,k);pts[name]=(a,v)
    shifts={'Senegal':(-43,0),'Benin':(1,7),'Nigeria':(6,-1),'Guinea-Bissau':(6,3),'Cote d\'Ivoire':(6,-6),'Burkina Faso':(6,1),'Guinea':(6,-6),'Mali':(6,0),'Mozambique':(6,-4),'Togo':(6,-5)}
    for name,(dx,dy) in shifts.items():
        a,b=pts[name];text(a+dx,b+dy,proper(name),9.45,'R',ink,'l')
    # A compact identifier key keeps all eight country names legible.
    order8=sorted(flags,key=lambda k:proxy[k][0])
    for i,k in enumerate(order8):
        a,b=pts[k]
        lx=[264,286,308,325,343,361,380,402][i]
        ly=143 if i%2==0 else 158
        line(a,b+3,lx,ly-6,amber,.6)
        dot(lx,ly,6.4,amber);text(lx,ly-3.1,str(i+1),9,'B',white)
        left=[3,135,234,325][i%4];bottom=26 if i<4 else 8
        text(left,bottom,str(i+1),9.8,'B',amber,'l');text(left+11,bottom,k,9.7,'R',ink,'l')
    p.save()
def bars(n):
    if n==9:
        rows=[(k,proxy[k][0]-proxy[k][1],k in flags)for k in gaporder[:12]]
        title='Channel-observation gap';key='Meets all three criteria';key2='Other';mx=2.6
    if n==10:
        rows=[(k,proxy[k][1],k in mobile) for k in order[:12]]
        title='Mobile money visibility';key='Top quartile';key2='Next two';mx=2.3
    if n==11:
        rows=list(zip(['Transactions per 1,000 adults','Transaction value / GDP','ATMs per 100,000 adults','Agents per 100,000 adults','Accounts per 1,000 adults','Internet penetration'],importance,[True]*6))
        title='Random Forest importance';mx=.4
    h=238 if n!=11 else 176
    start(n,h,title)
    text(3,h-14,title,11,'B',ink,'l')
    if n!=11:
        for a,c,s in [(199,teal,key),(359,'#96a8b6',key2)]:
            rect(a,h-14,9,8,c);text(a+13,h-14,s,9.45,'R',ink,'l')
    left=133 if n!=11 else 166
    for j,(name,v,hi)in enumerate(rows):
        b=h-35-j*(17.15 if n!=11 else 24.3)
        text(left-8,b-3.5,proper(name),10.45,'R',ink,'r')
        rect(left,b-4.8,246 if n!=11 else 211,9.6,mist)
        rect(left,b-4.8,(246 if n!=11 else 211)*v/mx,9.6,teal if hi else '#96a8b6')
        text(422,b-3.55,f'{v:.3f}',10.35,'B'if hi else 'R',ink,'r')
        if n==10 and j==9:line(3,b-8.5,421,b-8.5,gray,.5)
    p.save()
if __name__=='__main__':
    workflow();heatmap();memory();channels()
    for i in (9,10,11):bars(i)
