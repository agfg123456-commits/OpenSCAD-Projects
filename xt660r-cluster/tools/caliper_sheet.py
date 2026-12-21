import numpy as np,re,shapely.geometry as sg,sys
from PIL import Image,ImageDraw,ImageFont
g=open('cover_geometry.scad').read(); D=open('cover_data.scad').read()
P=np.array(re.search(r'cover_outline\s*=\s*\[(.*?)\];',g,re.S).group(1).replace('[','').replace(']','').split(','),float).reshape(-1,2)
out=sg.Polygon(P)
posts={}
for nm,lab in [('post_arm_tip','1'),('post_logo_side','2'),('post_lcd_top','3'),('post_lcd_bottom','4')]:
    v=[float(t) for t in re.search(nm+r'\s*=\s*\[([^\]]+)\]',D).group(1).replace('undef','nan').replace('true','1').replace('false','0').split(',')]
    posts[lab]=np.array(v[:2])
L=P[:,0].max()-P[:,0].min()
end=P[P[:,0]>P[:,0].max()-3]; c=end.mean(0); u=np.linalg.svd(end-c)[2][0]
near=P[P[:,0]>P[:,0].max()-12]; proj=(near-c)@u; E=proj.max()-proj.min(); e0=c+u*proj.min(); e1=c+u*proj.max()
ad=np.array([np.cos(np.radians(-160)),np.sin(np.radians(-160))]); an=np.array([-ad[1],ad[0]])
p1=posts['1']; b=np.array(out.intersection(sg.LineString([p1-an*60,p1+an*60])).coords); Wd=np.linalg.norm(b[1]-b[0])
pairs=[('1','2'),('2','3'),('3','4'),('4','1'),('1','3'),('2','4')]
mv={f'{a}-{b_}':np.linalg.norm(posts[a]-posts[b_]) for a,b_ in pairs}
M=lambda p:np.array([-p[0],p[1]])
W,H=1700,1250; s=7.0; cx,cy=W/2-40,H/2-110
X=lambda p:(cx+p[0]*s, cy-p[1]*s)
im=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(im)
Fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',28); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
Q=np.array([M(q) for q in P]); d.polygon([X(q) for q in Q],fill=(235,235,240)); d.line([X(q) for q in np.vstack([Q,Q[:1]])],fill=(30,30,30),width=4)
R=(200,40,40); B=(30,90,200)
def arrow(p,q,col=R):
    d.line([X(p),X(q)],fill=col,width=4)
    for a_,b_ in [(p,q),(q,p)]:
        v=np.array(X(b_))-np.array(X(a_)); v/=np.linalg.norm(v); n=np.array([-v[1],v[0]]); t=np.array(X(b_))
        d.polygon([tuple(t),tuple(t-v*18+n*8),tuple(t-v*18-n*8)],fill=col)
xmin,xmax=Q[:,0].min(),Q[:,0].max(); yb=-62
arrow((xmin,yb),(xmax,yb)); d.text((X(((xmin+xmax)/2,yb))[0]-150,X((0,yb))[1]+8),'L  overall length',fill=R,font=Fb)
for xx in (xmin,xmax): d.line([X((xx,yb+3)),X((xx,-20))],fill=R,width=1)
off=np.array([-6,0]); arrow(M(e0)+off,M(e1)+off); d.text((X(M(e0)+off)[0]-110,(X(M(e0))[1]+X(M(e1))[1])/2-18),'E',fill=R,font=Fb)
b0,b1=M(b[0]),M(b[1]); arrow(b0,b1); d.text((X(b1)[0]+12,X(b1)[1]+4),'W',fill=R,font=Fb)
for lab,p in posts.items():
    q=M(p); x,y=X(q); d.ellipse([x-16,y-16,x+16,y+16],outline=B,width=5); d.text((x+20,y-36),lab,fill=B,font=Fb)
d.text((20,15),'Measure the BOTTOM HALF (the black part your print sits on), seen from the back as in your photos.',fill=(20,20,20),font=F)
d.text((20,48),'Red = outside sizes. Blue = the 4 screw holes, centre to centre.',fill=(20,20,20),font=F)
y0=H-205
d.text((20,y0),'Model now (for comparison), mm:',fill=(20,20,20),font=Fb)
d.text((20,y0+40),f'L {L:.1f}    E {E:.1f}    W {Wd:.1f}',fill=R,font=Fb)
d.text((20,y0+80),'   '.join(f'{k} {v:.1f}' for k,v in mv.items()),fill=B,font=Fb)
d.text((20,y0+125),'Holes: jaws on the OUTSIDE edges of both holes, then subtract one hole diameter (send that too).',fill=(20,20,20),font=F)
d.text((20,y0+160),'W: straight across the arm, through hole 1, square to the arm.  E: along the end, corner to corner.',fill=(20,20,20),font=F)
im.save('scan/caliper-sheet.png')
