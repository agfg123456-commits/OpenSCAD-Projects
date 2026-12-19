import trimesh,numpy as np
from scipy import ndimage
A=trimesh.load('top_clean.stl',process=False); A.merge_vertices()
V=A.vertices; N=A.vertex_normals
keep=V[:,2]>4.0
rng=np.random.default_rng(0)
idx=np.where(keep)[0]; idx=rng.choice(idx,300000,replace=False)
P=V[idx]; Nn=N[idx]; alive=np.ones(len(P),bool)
dens=300000/A.area  # points per mm2 approx
planes=[]
for it in range(60):
    ai=np.where(alive)[0]
    if len(ai)<2000: break
    best=None
    for _ in range(600):
        s=ai[rng.integers(len(ai))]; n=Nn[s]; c=P[s]
        d=np.abs((P[ai]-c)@n); ang=Nn[ai]@n
        inl=(d<0.25)&(ang>np.cos(np.radians(10)))
        if best is None or inl.sum()>best[0]: best=(inl.sum(),n,c)
    cnt,n,c=best
    m=ai[(np.abs((P[ai]-c)@n)<0.25)&(Nn[ai]@n>np.cos(np.radians(10)))]
    # refit
    for _ in range(3):
        cc=P[m].mean(0); u,s,vt=np.linalg.svd(P[m]-cc,full_matrices=False); n=vt[2]*np.sign(vt[2]@Nn[m].mean(0))
        m=ai[(np.abs((P[ai]-cc)@n)<0.25)&(Nn[ai]@n>np.cos(np.radians(10)))]
    # largest spatially connected patch
    e1=np.cross(n,[0,0,1.0]); 
    if np.linalg.norm(e1)<1e-3: e1=np.array([1.,0,0])
    e1/=np.linalg.norm(e1); e2=np.cross(n,e1); uv=np.c_[(P[m]-cc)@e1,(P[m]-cc)@e2]
    g=0.6; ij=((uv-uv.min(0))/g).astype(int); G=np.zeros(ij.max(0)+1,bool); G[ij[:,0],ij[:,1]]=True
    G=ndimage.binary_closing(G,iterations=1); lab,k=ndimage.label(G)
    if k==0: alive[m]=False; continue
    sz=ndimage.sum(G,lab,range(1,k+1)); L=np.argmax(sz)+1; sel=lab[ij[:,0],ij[:,1]]==L; mm=m[sel]
    area=len(mm)/dens
    alive[mm]=False
    if area<12: 
        if area<3: break
        continue
    cc=P[mm].mean(0); u,s,vt=np.linalg.svd(P[mm]-cc,full_matrices=False); n=vt[2]*np.sign(vt[2]@Nn[mm].mean(0))
    rms=np.sqrt(np.mean(((P[mm]-cc)@n)**2))
    planes.append(np.r_[n,-n@cc,cc,area,rms]); np.save(f'pl_pts_{len(planes)-1}.npy',P[mm][::5])
    print(f'{len(planes)-1:2d} area {area:7.1f} rms {rms:.3f} n {np.round(n,3)} c {np.round(cc,1)}')
np.save('planes.npy',np.array(planes))
