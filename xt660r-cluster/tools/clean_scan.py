import sys,trimesh,numpy as np
p,tag,thr=sys.argv[1],sys.argv[2],float(sys.argv[3])
m=trimesh.load(p,process=False); m.merge_vertices()
V=m.vertices; rng=np.random.default_rng(0)
S=V[rng.choice(len(V),60000,replace=False)]
best=(0,None)
for _ in range(400):
    a,b,c=S[rng.choice(len(S),3,replace=False)]
    n=np.cross(b-a,c-a); l=np.linalg.norm(n)
    if l<1e-6: continue
    n/=l; d=-n@a
    cnt=(np.abs(S@n+d)<0.6).sum()
    if cnt>best[0]: best=(cnt,(n,d))
n,d=best[1]
# refine by least squares on inliers
inl=V[np.abs(V@n+d)<0.6]; c0=inl.mean(0); u,s,vt=np.linalg.svd(inl-c0,full_matrices=False); n=vt[2]; d=-n@c0
h=V@n+d
if np.median(h)<0: n,d,h=-n,-d,-h   # make cover side positive (most non-plane mass above)
print(tag,'plane inliers',len(inl),'frac',round(len(inl)/len(V),3))
print(' height pct',np.percentile(h,[1,5,25,50,75,95,99]).round(2))
keepv=h>thr
fm=keepv[m.faces].all(1)
sub=m.submesh([np.where(fm)[0]],append=True)
cc=sub.split(only_watertight=False)
cc=sorted(cc,key=lambda c:len(c.faces),reverse=True)
print(' comps',[len(c.faces) for c in cc[:6]])
part=cc[0]
# frame: z along plane normal, origin on plane
z=n; x=np.cross([0,0,1],z); 
if np.linalg.norm(x)<1e-3: x=np.cross([0,1,0],z)
x/=np.linalg.norm(x); y=np.cross(z,x)
T=np.eye(4); T[:3,:3]=np.vstack([x,y,z]); T[:3,3]=-T[:3,:3]@(-d*n)
part.apply_transform(T)
# rotate in plane to principal axes
xy=part.vertices[:,:2]; c=xy.mean(0); u,s,vt=np.linalg.svd(xy-c,full_matrices=False)
R=np.eye(4); R[:2,:2]=vt; R[:2,3]=-vt@c
part.apply_transform(R)
print(' extents',part.extents.round(2),'faces',len(part.faces))
part.export(f'{tag}_clean.stl')
