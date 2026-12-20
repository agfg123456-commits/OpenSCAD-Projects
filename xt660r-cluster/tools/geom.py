"""Build clean cover geometry for OpenSCAD.
Outputs (real orientation, arm to -X) into the repo:
  meshes/roof_outer.stl, meshes/roof_inner.stl   closed height-field solids; every flat area is exactly planar
  meshes/roof_outer_slice.stl, meshes/roof_inner_slice.stl   the same, cut to the test-slice area
  cover_geometry.scad   outline draft prisms, arm top outline, window frame, joint line
"""
import numpy as np, trimesh, shapely, shapely.geometry as sg, fast_simplification, pymeshfix, os, time
from scipy import ndimage
t0=time.time()
REPO='/home/user/OpenSCAD-Projects/xt660r-cluster'
RIM=2.9; T_TOP=2.4; T_SIDE=3.5; DRAFT=np.tan(np.radians(2.3)); res=0.2; x0,y0=-80,-55
labl=np.load('labl.npy'); tops=np.load('tops.npy'); Hraw=np.load('Hraw.npy')
H_,W_=labl.shape
gx,gy=np.meshgrid(x0+(np.arange(W_)+.5)*res,y0+(np.arange(H_)+.5)*res)
poly=sg.Polygon(np.load('outline_real_poly.npy'))          # scan frame outline (straight runs)
M=shapely.contains_xy(poly.buffer(1.5),gx,gy)
# labels everywhere (nearest inside the footprint) so the roof extends past the walls
inside=shapely.contains_xy(poly,gx,gy)
idx=ndimage.distance_transform_edt(~inside,return_distances=False,return_indices=True)
L=labl[idx[0],idx[1]]
jl=np.load('joint_line.npy'); jc=jl[:2]; jt=jl[2:]; jn=np.array([-jt[1],jt[0]])
def find(n): return int(np.argmin([np.linalg.norm(p[:3]-n) for p in tops]))
arm=[find([0.01,-0.01,1.0]),find([-0.11,-0.61,0.78]),find([0.31,0.55,0.78]),find([0.58,-0.34,0.74])]
top_i=arm[0]
side=(np.dstack([gx,gy])-jc)@jn
armside=np.mean(side[np.isin(labl,arm)&inside])>0
on_arm=(side>0) if armside else (side<0)
# scan cells on the body side that were matched to an arm panel belong to the body: give them the
# nearest body panel (otherwise the arm's steep bevel planes cap the body and cut a dip at the walls)
_bad=(~on_arm)&np.isin(L,arm)
_ok=(~on_arm)&~np.isin(L,arm)
_idx=ndimage.distance_transform_edt(~_ok,return_distances=False,return_indices=True)
L=L.copy(); L[_bad]=L[_idx[0][_bad],_idx[1][_bad]]
print('body-side cells re-labelled from arm panels:',int(_bad.sum()))
# planes of the stretch between the arm joint and the buttons (scan-frame normals)
i_top=find([-0.01,-0.00,1.00]); i_plat=find([0.02,-0.02,1.00])
def avg(ids):
    w=np.array([np.sum((labl==i)&inside) for i in ids],float); P=np.array([tops[i] for i in ids])
    q=(P*w[:,None]).sum(0)/w.sum(); return q/np.linalg.norm(q[:3])
st_ids=[find([0.48,-0.33,0.81]),find([0.49,-0.35,0.80])]; ge_ids=[find([0.30,-0.22,0.93]),find([0.25,-0.22,0.94])]
steep=avg(st_ids); gentle=avg(ge_ids)
i_b17=find([0.28,0.56,0.78]); i_b6=find([0.45,-0.41,0.79])
zone_labels=[i_plat]+st_ids+ge_ids
print('joint stretch: plateau',i_plat,'steep',np.round(steep[:3],3),'gentle',np.round(gentle[:3],3),'labels',zone_labels)
ARM,ZONE,ZTOP=1000,1001,1002
PAIRS={}; GROUPS={}
# edge bevels: sloped panels whose cells reach the outline
_edge_band=inside&~ndimage.binary_erosion(inside,iterations=int(1.5/res))
EDGE=set(int(l) for l in np.unique(labl[_edge_band]) if l>=0 and tops[l][2]<0.95 and l not in arm)
print('edge bevels',sorted(EDGE))
def surface(offset):
    """Roof height. Groups: the arm (lowest of its planes), the joint stretch (flat strip -> gentle ramp ->
    steep ramp -> top face), and every other panel on its own plane; straight creases between groups."""
    zp=lambda p:-(p[0]*gx+p[1]*gy+p[3]+offset)/p[2]
    Z=np.stack([zp(p) for p in tops])
    G_=L.copy(); zm=np.isin(L,zone_labels)
    near=ndimage.binary_dilation(np.isin(L,[i_plat]+st_ids+ge_ids),iterations=int(10/res))
    G_[L==i_top]=ZTOP                        # main top face: capped by the ramps and the bottom-left bevel where they meet it
    G_[zm]=ZONE; G_[on_arm]=ARM
    S={int(l):Z[l] for l in np.unique(L)}
    S[ARM]=np.min(Z[arm],0)
    ramps=np.maximum.reduce([Z[i_plat],zp(gentle),zp(steep)])
    S[ZONE]=np.minimum(Z[i_top],ramps)
    S[ZTOP]=np.minimum(Z[i_top],ramps)
    keys=[int(k) for k in np.unique(G_)]
    Hs=np.zeros(L.shape)
    for k in keys: Hs[G_==k]=S[k][G_==k]
    nb=int(4.0/res); mk={k:(G_==k) for k in keys}; dl={k:ndimage.binary_dilation(mk[k],iterations=nb) for k in keys}
    dl[ZONE]=ndimage.binary_dilation(mk[ZONE],iterations=int(6.0/res))      # the joint corner reaches further
    if ZONE in mk:
        for k in keys:
            if k!=ZONE and k!=ARM: dl[k]=dl[k]|(ndimage.binary_dilation(mk[k],iterations=int(6.0/res))&mk[ZONE])
    for a_ in keys:
        if a_==ARM: continue
        for b_ in keys:
            if b_==ARM or b_<=a_: continue
            bi=mk[a_]&dl[b_]; bj=mk[b_]&dl[a_]
            if bi.sum()<3 or bj.sum()<3: continue
            if a_<1000 and b_<1000 and abs(tops[a_][:3]@tops[b_][:3])>0.995:
                PAIRS[(a_,b_)]='step'; continue
            convex=np.mean(S[a_][bi]<S[b_][bi])>0.5; band=bi|bj
            # an edge bevel always meets the panel inside it at a ridge
            ea,eb=a_ in EDGE,b_ in EDGE
            if ea!=eb: convex=True
            # the bottom-left bevel does not cut into the joint stretch (scan: smooth strip -> ramp)
            if {a_,b_}=={i_b6,ZONE}: convex=False
            PAIRS[(a_,b_)]='convex' if convex else 'concave'
            Hs[band]=(np.minimum if convex else np.maximum)(Hs[band],np.where(bi,S[b_],S[a_])[band])
    GROUPS['G']=G_; GROUPS['keys']=keys
    return Hs
Hout=surface(0.0); Hin=surface(T_TOP)
print('surfaces',round(time.time()-t0,1))
# ---------------- exact top surface as solid geometry (no grid, no simplification)
import manifold3d as mf
from skimage import measure as _measure
BIG=mf.Manifold.cube([260,160,60]).translate([-90,-70,-10])
WORLD=sg.box(-90,-70,170,90)
def below(p,offset):   # everything under plane p moved in by offset
    n=np.array(p[:3]); return BIG.trim_by_plane((-n).tolist(),float(p[3]+offset))
def formula(k,offset):
    if k==ARM:
        out=None
        for i in arm: out=below(tops[i],offset) if out is None else out^below(tops[i],offset)
        return out
    if k in (ZONE,ZTOP):
        ramps=below(tops[i_plat],offset)+below(gentle,offset)+below(steep,offset)
        return below(tops[i_top],offset)^ramps
    return below(tops[k],offset)
def mask_polys(mask,simplify=0.15):
    """Plan-view polygon (with holes) of a cell mask, scan frame. OpenCV contour tracing keeps holes."""
    import cv2
    m8=np.pad(mask,1).astype(np.uint8)
    cs,hier=cv2.findContours(m8,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    if hier is None: return None
    hier=hier[0]; polys=[]
    def xy(c):
        c=c[:,0,:].astype(float)-1; return np.c_[x0+(c[:,0]+.5)*res,y0+(c[:,1]+.5)*res]
    for k,c in enumerate(cs):
        if hier[k][3]!=-1 or len(c)<3: continue          # outer contours only
        holes=[]; ch=hier[k][2]
        while ch!=-1:
            if len(cs[ch])>=3: holes.append(xy(cs[ch]))
            ch=hier[ch][0]
        g=sg.Polygon(xy(c),[h for h in holes]).buffer(0)
        if g.area>0.5: polys.append(g)
    if not polys: return None
    from shapely.ops import unary_union
    return unary_union(polys).simplify(simplify)
def to_cs(geom):
    rings=[]
    for g in getattr(geom,'geoms',[geom]):
        if g.is_empty or g.area<1e-3: continue
        g=sg.polygon.orient(g,1.0)
        rings.append(np.array(g.exterior.coords)[:-1].tolist())
        for h in g.interiors: rings.append(np.array(h.coords)[:-1].tolist())   # orient() already makes holes clockwise
    return mf.CrossSection(rings) if rings else None   # outer rings CCW, holes CW (Positive fill)
def build_roof(offset,margin=3.0):
    G_=GROUPS['G']; keys=GROUPS['keys']
    region={k:mask_polys((G_==k)&M) for k in keys}
    lower_step={k:[] for k in keys}
    for (a_,b_),kind in PAIRS.items():
        if kind=='step':
            za=np.nanmean(Hout[(G_==a_)&M]); zb=np.nanmean(Hout[(G_==b_)&M])
            lo,hi=(a_,b_) if za<zb else (b_,a_); lower_step[hi].append(lo)
    # arm and joint stretch meet at a step too (the slot hides it)
    lower_step[ZONE].append(ARM) if ARM in keys else None
    roof=None
    for k in keys:
        if region[k] is None: continue
        sol=formula(k,offset)
        for (a_,b_),kind in PAIRS.items():
            if kind=='convex' and k in (a_,b_):
                other=b_ if k==a_ else a_
                if region[other] is None: continue
                # the neighbour's plane only caps this panel near their shared edge
                near=region[other].buffer(margin+1.5,join_style=2)
                far=to_cs(WORLD.difference(near))
                cap=formula(other,offset)
                if far is not None: cap=cap+mf.Manifold.extrude(far,60).translate([0,0,-10])
                sol=sol^cap
        reg=region[k].buffer(margin,join_style=2)
        for lo in lower_step[k]:
            if region[lo] is not None: reg=reg.difference(region[lo])
        if k==ARM:  reg=reg.intersection(sg.Polygon(np.r_[[jc+jt*300+jn*(300 if armside else -300)],[jc-jt*300+jn*(300 if armside else -300)],[jc-jt*300],[jc+jt*300]]))
        if k!=ARM: reg=reg.difference(sg.Polygon(np.r_[[jc+jt*300+jn*(300 if armside else -300)],[jc-jt*300+jn*(300 if armside else -300)],[jc-jt*300],[jc+jt*300]]))
        c=to_cs(reg)
        if c is None: continue
        piece=sol^mf.Manifold.extrude(c,60).translate([0,0,-10])
        roof=piece if roof is None else roof+piece
    return roof
# ---------------- data for OpenSCAD (real frame: x -> -x)
def mirror_pts(P): P=np.array(P,float).copy(); P[:,0]*=-1; return P
def draft_prism(P2,z0,z1):
    P2=np.array(P2); n=len(P2)
    # inward miter vectors (polygon CCW in the real frame)
    e_prev=P2-np.roll(P2,1,0); e_next=np.roll(P2,-1,0)-P2
    nrm=lambda e:np.c_[-e[:,1],e[:,0]]/np.linalg.norm(e,axis=1)[:,None]
    n1,n2=nrm(e_prev),nrm(e_next); bis=n1+n2; bis/=np.linalg.norm(bis,axis=1)[:,None]
    cosh=np.clip((bis*n1).sum(1),0.3,1); mit=bis/cosh[:,None]
    top=P2+mit*DRAFT*(z1-RIM); bot=P2+mit*DRAFT*(z0-RIM)
    pts=np.r_[np.c_[bot,np.full(n,z0)],np.c_[top,np.full(n,z1)]]
    # OpenSCAD wants each face clockwise when seen from outside
    faces=[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,n+i,n+(i+1)%n,(i+1)%n] for i in range(n)]
    return pts,faces
Pout=sg.polygon.orient(sg.Polygon(mirror_pts(np.array(poly.exterior.coords)[:-1])).buffer(0),1.0)
# remove the saw-tooth left by pixel tracing (anything under ~0.6 mm): close then open, then thin the points.
# Without this the draft step pushes zig-zag corners far inward and notches the walls.
Pout=Pout.buffer(0.6,join_style=1).buffer(-1.2,join_style=1).buffer(0.6,join_style=1).simplify(0.02)
Pout=sg.polygon.orient(Pout,1.0)
_q=np.array(Pout.exterior.coords)[:-1]; _e1=_q-np.roll(_q,1,0); _e2=np.roll(_q,-1,0)-_q
_turn=np.degrees(np.abs(np.arctan2(_e1[:,0]*_e2[:,1]-_e1[:,1]*_e2[:,0],(_e1*_e2).sum(1))))
print('outline corners',len(_q),'sharpest turn %.0f deg'%_turn.max())
Pin=sg.polygon.orient(Pout.buffer(-T_SIDE,join_style=2).simplify(0.02),1.0)
po,fo=draft_prism(np.array(Pout.exterior.coords)[:-1],RIM,32)
pi,fi=draft_prism(np.array(Pin.exterior.coords)[:-1],RIM-1,32)
# window plane = arm top plane (mirrored)
p=tops[top_i].copy(); n=np.array([-p[0],p[1],p[2]]); d=p[3]
C=np.load('arm_top_poly.npy'); C=mirror_pts(C)
cx,cy=C.mean(0); O=np.array([cx,cy,-(n[0]*cx+n[1]*cy+d)/n[2]])
e1=np.array([1.0,0,0])-n[0]*n; e1/=np.linalg.norm(e1); e2=np.cross(n,e1)
P3=np.c_[C,-(n[0]*C[:,0]+n[1]*C[:,1]+d)/n[2]]; loc=np.c_[(P3-O)@e1,(P3-O)@e2]
ploc=sg.polygon.orient(sg.Polygon(loc),1.0); loc=np.array(ploc.exterior.coords)[:-1]
Mw=np.eye(4); Mw[:3,0]=e1; Mw[:3,1]=e2; Mw[:3,2]=n; Mw[:3,3]=O
jc_r=np.array([-jc[0],jc[1]]); jt_r=np.array([-jt[0],jt[1]])
armtop_at_joint=-(n[0]*jc_r[0]+n[1]*jc_r[1]+d)/n[2]
f=lambda v:'['+', '.join(f'{x:.4f}' for x in v)+']'
with open(f'{REPO}/cover_geometry.scad','w') as fh:
    fh.write('// Generated by tools/geom.py from the cover scans. Do not edit by hand.\n')
    fh.write('// Frame, seen from the front: the indicator arm points to -X (left), Z up, table at Z = 0.\n\n')
    for nm,pts,faces in [('outline_prism',po,fo),('inner_prism',pi,fi)]:
        fh.write(f'{nm}_points = ['+', '.join(f(q) for q in pts)+'];\n')
        fh.write(f'{nm}_faces = ['+', '.join('['+', '.join(map(str,q))+']' for q in faces)+'];\n')
    fh.write('cover_outline = ['+', '.join(f(q) for q in np.array(Pout.exterior.coords)[:-1])+'];\n\n')
    fh.write('// Arm top (the flat face around window A), in the window frame (u, v)\n')
    fh.write('arm_top_poly = ['+', '.join(f(q) for q in loc)+'];\n')
    fh.write('win_a_frame = ['+', '.join(f(r) for r in Mw)+'];\n\n')
    fh.write('// Joint between the arm and the body: a point on it, its direction, and the arm-top height there\n')
    # which side of the joint (in the slab's local +Y = left of joint_dir) the arm is on, and the body-side height
    nl=np.array([-jt_r[1],jt_r[0]]); ac=C.mean(0)   # centre of the arm top (real frame)
    arm_sign=1 if (ac-jc_r)@nl>0 else -1
    pb=jc_r-nl*arm_sign*2.0; ii,jj=int((pb[1]-y0)/res),int((-pb[0]-x0)/res)
    fh.write(f'joint_point = {f(jc_r)};\njoint_dir = {f(jt_r)};\njoint_arm_top_z = {armtop_at_joint:.3f};\n')
    fh.write(f'// +1: the arm is to the left of joint_dir. Height of the body-side strip next to the slot.\njoint_arm_side = {arm_sign};\njoint_body_top_z = {Hout[ii,jj]:.3f};\n')
print('data written',round(time.time()-t0,1))

# ---------------- finished body solids (real frame)
def to_mf(m): return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,np.float32),tri_verts=np.asarray(m.faces,np.uint32)))
def from_mf(M_):
    g=M_.to_mesh(); return trimesh.Trimesh(g.vert_properties[:,:3],g.tri_verts,process=True)
def prism_mesh(pts,faces):
    """Closed prism from [bottom ring, top ring, side quads]; bottom vertex i pairs with top vertex i+n.
    The rings are concave, so they are ear-clipped, not fanned."""
    from trimesh.creation import triangulate_polygon
    bot=list(faces[0]); n=len(bot); ring=np.asarray(pts)[bot][:,:2]
    v2,f2=triangulate_polygon(sg.Polygon(ring),engine='earcut')
    lut={tuple(np.round(q,6)):i for i,q in enumerate(ring)}
    tri_b=[[bot[lut[tuple(np.round(v2[a],6))]] for a in t] for t in f2]
    tri_t=[[a+n for a in t][::-1] for t in tri_b]
    sides=[[q[0],q[k],q[k+1]] for q in faces[2:] for k in range(1,len(q)-1)]
    m=trimesh.Trimesh(pts,np.array(tri_b+tri_t+sides),process=True)
    if not m.is_winding_consistent: m.fix_normals()
    if m.volume<0: m.invert()
    return m
PO=to_mf(prism_mesh(po,fo)); PI=to_mf(prism_mesh(pi,fi))
roofO=build_roof(0.0).mirror([1,0,0]); roofI=build_roof(T_TOP).mirror([1,0,0])
print('roofs built',round(time.time()-t0,1))
SL=mf.Manifold.cube([140,200,80]).translate([-18-140,-100,-20])
for tag,clip in [('',None),('_slice',SL)]:
    outer=roofO^PO; inner=roofI^PI
    if clip is not None: outer=outer^clip; inner=inner^clip
    body=outer-inner
    for nm,Mx in [('cover_outer',outer),('cover_body',body)]:
        t=from_mf(Mx); t.export(f'{REPO}/meshes/{nm}{tag}.stl')
        print(nm+tag,len(t.faces),'watertight',t.is_watertight,'vol',round(t.volume,1))
