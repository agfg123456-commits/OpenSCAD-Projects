import numpy as np, trimesh, fast_simplification, pymeshfix
from scipy import ndimage
from skimage import measure
RIM=2.9; DRAFT=np.tan(np.radians(2.3)); res=0.25; x0,y0=-80,-55
H=np.load('H.npy'); sd=ndimage.distance_transform_edt(np.load('footprint.npy'))*res
zs=np.arange(RIM-0.5,28.6,res)
F=np.empty((len(zs),)+H.shape,np.float32)
for i,z in enumerate(zs): F[i]=np.minimum(np.minimum(z-RIM,H-z),sd-DRAFT*(z-RIM))
F=ndimage.gaussian_filter(F,0.6); F=np.pad(F,1,constant_values=-1.0)
v,f,_,_=measure.marching_cubes(F,0.0123); v=v-1
v=np.c_[x0+(v[:,2]+.5)*res,y0+(v[:,1]+.5)*res,zs[0]+v[:,0]*res]
v2,f2=fast_simplification.simplify(v,f[:,::-1],target_reduction=1-100000/len(f))
mf=pymeshfix.MeshFix(v2,f2); mf.repair(); m=trimesh.Trimesh(mf.points,mf.faces,process=True)
if m.volume<0: m.invert()
print('outer solid faces',len(m.faces),'watertight',m.is_watertight,'vol',round(m.volume,1)); m.export('outer_fixed.stl')
