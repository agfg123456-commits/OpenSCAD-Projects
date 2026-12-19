import trimesh,numpy as np
from scipy.spatial import cKDTree
from scipy import ndimage
A=trimesh.load('top_ref.stl',process=False); B=trimesh.load('bot_ref.stl',process=False)
A.merge_vertices();B.merge_vertices()
def wallstart(m):
    V=m.vertices;n=m.vertex_normals; s=np.abs(n[:,2])<0.3
    h,e=np.histogram(V[s,2],bins=np.arange(0,30,0.5)); 
    k=np.argmax(h>0.3*np.median(h[h>0])); return e[k]
za=wallstart(A); zb=wallstart(B); print('wall start A',za,'B',zb)
F=np.diag([1.,-1,-1]); B.apply_transform(np.r_[np.c_[F,[0,0,0]],[[0,0,0,1]]])
res=0.25
def outline(m):
    V=m.vertices; mn=V.min(0)-3
    x=((V[:,0]-mn[0])/res).astype(int); y=((V[:,1]-mn[1])/res).astype(int)
    occ=np.zeros((y.max()+30,x.max()+30),bool); occ[y,x]=True
    occ=ndimage.binary_closing(occ,iterations=8); occ=ndimage.binary_fill_holes(occ)
    edge=occ&~ndimage.binary_erosion(occ)
    ys,xs=np.where(edge); return np.c_[xs*res+mn[0],ys*res+mn[1]]
OA=outline(A); OB=outline(B); tree=cKDTree(OA)
best=None
for ang in range(0,360,5):
    a=np.radians(ang); R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]); t=OA.mean(0)-(OB@R.T).mean(0)
    for it in range(40):
        Q=OB@R.T+t; d,j=tree.query(Q); k=d<np.percentile(d,90); X,Y=Q[k],OA[j[k]]
        cx,cy=X.mean(0),Y.mean(0); U,S,Vt=np.linalg.svd((X-cx).T@(Y-cy)); D=np.diag([1,np.sign(np.linalg.det(Vt.T@U.T))])
        dR=Vt.T@D@U.T; R=dR@R; t=dR@(t-cx)+cy
    d,_=tree.query(OB@R.T+t); s=np.median(d)
    if best is None or s<best[0]: best=(s,np.percentile(d,90),ang,R,t)
s,p90,ang,R,t=best; print('2D outline fit median',round(s,3),'p90',round(p90,3),'start ang',ang,'final ang',round(np.degrees(np.arctan2(R[1,0],R[0,0])),2))
# z: A top face height and B top face (after flip) must coincide: use cover height from wall starts
zA_top=np.percentile(A.vertices[A.vertex_normals[:,2]>0.97,2],99)
Bz=B.vertices[:,2]; zB_top=np.percentile(Bz[B.vertex_normals[:,2]<-0.97*-1] if False else Bz,99)
# B before flip: top face rested at zb on turntable -> after flip at -zb
dz=zA_top-(-zb)
T=np.eye(4); T[:2,:2]=R; T[:2,3]=t; T[2,3]=dz
B.apply_transform(T); B.export('bot_aligned3.stl'); np.save('B_T3.npy',T)
print('A top',round(zA_top,2),'dz',round(dz,2),'B z range',B.bounds[:,2].round(2),'A z',A.bounds[:,2].round(2))
