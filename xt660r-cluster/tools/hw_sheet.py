import numpy as np,re,shapely.geometry as sg
from PIL import Image,ImageDraw,ImageFont
g=open('cover_geometry.scad').read(); D=open('cover_data.scad').read()
P=np.array(re.search(r'cover_outline\s*=\s*\[(.*?)\];',g,re.S).group(1).replace('[','').replace(']','').split(','),float).reshape(-1,2)
out=sg.Polygon(P)
_r=sg.LineString(np.vstack([P,P[:1]])); P=np.array([_r.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,3000,endpoint=False)])   # dense, evenly spaced
posts={}
for nm,lab in [('post_arm_tip','1'),('post_logo_side','2'),('post_lcd_top','3'),('post_lcd_bottom','4')]:
    posts[lab]=np.array([float(t) for t in re.search(nm+r'\s*=\s*\[([^\]]+)\]',D).group(1).split(',')[:2]])
def fitdir(sel):
    Q=P[sel]; c=Q.mean(0); u=np.linalg.svd(Q-c)[2][0]; return c,u if u[0]>0 else -u
# long top edge: the straight top wall over the LCD/logo (y high, x from -20 to 60)
ct,ut=fitdir((P[:,1]>30)&(P[:,0]>-20)&(P[:,0]<60)); nt=np.array([-ut[1],ut[0]])
proj=P@nt; H=proj.max()-proj.min()
top_pt=P[np.argmax(proj)]; bot_pt=P[np.argmin(proj)]
# arm axis: average direction of its two long walls; W through hole 1, square to that
cu,uu=fitdir((P[:,0]<-50)&(P[:,0]>-95)&(P[:,1]>0)); cl,ul=fitdir((P[:,0]<-50)&(P[:,0]>-95)&(P[:,1]<-15))
ua=(uu+ul); ua/=np.linalg.norm(ua); na=np.array([-ua[1],ua[0]])
p1=posts['1']; seg=np.array(out.intersection(sg.LineString([p1-na*60,p1+na*60])).coords); W=np.linalg.norm(seg[1]-seg[0])
print('model H %.1f  W %.1f'%(H,W))
# drawing, seen from the BACK (mirror x)
M=lambda p:np.array([-p[0],p[1]])
Wd,Hd=1700,1150; s=7.0; cx,cy=Wd/2-40,Hd/2-60
X=lambda p:(cx+p[0]*s, cy-p[1]*s)
im=Image.new('RGB',(Wd,Hd),(255,255,255)); d=ImageDraw.Draw(im)
Fb=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30); F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',25)
Q=np.array([M(q) for q in P]); d.polygon([X(q) for q in Q],fill=(235,235,240)); d.line([X(q) for q in np.vstack([Q,Q[:1]])],fill=(30,30,30),width=4)
R=(200,40,40); B=(30,90,200); G=(120,120,120)
def arrow(p,q,col=R,w=5):
    d.line([X(p),X(q)],fill=col,width=w)
    for a_,b_ in [(p,q),(q,p)]:
        v=np.array(X(b_))-np.array(X(a_)); v/=np.linalg.norm(v); n=np.array([-v[1],v[0]]); t=np.array(X(b_))
        d.polygon([tuple(t),tuple(t-v*22+n*10),tuple(t-v*22-n*10)],fill=col)
# H: square to the long top edge, from the top edge line to the lowest corner; drawn beside the shape
ntM=M(nt); utM=M(ut)
off=M(bot_pt)
a=off+utM*0; b_=off+ntM*H
xshift=-utM*12
arrow(a+xshift,b_+xshift)
for t_ in np.linspace(0,1,9)[:-1:2]:
    p_=M(bot_pt)+(xshift)*t_; q_=M(bot_pt)+(xshift)*(t_+1/8); d.line([X(p_),X(q_)],fill=R,width=2)   # dashed: from the lowest corner over to the arrow
mid=(np.array(X(a+xshift))+np.array(X(b_+xshift)))/2
d.text((mid[0]+18,mid[1]-20),'H',fill=R,font=Fb)
# the long top edge, highlighted
te=np.array([M(q) for q in P[(P[:,1]>30)&(P[:,0]>-20)&(P[:,0]<60)]]); te=te[np.argsort(te[:,0])]
d.line([X(q) for q in te],fill=(240,170,30),width=9)
d.text((X(te[len(te)//2])[0]-140,X(te[len(te)//2])[1]-48),'long top edge',fill=(200,130,0),font=F)
# W: through hole 1, square to the arm
arrow(M(seg[0]),M(seg[1]))
d.text((X(M(seg[1]))[0]+14,X(M(seg[1]))[1]-10),'W',fill=R,font=Fb)
for lab,p in posts.items():
    q=M(p); x,y=X(q); d.ellipse([x-15,y-15,x+15,y+15],outline=B,width=4); d.text((x+18,y-34),lab,fill=B,font=Fb)
d.text((20,15),'Measure the BOTTOM HALF, seen from the back (as in your photos).',fill=(20,20,20),font=F)
d.text((20,50),'Red arrows = the two sizes to check.',fill=(20,20,20),font=F)
y0=Hd-215
d.text((20,y0),'H  overall height: caliper square to the long top edge (orange),',fill=(20,20,20),font=F)
d.text((20,y0+32),'    from that edge down to the lowest corner, under the LCD.',fill=(20,20,20),font=F)
d.text((1150,y0+14),'Model: %.1f mm'%H,fill=R,font=Fb)
d.text((20,y0+85),'W  arm width: jaws straight across the arm, crossing the centre',fill=(20,20,20),font=F)
d.text((20,y0+117),'    of hole 1, square to the arm.',fill=(20,20,20),font=F)
d.text((1150,y0+99),'Model: %.1f mm'%W,fill=R,font=Fb)
d.text((20,y0+170),'Within about 0.5 mm of the model = ready to print.',fill=(20,120,40),font=F)
im.save('scan/caliper-sheet-H-W.png')
