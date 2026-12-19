import trimesh,numpy as np
from scipy import ndimage
GA=np.load('winA.npy'); res=0.1; x0,y0=45,-25
occ=ndimage.binary_closing(np.isfinite(GA),iterations=4); hole=ndimage.binary_fill_holes(occ)&~occ
lab,n=ndimage.label(hole); sz=ndimage.sum(hole,lab,range(1,n+1)); hole=lab==(np.argmax(sz)+1)
edge=hole&~ndimage.binary_erosion(hole); ys,xs=np.where(edge); P=np.c_[xs*res+x0,ys*res+y0]
c=P.mean(0); ang=np.arctan2(P[:,1]-c[1],P[:,0]-c[0]); P=P[np.argsort(ang)]
# RANSAC-ish sequential line fitting: 4 dominant lines
rng=np.random.default_rng(0); rem=P.copy(); lines=[]
for k in range(4):
    best=None
    for _ in range(3000):
        a,b=rem[rng.choice(len(rem),2,replace=False)]
        if np.linalg.norm(b-a)<1.5: continue
        t=(b-a)/np.linalg.norm(b-a); nv=np.array([-t[1],t[0]]); d=np.abs((rem-a)@nv); inl=d<0.25
        if best is None or inl.sum()>best[0]: best=(inl.sum(),inl)
    Q=rem[best[1]]; m=Q.mean(0); u,s,vt=np.linalg.svd(Q-m); t=vt[0]; nv=vt[1]
    lines.append((m,t,nv,len(Q))); rem=rem[~best[1]]
    print(f'line {k}: n={len(Q)} angle={np.degrees(np.arctan2(t[1],t[0]))%180:6.1f} span along={np.ptp((Q-m)@t):5.1f}mm resid={np.std((Q-m)@nv):.3f}')
# intersections, order by angle around centre
def inter(L1,L2):
    (p,t1,_,_),(q,t2,_,_)=L1,L2; M=np.c_[t1,-t2]
    if abs(np.linalg.det(M))<1e-6: return None
    s=np.linalg.solve(M,q-p); return p+s[0]*t1
pts=[]
for i in range(4):
    for j in range(i+1,4):
        X=inter(lines[i],lines[j])
        if X is not None and np.all(np.abs(X-c)<40): pts.append((i,j,X))
for i,j,X in pts: print('corner',i,j,X.round(2))
tipP=P[P[:,0]>95.0]; m=tipP.mean(0); u,s,vt=np.linalg.svd(tipP-m); tip=(m,vt[0],vt[1],len(tipP))
print('tip pts',len(tipP),'angle',np.degrees(np.arctan2(vt[0][1],vt[0][0]))%180,'x range',tipP[:,0].min().round(2),tipP[:,0].max().round(2),'y range',tipP[:,1].min().round(2),tipP[:,1].max().round(2))
C=[inter(lines[0],lines[2]),inter(lines[1],lines[2]),inter(lines[1],tip),inter(lines[0],tip)]
C=np.array(C); print('quad corners BL,TL,TR,BR',C.round(2).tolist())
print('edges left,top,tip,bottom',[round(float(np.linalg.norm(C[i]-C[(i+1)%4])),2) for i in range(4)])
import shapely.geometry as sg; print('area',round(sg.Polygon(C).area,1),'vs hole',round(hole.sum()*res*res,1))
np.save('win_quad.npy',C)
