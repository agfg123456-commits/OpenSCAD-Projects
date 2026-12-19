# Clean rebuild: every surface cell belongs to one fitted plane; creases come from plane intersections;
# side walls come from a straight-line outline fitted to the wall planes.
import trimesh,numpy as np,time,shapely,fast_simplification,pymeshfix
import shapely.geometry as sg
from scipy import ndimage
from skimage import measure
t0=time.time()
RIM=2.9; T_TOP=2.4; T_SIDE=3.5; DRAFT=np.tan(np.radians(2.3)); res=0.2; x0,y0=-80,-55
A=trimesh.load('top_clean.stl',process=False);A.merge_vertices()
V=A.vertices[A.vertices[:,2]>4.0]
W_,H_=int(195/res),int(100/res)
gx,gy=np.meshgrid(x0+(np.arange(W_)+.5)*res,y0+(np.arange(H_)+.5)*res)
ij=((V[:,:2]-[x0,y0])/res).astype(int)
Hraw=np.full((H_,W_),np.nan); o=np.argsort(V[:,2]); Hraw[ij[o,1],ij[o,0]]=V[o,2]
# ---- outline: pixel contour, snapped onto wall-plane traces
M0=np.zeros((H_,W_),bool); M0[ij[:,1],ij[:,0]]=True
M0=ndimage.binary_fill_holes(ndimage.binary_closing(M0,iterations=3)); lab,n=ndimage.label(M0); M0=lab==np.argmax(ndimage.sum(M0,lab,range(1,n+1)))+1
c=max(measure.find_contours(np.pad(M0,1).astype(float),0.5),key=len)-1
P=np.c_[x0+(c[:,1]+.5)*res,y0+(c[:,0]+.5)*res]
PL=np.load('planes.npy')
walls=[p for p in PL if p[2]<0.3]
tang=np.roll(P,-3,0)-np.roll(P,3,0); tang/=np.linalg.norm(tang,axis=1)[:,None]
best=np.full(len(P),9.0); Q=P.copy()
for p in walls:
    n=p[:3]; d=p[3]; n2=n[:2]/np.linalg.norm(n[:2]); off=(d+n[2]*RIM)/np.linalg.norm(n[:2])   # trace at rim: n2.x + off = 0
    dist=P@n2+off; para=np.abs(tang@np.array([-n2[1],n2[0]]))>0.985
    # keep to the plane's own stretch of wall
    cpt=p[4:6]; near=np.linalg.norm(P-cpt,axis=1)<np.sqrt(p[7])*1.2+8
    s=(np.abs(dist)<0.6)&para&near&(np.abs(dist)<best)
    Q[s]=P[s]-dist[s,None]*n2; best[s]=np.abs(dist[s])
print('outline points snapped to wall planes: %.0f%%'%(100*(best<9).mean()))
# light smoothing of the unsnapped (corner) parts only
sm=ndimage.uniform_filter1d(Q,9,axis=0,mode='wrap'); Q=np.where((best<9)[:,None],Q,sm)
poly=sg.Polygon(Q).buffer(0).simplify(0.03)
if poly.geom_type!='Polygon': poly=max(poly.geoms,key=lambda g:g.area)
sd=shapely.distance(shapely.points(gx.ravel(),gy.ravel()),poly.exterior).reshape(gx.shape)
inside=shapely.contains_xy(poly,gx,gy); sd=np.where(inside,sd,-sd); M=inside
np.save('outline_real_poly.npy',np.array(poly.exterior.coords))
print('outline done',round(time.time()-t0,1))
# ---- plane labels for the top surface
tops=[(k,p) for k,p in enumerate(PL) if p[2]>=0.3]
# merge near-coplanar planes (one real face split into several fits)
groups=[[k] for k,p in tops]; pts={k:np.load(f'pl_pts_{k}.npy') for k,p in tops}
def fit(P):
    c=P.mean(0); u,s,vt=np.linalg.svd(P-c,full_matrices=False); n=vt[2]*np.sign(vt[2][2]); return n,-n@c
changed=True
while changed:
    changed=False
    for a_ in range(len(groups)):
        for b_ in range(a_+1,len(groups)):
            Pa=np.vstack([pts[k] for k in groups[a_]]); Pb=np.vstack([pts[k] for k in groups[b_]])
            na,da=fit(Pa); nb_,db=fit(Pb)
            if na@nb_<np.cos(np.radians(3)): continue
            # must touch: some inliers within 3 mm in plan
            from scipy.spatial import cKDTree
            if cKDTree(Pa[:,:2]).query(Pb[::7,:2])[0].min()>3: continue
            Pab=np.vstack([Pa,Pb]); n,d=fit(Pab); r=np.abs(Pab@n+d)
            if np.percentile(r,95)<0.45:
                groups[a_]+=groups[b_]; del groups[b_]; changed=True; break
        if changed: break
merged=[]
for g in groups:
    P=np.vstack([pts[k] for k in g]); n,d=fit(P); merged.append((g,np.r_[n,d],P))
print('top planes',len(tops),'-> after merging',len(merged))
tops=[(i,m[1]) for i,m in enumerate(merged)]
inl={i:m[2] for i,m in enumerate(merged)}
Z=np.stack([-(p[0]*gx+p[1]*gy+p[3])/p[2] for k,p in tops])     # each plane evaluated everywhere
err=np.abs(Z-Hraw[None]); err[:,~np.isfinite(Hraw)]=9
# a plane may only claim cells near its own inliers
for i,(k,p) in enumerate(tops):
    pts_=inl[k]; q=((pts_[:,:2]-[x0,y0])/res).astype(int)
    R=np.zeros((H_,W_),bool); R[q[:,1],q[:,0]]=True; R=ndimage.binary_dilation(R,iterations=8)
    err[i,~R]=9
labl=np.argmin(err,0); ok=(np.min(err,0)<0.35)&M
# window and button surroundings: never trust the scan there (damage, rubber); take the nearest plane
Wq=np.load('win_final.npy'); zone=shapely.contains_xy(sg.Polygon(Wq).buffer(2.5),gx,gy)
for (cx,cy,L,Wd,ang) in [(44.3,13.1,20.0,12.1,-12.7),(35.7,-1.6,20.0,12.1,-13.0)]:
    a=np.radians(ang); u=(gx-cx)*np.cos(a)+(gy-cy)*np.sin(a); v=-(gx-cx)*np.sin(a)+(gy-cy)*np.cos(a)
    zone|=np.hypot(u/(L/2+1.5),v/(Wd/2+1.5))<1
ok&=~zone
# clean small islands: majority filter on labels
idx=ndimage.distance_transform_edt(~ok,return_distances=False,return_indices=True)
labl=labl[idx[0],idx[1]]
for _ in range(2):
    from scipy.stats import mode
    pass
H=np.take_along_axis(Z,labl[None],0)[0]
# the indicator arm is convex: its top is the lowest of its own planes everywhere on the arm
cent=np.array([inl[i][:, :2].mean(0) for i,_ in tops])
arm=[i for i,(k,p) in enumerate(tops) if cent[i][0]>64]
# a real outside face of the convex arm can't pass below the arm's flat top at the window centre
wc_=np.load('win_final.npy').mean(0)
zat=lambda p:-(p[0]*wc_[0]+p[1]*wc_[1]+p[3])/p[2]
top_i=max(arm,key=lambda i:tops[i][1][2])
arm=[i for i in arm if zat(tops[i][1])>=zat(tops[top_i][1])-0.3]
print('arm planes',arm,[np.round(tops[i][1][:3],2).tolist() for i in arm])
# the joint between arm and body is a straight line: fit it to the label boundary
A_=np.isin(labl,arm)&M; N_=M&~A_
bd=A_&ndimage.binary_dilation(N_,iterations=2)&(sd>2.0)
by,bx=np.where(bd); BP=np.c_[gx[by,bx],gy[by,bx]]
rng=np.random.default_rng(0); best=None
for _ in range(3000):
    p,q=BP[rng.choice(len(BP),2,replace=False)]
    if np.linalg.norm(q-p)<8: continue
    t=(q-p)/np.linalg.norm(q-p); nrm=np.array([-t[1],t[0]]); k=np.abs((BP-p)@nrm)<0.8
    if best is None or k.sum()>best[0]: best=(k.sum(),k)
Q_=BP[best[1]]; cq=Q_.mean(0); u_,s_,vt_=np.linalg.svd(Q_-cq); nrm=vt_[1]
side=(np.dstack([gx,gy])-cq)@nrm
if np.mean(side[A_])<0: side=-side
print('joint line through',cq.round(2),'direction',np.round(vt_[0],3),'inliers',best[0],'of',len(BP))
np.save('joint_line.npy',np.r_[cq,vt_[0]])
on_arm=(side>0)&M
H[on_arm]=np.min(Z[arm][:,on_arm],0)
# body side: cells that were labelled arm take the nearest body label
bodyok=N_&(side<=0)
idx2=ndimage.distance_transform_edt(~bodyok,return_distances=False,return_indices=True)
fixb=(side<=0)&M&A_
labl[fixb]=labl[idx2[0][fixb],idx2[1][fixb]]
H[fixb]=np.take_along_axis(Z,labl[None],0)[0][fixb]
# ---- straight creases: for adjacent label pairs, use min (convex) or max (concave) of the two planes
nb=int(2.0/res)
labs=np.unique(labl[M])
masks={l:(labl==l)&M for l in labs}
dil={l:ndimage.binary_dilation(masks[l],iterations=nb) for l in labs}
pairs=0
for i in labs:
    if i in arm: continue
    for j in labs:
        if j in arm: continue
        if j<=i: continue
        band_i=masks[i]&dil[j]; band_j=masks[j]&dil[i]
        if band_i.sum()<3 or band_j.sum()<3: continue
        ni=tops[i][1][:3]; nj=tops[j][1][:3]
        if abs(ni@nj)>0.995: continue          # parallel: a step, keep the label boundary
        zi,zj=Z[i],Z[j]
        convex=np.mean(zi[band_i]<zj[band_i])>0.5
        band=band_i|band_j
        band&=~on_arm
        H[band]=(np.minimum if convex else np.maximum)(H[band],np.where(band_i,zj,zi)[band])
        pairs+=1
print('crease pairs',pairs,'labels',len(labs),round(time.time()-t0,1))
H[~M]=RIM-5
np.save('H2.npy',H); np.save('labl.npy',labl); np.save('tops.npy',np.array([t[1] for t in tops])); np.save('Hraw.npy',Hraw)
r=int(np.ceil(T_TOP/res)); yy,xx=np.mgrid[-r:r+1,-r:r+1]*res; dd=np.hypot(xx,yy); fp=dd<=T_TOP
S=np.sqrt(np.clip(T_TOP**2-dd**2,0,None)); Hin=ndimage.grey_erosion(H,footprint=fp,structure=S)
zs=np.arange(RIM-0.4,28.6,res)
PZ=np.array([t[1] for t in tops])          # all top planes (n, d)
def snap(v,f,inner,tol=0.18):
    """Move vertices that lie on a known flat surface exactly onto it."""
    mtmp=trimesh.Trimesh(v,f,process=False); vn=mtmp.vertex_normals
    out=v.copy(); X,Y,Zv=v[:,0],v[:,1],v[:,2]
    # top surface and the underside of the skin: nearest plane (or its 2.4 mm offset) in height
    zp=-(PZ[:,0][:,None]*X+PZ[:,1][:,None]*Y+PZ[:,3][:,None])/PZ[:,2][:,None]          # (planes, verts)
    off=T_TOP/PZ[:,2][:,None]                                                          # vertical offset of the skin underside
    up=vn[:,2]>0.3; dn=vn[:,2]<-0.3
    for cand,sel in [(zp,up),(zp-off,dn if inner else np.zeros(len(v),bool))]:
        d=np.abs(cand-Zv); k=np.argmin(d,0); dm=d[k,np.arange(len(v))]
        ok=sel&(dm<tol); out[ok,2]=cand[k[ok],np.arange(len(v))[ok]]
    # rim face
    ok=(vn[:,2]<-0.9)&(np.abs(Zv-RIM)<tol); out[ok,2]=RIM
    # walls: exact distance from the outline (outer, and inner when hollow), with draft
    side=np.abs(vn[:,2])<0.3
    pts=shapely.points(X[side],Y[side]); ring=poly.exterior
    dist=shapely.distance(pts,ring); ins=shapely.contains_xy(poly,X[side],Y[side]); sdv=np.where(ins,dist,-dist)
    near=shapely.get_coordinates(shapely.shortest_line(pts,ring))[1::2]     # nearest boundary point
    dirv=np.c_[X[side],Y[side]]-near; dn_=np.linalg.norm(dirv,axis=1); dirv=dirv/np.where(dn_>1e-9,dn_,1)[:,None]
    dirv[~ins]*=-1                                                           # unit vector pointing inward
    zz=Zv[side]
    for target in ([DRAFT*(zz-RIM)]+([T_SIDE+DRAFT*(zz-RIM)] if inner else [])):
        ok=np.abs(sdv-target)<tol
        idx=np.where(side)[0][ok]
        out[idx,:2]+= (target[ok]-sdv[ok])[:,None]*dirv[ok]
    print('  snapped vertices: %.0f%%'%(100*np.mean(np.any(out!=v,1))))
    return out
def mc(inner):
    F=np.empty((len(zs),H_,W_),np.float32)
    for k,z in enumerate(zs):
        fo=np.minimum(np.minimum(z-RIM,H-z),sd-DRAFT*(z-RIM))
        F[k]=np.minimum(fo,-np.minimum(Hin-z,sd-T_SIDE-DRAFT*(z-RIM))) if inner else fo
    F=np.pad(F,1,constant_values=-1.0)
    v,f,_,_=measure.marching_cubes(F,0.0123); v=v-1
    v=np.c_[x0+(v[:,2]+.5)*res,y0+(v[:,1]+.5)*res,zs[0]+v[:,0]*res]
    v=snap(v,f[:,::-1],inner)
    target=250000 if inner else 150000
    v2,f2=fast_simplification.simplify(v,f[:,::-1],target_reduction=1-target/len(f))
    v2=snap(v2,f2,inner)   # once more after simplifying
    x=pymeshfix.MeshFix(v2,f2); x.repair(joincomp=False,remove_smallest_components=False)
    m=trimesh.Trimesh(x.points,x.faces,process=True)
    if m.volume<0: m.invert()
    return m
b=mc(True); print('body',len(b.faces),b.is_watertight,round(b.volume,1)); b.export('body_fixed.stl')
o=mc(False); print('outer',len(o.faces),o.is_watertight,round(o.volume,1)); o.export('outer_fixed.stl')
print('t',round(time.time()-t0,1))
