import trimesh,numpy as np,time
from scipy import ndimage
from skimage import measure
t0=time.time()
RIM=2.9; T_TOP=2.4; T_SIDE=3.5; REB_H=2.25; REB_LIP=1.4; DRAFT=np.tan(np.radians(2.3)); res=0.25; x0,y0=-80,-55
A=trimesh.load('top_clean.stl',process=False);A.merge_vertices()
M=np.load('footprint.npy'); Hh,W=M.shape
V=A.vertices[A.vertices[:,2]>4.0]; N=A.vertex_normals[A.vertices[:,2]>4.0]
ij=((V[:,:2]-[x0,y0])/res).astype(int)
Hraw=np.full(M.shape,np.nan); o=np.argsort(V[:,2]); Hraw[ij[o,1],ij[o,0]]=V[o,2]
# plane snapping for upward planes
PL=np.load('planes.npy'); gx,gy=np.meshgrid(x0+(np.arange(W)+.5)*res,y0+(np.arange(Hh)+.5)*res)
Hc=Hraw.copy(); best=np.full(M.shape,9.)
for k,p in enumerate(PL):
    n=p[:3]; d=p[3]
    if n[2]<0.3: continue
    pts=np.load(f'pl_pts_{k}.npy'); q=((pts[:,:2]-[x0,y0])/res).astype(int)
    R=np.zeros(M.shape,bool); R[q[:,1],q[:,0]]=True; R=ndimage.binary_dilation(R,iterations=6)
    zp=-(n[0]*gx+n[1]*gy+d)/n[2]; err=np.abs(Hraw-zp)
    s=R&(err<0.35)&(err<best); Hc[s]=zp[s]; best[s]=err[s]
snapped=best<9; print('snapped fraction of footprint',round((snapped&M).sum()/M.sum(),3))
# fill gaps (window hole etc) inside footprint from nearest valid
valid=np.isfinite(Hc)
idx=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True)
Hf=Hc[idx[0],idx[1]]
# light smoothing only on non-snapped cells
Hs=ndimage.gaussian_filter(Hf,1.2); H=np.where(snapped,Hf,Hs)
# flatten the arm face around window A (scan shows chips/damage there): cells near the window
# that are within 1.5 mm of the window face plane are set exactly onto it
import shapely.geometry as sg, shapely
Wq=np.load('win_final.npy'); wa,wb,wc=np.load('win_plane.npy')
zone=shapely.contains_xy(sg.Polygon(Wq).buffer(3.0),gx,gy)
zpl=wa*gx+wb*gy+wc
fix=zone&(np.abs(H-zpl)<1.5)
H[fix]=zpl[fix]; print('window face cells flattened',int(fix.sum()))
H[~M]=RIM-5
# inner ceiling: ball erosion
r=int(np.ceil(T_TOP/res)); yy,xx=np.mgrid[-r:r+1,-r:r+1]*res; dd=np.hypot(xx,yy); fp=dd<=T_TOP
S=np.sqrt(np.clip(T_TOP**2-dd**2,0,None))
Hin=ndimage.grey_erosion(np.where(M,H,RIM-5),footprint=fp,structure=S)  # min(H - S)
sd=ndimage.distance_transform_edt(M)*res
np.save('H.npy',H); np.save('Hin.npy',Hin)
# field
zs=np.arange(RIM-0.5,28.6,res); print('grid',W,Hh,len(zs))
F=np.empty((len(zs),Hh,W),np.float32)
for i,z in enumerate(zs):
    fo=np.minimum(np.minimum(z-RIM,H-z),sd-DRAFT*(z-RIM)-0.0)
    fi=np.minimum(Hin-z,sd-T_SIDE-DRAFT*(z-RIM))   # inner cavity open at bottom
    F[i]=np.minimum(fo,-fi)
F=ndimage.gaussian_filter(F,0.6)+np.random.default_rng(3).normal(0,0.004,F.shape).astype(np.float32)
F=np.pad(F,1,constant_values=-1.0)
verts,faces,_,_=measure.marching_cubes(F,0.0123)
verts=verts-1
verts=np.c_[x0+(verts[:,2]+.5)*res, y0+(verts[:,1]+.5)*res, zs[0]+verts[:,0]*res]
m=trimesh.Trimesh(verts,faces[:,::-1],process=True)
print('mc faces',len(m.faces),'watertight',m.is_watertight,'vol',round(m.volume,1),'t',round(time.time()-t0,1))
if m.volume<0: m.invert()
import fast_simplification
v2,f2=fast_simplification.simplify(m.vertices,m.faces,target_reduction=1-150000/len(m.faces))
m2=trimesh.Trimesh(v2,f2,process=True); print('decimated',len(m2.faces),'watertight',m2.is_watertight,'vol',round(m2.volume,1))
m.export('body_full.stl'); m2.export('body.stl')
