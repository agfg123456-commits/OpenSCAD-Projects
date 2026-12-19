import trimesh, manifold3d as mf, numpy as np, sys
def tomf(m): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
def totm(M): g=M.to_mesh(); return trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts)
box=mf.Manifold.cube([120,140,50]).translate([20,-70,-10])
for src,dst,target in [('body_fixed.stl','body_slice.stl',60000),('outer_fixed.stl','outer_slice.stl',40000)]:
    m=trimesh.load(src); M=tomf(m); print(src,'manifold status',M.status())
    S=totm(M^box); print(' slice faces',len(S.faces),'watertight',S.is_watertight)
    import fast_simplification,pymeshfix
    if len(S.faces)>target:
        v,f=fast_simplification.simplify(S.vertices,S.faces,target_reduction=1-target/len(S.faces)); x=pymeshfix.MeshFix(v,f); x.repair(); S=trimesh.Trimesh(x.points,x.faces,process=True)
    print(' saved',dst,len(S.faces),'watertight',S.is_watertight); S.export(dst)
