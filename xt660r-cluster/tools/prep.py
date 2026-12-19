import numpy as np, trimesh
from scipy import ndimage
import shapely.geometry as sg
B=trimesh.load('bot_full_aligned4.stl',process=False);B.merge_vertices()
VB=B.vertices; NB=B.vertex_normals
H=np.load('H.npy'); Hin=np.load('Hin.npy'); res=0.25; x0,y0=-80,-55
def Hat(Hm,x,y): return float(Hm[int((y-y0)/res),int((x-x0)/res)])
# window face plane from cleaned top around the new opening
W=np.load('win_final.npy'); poly=sg.Polygon(W)
gx,gy=np.meshgrid(x0+(np.arange(H.shape[1])+.5)*res,y0+(np.arange(H.shape[0])+.5)*res)
ring=poly.buffer(1.6).difference(poly.buffer(0.3))
from shapely import vectorized
m=vectorized.contains(ring,gx,gy)
P=np.c_[gx[m],gy[m],H[m]]; A_=np.c_[P[:,0],P[:,1],np.ones(len(P))]; coef=np.linalg.lstsq(A_,P[:,2],rcond=None)[0]
res_=P[:,2]-A_@coef; print('window face plane z = %.4f x + %.4f y + %.3f  rms %.3f  (tilt %.2f deg)'%(*coef,np.std(res_),np.degrees(np.arctan(np.hypot(coef[0],coef[1])))))
# arm-tip post: points with outward-facing normals around candidate, robust circle fit with r ~3.1
cand=np.array([106.5,-15.4]); s=(np.hypot(VB[:,0]-cand[0],VB[:,1]-cand[1])<6)&(VB[:,2]>2.5)&(VB[:,2]<9)&(np.abs(NB[:,2])<0.4)
Q=VB[s]; Nq=NB[s]; best=None; rng=np.random.default_rng(1)
for _ in range(4000):
    i=rng.choice(len(Q),3,replace=False); p=Q[i,:2]
    a=np.c_[2*(p[1:]-p[0])]; b=(p[1:]**2).sum(1)-(p[0]**2).sum()
    try: c=np.linalg.solve(a,b)
    except: continue
    r=np.linalg.norm(p[0]-c)
    if not 2.5<r<3.8: continue
    d=np.abs(np.hypot(Q[:,0]-c[0],Q[:,1]-c[1])-r); out=((Q[:,:2]-c)*Nq[:,:2]).sum(1)>0
    k=((d<0.15)&out).sum()
    if best is None or k>best[0]: best=(k,c,r)
print('arm-tip post centre',best[1].round(2),'r',round(best[2],2),'inliers',best[0])
tipc=best[1]
for nm,c in [('logo-side',np.array([29.0,22.5])),('arm-tip',tipc)]:
    near=np.hypot(VB[:,0]-c[0],VB[:,1]-c[1])<2.8
    print(nm,'post lowest z (pct 1/3)',np.percentile(VB[near,2],[1,3]).round(2),' ceiling Hin',round(Hat(Hin,*c),2),' outer H',round(Hat(H,*c),2))
# button boss depth: B points in annulus around upper button hole
for nm,c,ang in [('upper',np.array([44.3,13.1]),-12.7),('lower',np.array([35.7,-1.6]),-13.0)]:
    t=np.radians(ang); R=np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]); q=(VB[:,:2]-c)@R.T
    e=np.hypot(q[:,0]/10.0,q[:,1]/6.05)
    for lo,hi in [(1.0,1.15),(1.15,1.3),(1.3,1.45),(1.45,1.6)]:
        s=(e>lo)&(e<hi)&(VB[:,2]>5)
        print(f'  {nm} ring {lo:.2f}-{hi:.2f}: lowest z pct5 {np.percentile(VB[s,2],5):.2f} median {np.median(VB[s,2]):.2f}  outer H {Hat(H,*(c+[0,6.05*lo+1])):.2f}')
np.save('tip_post.npy',tipc); np.save('win_plane.npy',coef)
