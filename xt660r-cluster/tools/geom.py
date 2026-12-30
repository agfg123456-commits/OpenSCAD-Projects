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
# The arm's end (its sloped end face, the end wall and the window's narrow end) sits TIP_IN mm further in than
# the scan put it: the user's test print stood ~1 mm proud of the bottom half there, and the inside scan agrees.
TIP_IN=1.0
i_tip=arm[3]; _nt=tops[i_tip][:3]; TIP_OUT=np.r_[_nt[:2]/np.linalg.norm(_nt[:2])]     # scan frame, outward
tops=tops.copy(); tops[i_tip][3]+=TIP_IN*np.linalg.norm(_nt[:2])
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
# ---- right side (LCD / logo / key): those features are rebuilt as exact solids further down, so their cells take
# the label of what surrounds them (the top face), and the remaining labels on that side are calmed down
# (blurred per label, then the strongest wins) so the panel edges come out straight instead of spiky.
LCD_FLOOR,LCD_BEVELS=1,[12,9,8,7]          # floor (old lens) and the left/right/top/bottom frame faces
LOGO_FLOOR=14; KEY_FLOOR,KEY_SLOPES=20,[22,25]
FEATURE=[LCD_FLOOR]+LCD_BEVELS+[LOGO_FLOOR,KEY_FLOOR]+KEY_SLOPES+[30]+[27]   # 27: patchy top-of-wall strip along the top edge
RIGHT=(-gx)>-20.0                          # real-frame x > -20: well clear of the test slice
_f=np.isin(L,FEATURE)&RIGHT
_ok2=(~np.isin(L,FEATURE))&(L>=0)
_idx2=ndimage.distance_transform_edt(~_ok2,return_distances=False,return_indices=True)
L[_f]=L[_idx2[0][_f],_idx2[1][_f]]
_labs=[l for l in np.unique(L[RIGHT]) if l>=0]
_score=np.stack([ndimage.gaussian_filter((L==l).astype(float),5) for l in _labs])
_best=np.array(_labs)[np.argmax(_score,0)]
_fix=RIGHT&(L>=0)&np.isfinite(Hraw)
L[_fix]=_best[_fix]
print('right side: feature cells filled',int(_f.sum()),'| labels calmed on',int(_fix.sum()),'cells')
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
# ---- the stretch between the arm joint and the buttons is a smooth curved rise, not flat panels:
# fit a smooth surface to the scan there (fill under the rubber buttons, smooth, clamp strip..top)
_zone0=np.isin(L,zone_labels)
_near=ndimage.binary_dilation(_zone0,iterations=int(15/res))
ZCELLS=(_zone0|(np.isin(L,[i_b6])&_near&(gx>24)))&~on_arm
_hole=np.zeros(L.shape,bool)
for (bx,by,bL,bW,bang) in [(44.73,12.71,18.93,9.14,-10.8),(35.39,-1.74,18.93,9.14,-12.7)]:   # scan frame
    _a=np.radians(bang); _u=(gx-bx)*np.cos(_a)+(gy-by)*np.sin(_a); _v=-(gx-bx)*np.sin(_a)+(gy-by)*np.cos(_a)
    _hole|=np.hypot(_u/(bL/2+1.0),_v/(bW/2+1.0))<1
_zt=-(tops[i_top][0]*gx+tops[i_top][1]*gy+tops[i_top][3])/tops[i_top][2]
_zp=-(tops[i_plat][0]*gx+tops[i_plat][1]*gy+tops[i_plat][3])/tops[i_plat][2]
# fit a clean polynomial surface to the ramp part of the scan only (no holes, slot, strip or top face)
_dj=np.abs((np.dstack([gx,gy])-jc)@jn)
_fit=(np.isfinite(Hraw)&~_hole&ZCELLS&(Hraw>_zp+0.3)&(Hraw<_zt-0.3)&(_dj>2.5))
# guide points: on the flat strip the surface must stay below the strip, on the top face above it
_strip=ZCELLS&(L==i_plat)&(_dj>2.5)&~_hole&np.isfinite(Hraw)&(np.abs(Hraw-_zp)<0.25)
_topc=(L==i_top)&ndimage.binary_dilation(ZCELLS,iterations=int(10/res))&~ZCELLS&~_hole&np.isfinite(Hraw)&(np.abs(Hraw-_zt)<0.25)
_ss=np.where(_strip.ravel())[0][::3]; _tt=np.where(_topc.ravel())[0][::5]
_X=np.r_[gx[_fit],gx.ravel()[_ss],gx.ravel()[_tt]]; _Y=np.r_[gy[_fit],gy.ravel()[_ss],gy.ravel()[_tt]]
_Zf=np.r_[Hraw[_fit],_zp.ravel()[_ss]-1.0,_zt.ravel()[_tt]+1.0]
_cx,_cy=gx[_fit].mean(),gy[_fit].mean()
print('guide points: strip',len(_ss),'top',len(_tt))
def _basis(X,Y):
    u,v=X-_cx,Y-_cy
    return np.stack([np.ones_like(u),u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3],-1)
_coef=np.linalg.lstsq(_basis(_X,_Y),_Zf,rcond=None)[0]
for _ in range(2):   # drop outliers (glue, rubber edges) and refit
    _r=_basis(_X,_Y)@_coef-_Zf; _k=np.abs(_r)<3*np.median(np.abs(_r))+0.05
    _coef=np.linalg.lstsq(_basis(_X[_k],_Y[_k]),_Zf[_k],rcond=None)[0]
_nr=_fit.sum(); _r=(_basis(_X,_Y)@_coef-_Zf)[:_nr]
print('joint stretch fit: %d ramp cells, residual median %.2f mm, 90%% %.2f mm'%(_nr,np.median(np.abs(_r)),np.percentile(np.abs(_r),90)))
SMOOTH=_basis(gx,gy)@_coef
# never below the flat strip; near the top face keep rising (continuously) so min(top, smooth) meets on one clean crease
# rounded, not creased, where the rise leaves the strip: the scan sits ~0.35 mm above the strip right at the
# crossing and blends in over ~2-3 mm. Polynomial smooth-max with radius K_BLEND (mm of height).
K_BLEND=1.0
_h=np.clip(0.5+0.5*(SMOOTH-_zp)/K_BLEND,0,1); SMOOTH=SMOOTH*_h+_zp*(1-_h)+K_BLEND*_h*(1-_h)
SMOOTH_BASE=SMOOTH.copy()
def smooth_at(offset):
    """The smooth surface moved in by `offset` (skin thickness). The moving-in is done on the gentle base surface
    first and the steep run-up past the top face is added afterwards, so the inside has no spikes where the
    run-up is steep."""
    B=SMOOTH_BASE
    if offset:
        gy_,gx_=np.gradient(B,res); B=B-offset*np.sqrt(1+gx_**2+gy_**2)
    zt_o=_zt-offset/abs(tops[i_top][2])
    return B+3.0*np.maximum(0,B-(zt_o-0.6))
SMOOTH=smooth_at(0.0)
ZBOX=ndimage.binary_dilation(ZCELLS,iterations=int(8/res))
print('joint stretch: smooth surface over %d cells'%ZCELLS.sum())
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
    G_=L.copy(); zm=ZCELLS
    near=ndimage.binary_dilation(np.isin(L,[i_plat]+st_ids+ge_ids),iterations=int(10/res))
    G_[L==i_top]=ZTOP                        # main top face: capped by the ramps and the bottom-left bevel where they meet it
    G_[zm]=ZONE; G_[on_arm]=ARM
    S={int(l):Z[l] for l in np.unique(L)}
    S[ARM]=np.min(Z[arm],0)
    ramps=np.maximum.reduce([Z[i_plat],zp(gentle),zp(steep)])
    # vertical offset of a surface moved in by `offset` along its normal
    _sm=smooth_at(offset)
    S[ZONE]=np.minimum(Z[i_top],_sm)
    S[ZTOP]=np.where(ZBOX,np.minimum(Z[i_top],_sm),Z[i_top])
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
                # right side: nearly parallel neighbours whose heights agree where they meet are one face with a
                # soft crease, not a raised step (a step there shows up as a stair or a crack)
                _both_right=(np.mean(-gx[mk[a_]])>-20) and (np.mean(-gx[mk[b_]])>-20)
                _gap=np.median(np.abs(S[a_][bi|bj]-S[b_][bi|bj])) if (bi|bj).any() else 9
                if not (_both_right and _gap<0.6):
                    PAIRS[(a_,b_)]='step'; continue
            convex=np.mean(S[a_][bi]<S[b_][bi])>0.5; band=bi|bj
            # an edge bevel always meets the panel inside it at a ridge
            ea,eb=a_ in EDGE,b_ in EDGE
            if ea!=eb: convex=True
            # the bottom-left bevel does not cut into the smooth joint stretch (scan: no dip there)
            if {a_,b_}=={i_b6,ZONE}: convex=False
            # the bottom-left bevel does not cut into the joint stretch (scan: smooth strip -> ramp)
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
    if k in (ZTOP,ZONE): return below(tops[i_top],offset)^zone_solid(offset)
    return below(tops[k],offset)
_ZS={}
def zone_solid(offset):
    """Closed height-field solid of the smooth joint-stretch surface (scan frame), moved in by offset."""
    if offset in _ZS: return _ZS[offset]
    import fast_simplification
    Hs=smooth_at(offset)
    Hs=np.where(ZBOX,Hs,60.0)          # outside its own area the smooth surface limits nothing
    box=ZBOX
    r0,r1=np.where(box.any(1))[0][[0,-1]]; c0,c1=np.where(box.any(0))[0][[0,-1]]
    Hs=Hs[r0:r1+1,c0:c1+1]; X=gx[r0:r1+1,c0:c1+1]; Y=gy[r0:r1+1,c0:c1+1]; h,w=Hs.shape
    V=np.vstack([np.c_[X.ravel(),Y.ravel(),Hs.ravel()],np.c_[X.ravel(),Y.ravel(),np.full(h*w,-10.0)]])
    I=np.arange(h*w).reshape(h,w); B=I+h*w
    a,b,c,d=I[:-1,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(),I[1:,:-1].ravel()
    F=[np.c_[a,b,c],np.c_[a,c,d]]
    a,b,c,d=B[:-1,:-1].ravel(),B[:-1,1:].ravel(),B[1:,1:].ravel(),B[1:,:-1].ravel()
    F+=[np.c_[a,c,b],np.c_[a,d,c]]
    ring=np.r_[I[0,:],I[1:,-1],I[-1,-2::-1],I[-2:0:-1,0]]
    for k_ in range(len(ring)):
        p_,q_=ring[k_],ring[(k_+1)%len(ring)]; F+=[np.array([[p_,q_+h*w,q_],[p_,p_+h*w,q_+h*w]])]
    m_=trimesh.Trimesh(V,np.vstack(F),process=True)
    if m_.volume<0: m_.invert()
    v2,f2=fast_simplification.simplify(m_.vertices,m_.faces,target_reduction=1-150000/len(m_.faces))
    m_=trimesh.Trimesh(v2,f2,process=True)
    if m_.volume<0: m_.invert()
    M_=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m_.vertices,np.float32),tri_verts=np.asarray(m_.faces,np.uint32)))
    # outside the fitted box the smooth surface does not limit anything
    xb0,xb1=X.min()+0.01,X.max()-0.01; yb0,yb1=Y.min()+0.01,Y.max()-0.01
    inbox=mf.Manifold.cube([xb1-xb0,yb1-yb0,80]).translate([xb0,yb0,-20])
    M_=M_^inbox
    M_=M_+(BIG-inbox)
    _ZS[offset]=M_; return M_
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
CORNER_A_SCAN=None   # set after the outline is known: the body corner at the slot's bottom end, swept round
JOINT_HALF=0.6   # half the slot width (joint_gap_w / 2 in the .scad): arm and body meet on the slot's body-side wall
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
        # arm and body meet on the slot's BODY-side wall: past the slot ends (near the walls) the stub
        # between slot and wall then takes the arm's height instead of standing up as a thin body-height fin
        _sg=1 if armside else -1; _j0=jc-jn*_sg*JOINT_HALF
        _armhalf=sg.Polygon(np.r_[[_j0+jt*300+jn*_sg*300],[_j0-jt*300+jn*_sg*300],[_j0-jt*300],[_j0+jt*300]])
        if k==ARM:  reg=reg.intersection(_armhalf)
        if k!=ARM: reg=reg.difference(_armhalf)
        if CORNER_A_SCAN is not None:
            reg=reg.union(CORNER_A_SCAN) if k==ARM else reg.difference(CORNER_A_SCAN)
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
# ---- the outline comes from the user's tracing of the bottom half (photo rectified on the letter-size sheet, scale
# checked against the caliper L = 190.7 and E = 65.44), placed over the scanned outline by a best fit. The scan never
# saw most of the walls; the tracing is the bottom half itself.
USE_TRACE=True
CLEAN_TRACE=True   # the traced outline was rebuilt as walls + corner rounds; skip the clean-up passes below
if USE_TRACE:
    Pout=sg.polygon.orient(sg.Polygon(np.load('trace_outline_model.npy')).buffer(0),1.0)
    # light clean-up only: the small steps at the top-right corner, the LCD end and near the arm tip are real
    # (the scanned cover has them too, and the caliper end length E needs them)
    Pout=Pout.simplify(0.01)   # already clean: straight walls + corner rounds fitted to the tracing (tools/cad_outline.py)
    # Test fit of the full shell: at the arm tip the cover stuck out 2.8 mm past the bottom half, against 1.0-1.2 mm
    # along both sides of the arm, so the end comes in. The original cover (scan) agrees: its tip post sits 3.7 mm from
    # the end. Only the end wall moves; both sides of the arm and everything else stay. Corners keep a 3 mm round.
    TIP_END_IN=1.5
    _tn=np.array([-0.8682,-0.4962])
    _q=np.array(Pout.exterior.coords); _e=(_q@_tn).max()
    _t=np.array([-_tn[1],_tn[0]]); _c=_tn*(_e-TIP_END_IN)
    _keep=sg.Polygon([_c+_t*400,_c-_t*400,_c-_t*400-_tn*800,_c+_t*400-_tn*800])
    _cl=Pout.intersection(_keep); _box=sg.box(-200,-200,-92,200); TIP_CORNER_R=3.7
    _rd=_cl.buffer(-TIP_CORNER_R,join_style=1,resolution=32).buffer(TIP_CORNER_R,join_style=1,resolution=32)
    Pout=sg.polygon.orient(_rd.intersection(_box).union(_cl.difference(_box)).buffer(0.001,join_style=2).buffer(-0.001,join_style=2),1.0)
    # The tracing is the BOTTOM half. The cover fits over it, so its outline is the bottom half's grown outward.
    # 1.0 mm is what the test slice you approved had along the arm (0.6-1.5 mm, about 1.0 square to the wall),
    # with the groove 1.5-2.7 mm in from the cover's edge; that groove stays where it was relative to the cover edge.
    COVER_OVERHANG=1.0
    Pout=Pout.buffer(COVER_OVERHANG,join_style=1,resolution=32).simplify(0.01)
    print('outline: from the bottom-half tracing, %.1f x %.1f mm'%(Pout.bounds[2]-Pout.bounds[0],Pout.bounds[3]-Pout.bounds[1]))
Pout=sg.polygon.orient(Pout,1.0)
_to=np.array([-TIP_OUT[0],TIP_OUT[1]])                                   # real frame, outward at the tip
_tip_line=max(np.array(Pout.exterior.coords)@_to)                        # current end of the arm
_half=sg.Polygon(np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*400).intersection(
      sg.Polygon([ _to*(_tip_line-TIP_IN)+np.array([-_to[1],_to[0]])*400, _to*(_tip_line-TIP_IN)-np.array([-_to[1],_to[0]])*400,
                   _to*(_tip_line-TIP_IN)-np.array([-_to[1],_to[0]])*400-_to*800, _to*(_tip_line-TIP_IN)+np.array([-_to[1],_to[0]])*400-_to*800]))
if not USE_TRACE:   # the tracing already has the real tip; the tip's sloped face and the window still move in
    Pout=sg.polygon.orient(Pout.intersection(_half),1.0)
    print('arm tip: end moved in by %.1f mm'%TIP_IN)
ROUND_JOINT_CORNER_IN_PLAN=True    # the bend where the arm's lower wall turns into the body's: smooth curve fitted to the scan
def straighten_joint_ends(poly_,j0,jdir,near=7.0,fit=(7.5,14.0)):
    """Where the arm/body joint meets the outline, the traced outline has a cluster of tiny zig-zags. Replace the
    stretch within `near` mm of each crossing by the arm wall and the body wall, each a straight line fitted to the
    outline 3-9 mm away on its own side, meeting at one corner."""
    from shapely.ops import substring
    line=sg.LineString([j0-jdir*200,j0+jdir*200])
    for hit in list(line.intersection(poly_.exterior).geoms):
        ring=sg.LineString(np.array(poly_.exterior.coords)); Ltot=ring.length
        s0=ring.project(hit)
        at=lambda t: np.array(ring.interpolate(t%Ltot).coords[0])
        def fitline(sg_):
            Q=np.array([at(s0+sg_*t) for t in np.arange(fit[0],fit[1],0.2)]); c=Q.mean(0)
            return c,np.linalg.svd(Q-c)[2][0]
        ca,ua=fitline(1); cb,ub=fitline(-1)
        A=np.c_[ua,-ub]; h=np.array(hit.coords[0]); corner=None
        if abs(np.linalg.det(A))>1e-3:
            t_=np.linalg.solve(A,cb-ca); corner=ca+ua*t_[0]
            if np.linalg.norm(corner-h)>near: corner=None     # walls nearly in line: join them with one straight run
        pa=ca+ua*((at(s0+near)-ca)@ua); pb=cb+ub*((at(s0-near)-cb)@ub)
        # the rest of the ring, from s0+near round to s0-near
        a_,b_=(s0+near)%Ltot,(s0-near)%Ltot
        rest=substring(ring,a_,b_) if a_<b_ else sg.LineString(list(substring(ring,a_,Ltot).coords)+list(substring(ring,0,b_).coords)[1:])
        R=np.array(rest.coords); R[0]=pa; R[-1]=pb
        if corner is not None and ROUND_JOINT_CORNER_IN_PLAN:
            # the original has a curve here: replace the corner by the arc (tangent to both walls) that best fits
            # the traced outline around it
            da,db=ua*np.sign((ca-corner)@ua),ub*np.sign((cb-corner)@ub)
            phi=np.arccos(np.clip(da@db,-1,1)); bis=(da+db)/np.linalg.norm(da+db)
            traced=np.array([at(s0+t) for t in np.arange(-near-3,near+3,0.1)])
            def arc(r):
                t_=r/np.tan(phi/2); Ta,Tb=corner+da*t_,corner+db*t_; O=corner+bis*r/np.sin(phi/2)
                a0,a1=np.arctan2(*(Ta-O)[::-1]),np.arctan2(*(Tb-O)[::-1]); da_=(a1-a0+np.pi)%(2*np.pi)-np.pi
                return np.array([O+r*np.array([np.cos(a0+da_*f_),np.sin(a0+da_*f_)]) for f_ in np.linspace(0,1,40)]),t_
            best=None
            for r in np.arange(1.0,40.0,0.5):
                A_,t_=arc(r)
                if t_>near: break
                curve=sg.LineString(np.vstack([corner+da*near,A_,corner+db*near]))
                e=np.mean([curve.distance(sg.Point(q)) for q in traced if np.linalg.norm(q-corner)<near])
                if best is None or e<best[0]: best=(e,r,A_,t_)
            e,r,A_,t_=best
            # put the arc's points in walking order (from the arm-side end of R round to its body-side end)
            if np.linalg.norm(A_[0]-R[-1])>np.linalg.norm(A_[-1]-R[-1]): A_=A_[::-1]
            poly_=sg.polygon.orient(sg.Polygon(np.vstack([R,A_])).buffer(0),1.0)
            print('joint end corner rounded: radius %.1f mm (fit to the scan, mean error %.2f mm)'%(r,e))
        else:
            poly_=sg.polygon.orient(sg.Polygon(R if corner is None else np.vstack([R,[corner]])).buffer(0),1.0)
        print('joint end at (%.1f,%.1f): %s, walls %.1f / %.1f deg'%(h[0],h[1],'straight run' if corner is None else 'corner (%.2f,%.2f)'%tuple(corner),np.degrees(np.arctan2(ua[1],ua[0])),np.degrees(np.arctan2(ub[1],ub[0]))))
    return poly_
Pout=Pout if CLEAN_TRACE else straighten_joint_ends(Pout,np.array([-jc[0],jc[1]]),np.array([-jt[0],jt[1]]))
# then iron out the remaining tracing bumps (~0.3 mm high, ~1 mm wide) all round: resample every 0.1 mm and
# smooth along the outline with a 1 mm Gaussian. Straight walls stay straight; it moves the outline by hundredths.
def smooth_outline(poly_,sigma=1.0,step=0.1):
    from scipy.ndimage import gaussian_filter1d
    ring=sg.LineString(np.array(poly_.exterior.coords)); n_=int(ring.length/step)
    Q=np.array([ring.interpolate(t).coords[0] for t in np.linspace(0,ring.length,n_,endpoint=False)])
    Q=np.c_[gaussian_filter1d(Q[:,0],sigma/step,mode='wrap'),gaussian_filter1d(Q[:,1],sigma/step,mode='wrap')]
    return sg.polygon.orient(sg.Polygon(Q).buffer(0).simplify(0.01),1.0)
_before=Pout
Pout=Pout if CLEAN_TRACE else smooth_outline(Pout,sigma=(0.6 if USE_TRACE else 1.0))
def fair_long_runs(poly_,x_min=-22.0,corner_r=25.0,st=0.2):
    """Right side only: each long run between corners is replaced by a smooth cubic fitted to it (removes the
    tracing wobble that shows as ripples/streaks on the walls); corners keep their shape; blended over ~3 mm."""
    from scipy.ndimage import gaussian_filter1d, binary_dilation
    ring=sg.LineString(np.array(poly_.exterior.coords)); L_=ring.length
    Q=np.array([ring.interpolate(t).coords[0] for t in np.arange(0,L_,st)]); n_=len(Q)
    S=np.c_[gaussian_filter1d(Q[:,0],4/st,mode='wrap'),gaussian_filter1d(Q[:,1],4/st,mode='wrap')]
    d=np.gradient(S,axis=0); th=np.unwrap(np.arctan2(d[:,1],d[:,0])); k=np.abs(np.gradient(th))/st
    corner=k>1/corner_r
    corner=np.roll(binary_dilation(np.roll(corner,n_//2),iterations=int(2/st)),-n_//2)
    # runs = consecutive non-corner samples (circular)
    start=np.argmax(corner); idx=np.roll(np.arange(n_),-start); runs=[];cur=[]
    for i in idx:
        if corner[i]:
            if cur: runs.append(cur); cur=[]
        else: cur.append(i)
    if cur: runs.append(cur)
    out=Q.copy(); w=np.zeros(n_); fit=Q.copy(); done=0
    for r in runs:
        r=np.array(r); r=r[Q[r,0]>=x_min]          # only the part on the right side; it blends back in at x_min
        if len(r)*st<10: continue
        # keep it one contiguous stretch (the longest)
        brk=np.where(np.diff(r)!=1)[0]
        if len(brk): parts=np.split(r,brk+1); r=max(parts,key=len)
        P_=Q[r]
        c=P_.mean(0); u=P_[-1]-P_[0]; u/=np.linalg.norm(u); v=np.array([-u[1],u[0]])
        a=(P_-c)@u; b=(P_-c)@v; bf=None
        for deg in range(3,9):          # the lowest-order smooth curve that stays within 0.35 mm of the outline
            co=np.polyfit(a,b,deg); t_=np.polyval(co,a)
            if np.max(np.abs(t_-b))<0.35: bf=t_; break
        if bf is None: continue
        fit[r]=c+np.outer(a,u)+np.outer(bf,v)
        ramp=np.minimum(np.arange(len(r)),np.arange(len(r))[::-1])*st/3.0
        w[r]=np.clip(ramp,0,1); done+=1
    out=Q*(1-w[:,None])+fit*w[:,None]
    print('outline: %d long runs on the right side faired; largest move %.2f mm'%(done,np.max(np.linalg.norm(out-Q,axis=1))))
    return sg.polygon.orient(sg.Polygon(out).buffer(0).simplify(0.01),1.0)
Pout=Pout if CLEAN_TRACE else fair_long_runs(Pout,x_min=(-1e9 if USE_TRACE else -22.0))
# last pass: drop micro back-and-forth points (where pieces of the outline were joined)
_q=np.array(Pout.exterior.coords)[:-1]; _keep=[]
for _i in range(len(_q)):
    _a,_b,_c=_q[_i-1],_q[_i],_q[(_i+1)%len(_q)]
    _e1,_e2=_b-_a,_c-_b; _t=np.degrees(abs(np.arctan2(_e1[0]*_e2[1]-_e1[1]*_e2[0],_e1@_e2)))
    if _t>40 and min(np.linalg.norm(_e1),np.linalg.norm(_e2))<0.2: continue
    _keep.append(_b)
Pout=sg.polygon.orient(sg.Polygon(_keep).buffer(0),1.0)
print('outline smoothing: max move %.3f mm, area change %.2f mm2'%(_before.exterior.hausdorff_distance(Pout.exterior),Pout.area-_before.area))
_q=np.array(Pout.exterior.coords)[:-1]; _e1=_q-np.roll(_q,1,0); _e2=np.roll(_q,-1,0)-_q
_turn=np.degrees(np.abs(np.arctan2(_e1[:,0]*_e2[:,1]-_e1[:,1]*_e2[:,0],(_e1*_e2).sum(1))))
print('outline corners',len(_q),'sharpest turn %.0f deg'%_turn.max())
# ---- corner A: where the body's face beside the slot meets the body's lower wall, the original sweeps round in a
# big vertical curve (user photo) instead of a sharp vertical edge. The bit of body outside that curve takes the
# arm's height (the arm's lower bevel), so above the arm the body's face curves smoothly into the wall.
CORNER_A_R=25.0
def corner_a_sliver(r_):
    jc_r=np.array([-jc[0],jc[1]]); jt_r=np.array([-jt[0],jt[1]])
    nl_=np.array([-jt_r[1],jt_r[0]]); _ac=np.array([-C0_arm_centre[0],C0_arm_centre[1]])
    asg=1 if (_ac-jc_r)@nl_>0 else -1; bs=-asg
    p0=jc_r+nl_*bs*JOINT_HALF                                 # the body's face beside the slot (cliff line)
    ring=sg.LineString(np.array(Pout.exterior.coords)); Ltot=ring.length
    hit=[h for h in sg.LineString([p0-jt_r*200,p0+jt_r*200]).intersection(ring).geoms if h.y<0][0]
    K=np.array(hit.coords[0]); sK=ring.project(hit)
    at=lambda t: np.array(ring.interpolate(t%Ltot).coords[0])
    # body wall direction: the side of the crossing that is on the body side of the cliff line
    cand=[]
    for sg_ in (1,-1):
        Q=np.array([at(sK+sg_*t) for t in np.arange(2,10,0.25)])
        if np.mean((Q-p0)@(nl_*bs))>0: cand.append(Q)
    Q=cand[0]; c=Q.mean(0); dw=np.linalg.svd(Q-c)[2][0]
    if (Q[-1]-Q[0])@dw<0: dw=-dw
    K=c+dw*((K-c)@dw)                                         # the wall line, where it meets the cliff line
    t_=(K-p0)@jt_r; K=p0+jt_r*t_
    dc=-jt_r if ((jc_r-K)@(-jt_r))>0 else jt_r                # along the cliff, into the cover
    phi=np.arccos(np.clip(dc@dw,-1,1)); tl=r_/np.tan(phi/2); bis=(dc+dw)/np.linalg.norm(dc+dw)
    O=K+bis*r_/np.sin(phi/2); Tc,Tw=K+dc*tl,K+dw*tl
    a0,a1=np.arctan2(*(Tc-O)[::-1]),np.arctan2(*(Tw-O)[::-1]); da=(a1-a0+np.pi)%(2*np.pi)-np.pi
    arc=[O+r_*np.array([np.cos(a0+da*f),np.sin(a0+da*f)]) for f in np.linspace(0,1,48)]
    nw=np.array([-dw[1],dw[0]]);
    if (O-K)@nw<0: nw=-nw                                     # inward normal of the wall
    nc=-bs*nl_                                                # from the cliff toward the arm
    poly_=sg.Polygon(arc+[Tw-nw*3,K-bis*3,Tc+nc*3]).buffer(0)
    print('corner A: swept round with radius %.1f mm (runs %.1f mm up the slot and %.1f mm along the wall)'%(r_,tl,tl))
    return poly_
C0_arm_centre=np.load('arm_top_poly.npy').mean(0)            # scan frame
CORNER_A_REAL=corner_a_sliver(CORNER_A_R)
CORNER_A_SCAN=sg.Polygon(mirror_pts(np.array(CORNER_A_REAL.exterior.coords)))
Pin=sg.polygon.orient(Pout.buffer(-T_SIDE,join_style=2).simplify(0.02),1.0)
po,fo=draft_prism(np.array(Pout.exterior.coords)[:-1],RIM,32)
pi,fi=draft_prism(np.array(Pin.exterior.coords)[:-1],RIM-1,32)
# window plane = arm top plane (mirrored)
p=tops[top_i].copy(); n=np.array([-p[0],p[1],p[2]]); d=p[3]
C=np.load('arm_top_poly.npy')
def _move_tip_edge(C,s_):
    C=C.copy(); k=int(np.argmax([((C[i]+C[(i+1)%len(C)])/2)@TIP_OUT for i in range(len(C))]))   # edge facing the tip
    a,b=C[k],C[(k+1)%len(C)]; a2,b2=a-TIP_OUT*s_,b-TIP_OUT*s_
    def X(p1,p2,q1,q2):
        d1,d2=p2-p1,q2-q1; t=np.linalg.solve(np.c_[d1,-d2],q1-p1)[0]; return p1+d1*t
    C[k]=X(C[k-1],a,a2,b2); C[(k+1)%len(C)]=X(C[(k+2)%len(C)],b,a2,b2); return C
C=_move_tip_edge(C,TIP_IN); C=mirror_pts(C)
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
# The slot is cut here, in the same frame as the arm/body boundary, so the two can never leave a sliver between
# them (the .scad cuts it again with the same numbers; that only re-cuts empty space). It stops SLOT_END_INSET
# short of the walls. Its floor and the rib under it come from the .scad (joint_gap_depth, joint_rib).
SLOT_W,SLOT_DEPTH,SLOT_END_INSET=1.2,4.0,1.5
_ang=np.degrees(np.arctan2(jt_r[1],jt_r[0])); _fl=armtop_at_joint-SLOT_DEPTH
_groove=(mf.Manifold.cube([300,SLOT_W,60]).translate([-150,-SLOT_W/2,0]).rotate([0,0,_ang])
         .translate([jc_r[0],jc_r[1],_fl]))
_groove=_groove^mf.Manifold.extrude(to_cs(Pout.buffer(-SLOT_END_INSET,join_style=2)),80).translate([0,0,-10])
roofO=roofO-_groove
print('roofs built',round(time.time()-t0,1))
# ---- rounded top edge along the body's lower wall, from the bottom end of the slot (user photo; scan: the top
# drops ~0.6 mm at 0.4 mm from the wall and blends in over ~1.5-2 mm). Elsewhere the top edges stay sharp.
EDGE_ROUND_ON=False   # tried: 2 mm round all along, then a 7 mm fading round; both wrong
# Corner A (user photo): at the bottom end of the slot the body does not stand square and full height; its top
# rolls down to the wall in a big smooth curve, landing near the arm's height. Radius EDGE_ROUND_R at the slot,
# fading to nothing EDGE_ROUND_FADE mm along the wall. (A plain 2 mm round all along was tried: wrong.)
EDGE_ROUND_R=7.0; EDGE_ROUND_FADE=12.0; EDGE_ROUND_LEN=EDGE_ROUND_FADE+2.0
def round_body_lower_edge(roof,prism):
    """Sweep a quarter-round cutter along the body's lower wall: a strip that follows the wall (s along it, t in
    from the rim outline), so the round is smooth along the wall (no grid stripes)."""
    from shapely.ops import substring
    outer_=roof^prism; T=from_mf(outer_); rmi_=trimesh.ray.ray_triangle.RayMeshIntersector(T)
    ring=sg.LineString(np.array(Pout.exterior.coords)); Ltot=ring.length
    jl_=sg.LineString([jc_r-jt_r*200,jc_r+jt_r*200]); hits=[ring.project(h) for h in jl_.intersection(ring).geoms]
    s0=[h for h in hits if np.array(ring.interpolate(h).coords[0])[1]<0][0]          # bottom end of the slot
    P_=lambda t: np.array(ring.interpolate(t%Ltot).coords[0])
    dirn=1 if P_(s0+1)[0]>P_(s0)[0] else -1                                            # walk toward the body
    S=np.arange(-1.0,EDGE_ROUND_LEN,0.25)
    def rad(ss):   # full radius at the slot, smooth fade to zero along the wall
        u=np.clip(ss/EDGE_ROUND_FADE,0,1); return EDGE_ROUND_R*(1-u*u*(3-2*u))
    r_=EDGE_ROUND_R
    base=[];nin=[]
    for ss in S:
        a=P_(s0+dirn*(ss-0.3)); b=P_(s0+dirn*(ss+0.3)); u=(b-a)/np.linalg.norm(b-a); n=np.array([-u[1],u[0]])
        p=P_(s0+dirn*ss)
        if not Pout.contains(sg.Point(p+n*2)): n=-n
        base.append(p); nin.append(n)
    base=np.array(base); nin=np.array(nin)
    # smooth the inward normals along the wall so the sweep never kinks
    from scipy.ndimage import gaussian_filter1d
    nin=np.c_[gaussian_filter1d(nin[:,0],4,mode='nearest'),gaussian_filter1d(nin[:,1],4,mode='nearest')]; nin/=np.linalg.norm(nin,axis=1)[:,None]
    # local top: a straight line in t fitted to the roof between t = r+0.5 and r+2 (body side only)
    A_=[];B_=[]
    for k_,(p,n) in enumerate(zip(base,nin)):
        tf=np.linspace(rad(S[k_])+0.5,rad(S[k_])+2.0,6)
        O_=np.array([np.r_[p+n*t,80.0] for t in tf]); loc,ri,_=rmi_.intersects_location(O_,np.tile([0,0,-1.0],(len(O_),1)),multiple_hits=False)
        z=np.full(len(tf),np.nan); z[ri]=loc[:,2]
        ok=np.isfinite(z)&(z>RIM+8)
        if ok.sum()>=3: b,a=np.polyfit(tf[ok],z[ok],1)
        else: a,b=np.nan,np.nan
        A_.append(a);B_.append(b)
    A_=np.array(A_);B_=np.array(B_)
    # where the strip starts in the slot / on the arm, carry the first good body profile back
    good=np.where(np.isfinite(A_)&(S>=0.8))[0]; g0=good[0]
    A_[:g0]=A_[g0]; B_[:g0]=B_[g0]
    for arr in (A_,B_):
        bad=~np.isfinite(arr); arr[bad]=np.interp(np.where(bad)[0],np.where(~bad)[0],arr[~bad])
    A_=gaussian_filter1d(A_,2,mode='nearest'); B_=gaussian_filter1d(B_,2,mode='nearest')
    # profile across the wall: t from 1.5 outside the rim outline to r+0.6 inside
    Tt=np.r_[np.linspace(-1.5,0,4)[:-1],np.linspace(0,1,21)]
    rows_lo=[];rows_hi=[]
    for k_ in range(len(S)):
        r_=max(rad(S[k_]),0.02)
        zt=A_[k_]+B_[k_]*r_                                  # top height where the round starts
        tw=DRAFT*(zt-r_-RIM)                                 # the (drafted) wall, at the height where the round ends
        lo=[];hi=[]
        for f_ in Tt:
            if f_<=0:                                        # outside the wall: fall away faster than the wall leans
                t=tw+f_*1.0; z=A_[k_]+B_[k_]*tw-r_-20.0*(tw-t)
            else:
                t=tw+f_*(r_+0.6); d=min(t-tw,r_); line_z=A_[k_]+B_[k_]*t
                z=line_z-(r_-np.sqrt(max(r_**2-(r_-d)**2,0.0)))
                if t-tw>=r_: z=line_z+0.05                   # past the tangent: just above the surface
            q=base[k_]+nin[k_]*t
            lo.append([q[0],q[1],z]); hi.append([q[0],q[1],40.0])
        rows_lo.append(lo); rows_hi.append(hi)
    L=np.array(rows_lo); Hh=np.array(rows_hi); ns,nt=L.shape[:2]
    V=np.vstack([L.reshape(-1,3),Hh.reshape(-1,3)]); I=np.arange(ns*nt).reshape(ns,nt); J=I+ns*nt
    F=[]
    for i_ in range(ns-1):
        for j_ in range(nt-1):
            a,b,c,d=I[i_,j_],I[i_+1,j_],I[i_+1,j_+1],I[i_,j_+1]; F+=[[a,b,c],[a,c,d]]
            a,b,c,d=J[i_,j_],J[i_+1,j_],J[i_+1,j_+1],J[i_,j_+1]; F+=[[a,c,b],[a,d,c]]
    for j_ in range(nt-1):
        for i_,sg_ in [(0,1),(ns-1,-1)]:
            a,b,c,d=I[i_,j_],I[i_,j_+1],J[i_,j_+1],J[i_,j_]; F+=[[a,b,c],[a,c,d]] if sg_>0 else [[a,c,b],[a,d,c]]
    for i_ in range(ns-1):
        for j_,sg_ in [(0,1),(nt-1,-1)]:
            a,b,c,d=I[i_,j_],I[i_+1,j_],J[i_+1,j_],J[i_,j_]; F+=[[a,c,b],[a,d,c]] if sg_>0 else [[a,b,c],[a,c,d]]
    m_=trimesh.Trimesh(V,np.array(F),process=True)
    if not m_.is_winding_consistent: m_.fix_normals()
    if m_.volume<0: m_.invert()
    print('edge-round cutter: watertight',m_.is_watertight,'volume %.1f'%m_.volume)
    cut=mf.Manifold(mf.Mesh(vert_properties=np.asarray(m_.vertices,np.float32),tri_verts=np.asarray(m_.faces,np.uint32)))
    # keep the cutter on the body side of the slot's body-side wall
    nl_=np.array([-jt_r[1],jt_r[0]]); bs=-joint_arm_sign_real
    body_half=sg.Polygon([jc_r+jt_r*300+nl_*bs*0.6, jc_r-jt_r*300+nl_*bs*0.6, jc_r-jt_r*300+nl_*bs*300, jc_r+jt_r*300+nl_*bs*300])
    cut=cut^mf.Manifold.extrude(to_cs(body_half),100).translate([0,0,-20])
    print('corner A rounded: radius %.1f mm at the slot, fading over %.0f mm, removes %.1f mm3'%(EDGE_ROUND_R,EDGE_ROUND_FADE,(outer_^cut).volume()))
    return roof-cut
joint_arm_sign_real=arm_sign
if EDGE_ROUND_ON: roofO=round_body_lower_edge(roofO,PO)
# ---- right-side features as exact solids (real frame). A recess is cut from the outside; the same recess grown
# by the skin thickness is kept out of the hollow, so the skin follows it round.
def _real_plane(i):
    n=tops[i][:3].copy(); n[0]=-n[0]; d=tops[i][3]; return n,d       # n.p + d = 0, n up
def above(i,grow=0.0):
    n,d=_real_plane(i); return BIG.trim_by_plane(n.tolist(),float(-d-grow))
def halfspace(n,c):     # keep n.p >= c
    return BIG.trim_by_plane(list(map(float,n)),float(c))
def lcd_recess(g):
    r=above(LCD_FLOOR,g)
    for i in LCD_BEVELS: r=r^above(i,g)
    return r
# logo: a round recess, vertical wall, flat floor. Circle fitted to the edge of the floor in the scan.
_m=(labl==LOGO_FLOOR); _e=_m&~ndimage.binary_erosion(_m,iterations=1)
_ex,_ey=-gx[_e],gy[_e]; _A=np.c_[2*_ex,2*_ey,np.ones(len(_ex))]; _sol=np.linalg.lstsq(_A,_ex**2+_ey**2,rcond=None)[0]
LOGO_C=_sol[:2]; LOGO_R=float(np.sqrt(_sol[2]+LOGO_C@LOGO_C))
_n,_d=_real_plane(LOGO_FLOOR); LOGO_Z=float(-(_n[0]*LOGO_C[0]+_n[1]*LOGO_C[1]+_d)/_n[2])
print('logo recess: centre (%.2f, %.2f), diameter %.2f mm, floor z %.2f'%(LOGO_C[0],LOGO_C[1],2*LOGO_R,LOGO_Z))
# The logo recess wall is bevelled, not vertical (user; scan: 31 deg from vertical, dr/dz 0.59): a cone from the
# 15 mm opening at the floor up through the top face.
LOGO_BEVEL=1/1.695
def logo_recess(g):
    r0=7.5+g; h=12.0
    return mf.Manifold.cylinder(h,r0,r0+h*LOGO_BEVEL,128).translate([LOGO_C[0],LOGO_C[1],LOGO_Z-g])
# key window: a tapered wedge. Its wide end is an arc round the logo circle (same centre), it narrows to a
# rounded tip; the sides are the two sloped faces, the bottom the floor (user photo + scan).
def _circfit(P_):
    A_=np.c_[2*P_[:,0],2*P_[:,1],np.ones(len(P_))]; sol=np.linalg.lstsq(A_,(P_**2).sum(1),rcond=None)[0]
    c=sol[:2]; return c,float(np.sqrt(sol[2]+c@c))
_zt=-(tops[0][0]*gx+tops[0][1]*gy+tops[0][3])/tops[0][2]
_win=((-gx)>-2)&((-gx)<36)&(gy>14)&(gy<33)
def _biggest(m):
    lab_,n_=ndimage.label(m); s_=ndimage.sum(m,lab_,range(1,n_+1)); return lab_==(np.argmax(s_)+1)
_krec=_biggest(ndimage.binary_opening(_win&np.isfinite(Hraw)&(Hraw<_zt-0.4),iterations=2))
_kflo=_biggest(ndimage.binary_opening(_win&(labl==KEY_FLOOR),iterations=1))
def _edge(m): return m&~ndimage.binary_erosion(m)
_dK=np.hypot(-gx-LOGO_C[0],gy-LOGO_C[1])
def _left_r(m):     # radius of the wide end's arc round the logo centre
    e=_edge(m); d=_dK[e]; return float(np.median(d[d<np.percentile(d,8)]))
KEY_R_OUT=_left_r(_krec); KEY_R_FLOOR=_left_r(_kflo)
_e=_edge(_krec); _ex=-gx[_e]; _ey=gy[_e]; _sel=_ex>_ex.max()-2.2
KEY_TIP_C,KEY_TIP_R=_circfit(np.c_[_ex[_sel],_ey[_sel]])
KEY_FLOOR_XMAX=float((-gx[_kflo]).max())
print('key window: wide end arcs at %.2f (recess) / %.2f mm (insert) from the logo centre; tip round r %.2f at (%.1f, %.1f)'%(KEY_R_OUT,KEY_R_FLOOR,KEY_TIP_R,KEY_TIP_C[0],KEY_TIP_C[1]))
# Both ends of the key wedge are bevelled like its sides (user; scan: 0.6 mm rise per mm, ~31 deg):
#  wide end: a cone round the logo centre, d(z) = (KEY_END_A - z)/KEY_END_S;
#  tip: a sloped end, x <= KEY_TIP_X0 + (z - KEY_TIP_Z0)/KEY_END_S, rounded in plan by a cone round the tip centre.
KEY_END_A,KEY_END_S=33.99,0.600
KEY_TIP_X0,KEY_TIP_Z0=27.3,23.47
# the floor ends on its centre line at x = KEY_TIP_X0 in a half-round as wide as the floor there
def _key_floor_edges(x):
    nf,df=_real_plane(KEY_FLOOR); zf=-(nf[0]*16+nf[1]*25+df)/nf[2]
    ys=[]
    for i in KEY_SLOPES:
        n1,d1=_real_plane(i)
        A_=np.array([[n1[1],n1[2]],[nf[1],nf[2]]]); b_=-np.array([d1+n1[0]*x,df+nf[0]*x]); ys.append(np.linalg.solve(A_,b_)[0])
    return min(ys),max(ys)
from scipy.optimize import brentq
_xt=brentq(lambda x:x+(lambda e:(e[1]-e[0])/2)(_key_floor_edges(x))-KEY_TIP_X0,10,KEY_TIP_X0)
_e=_key_floor_edges(_xt); KEY_TIP_RF=(_e[1]-_e[0])/2; KEY_TIP_T=np.array([_xt,(_e[0]+_e[1])/2])
print('key tip: floor round r %.2f at (%.2f, %.2f)'%(KEY_TIP_RF,*KEY_TIP_T))
def _cone_down(cx,cy,z0,r0,z1,r1):          # solid between z0 (radius r0) and z1 (radius r1)
    return mf.Manifold.cylinder(z1-z0,r0,max(r1,0.05),160).translate([cx,cy,z0])
def key_recess(g):
    r=above(KEY_FLOOR,g)
    for i in KEY_SLOPES: r=r^above(i,g)
    # wide end: outside the cone round the logo centre (the cone narrows going up)
    z0,z1=18.0,KEY_END_A-0.1
    r=r-_cone_down(LOGO_C[0],LOGO_C[1],z0,(KEY_END_A-z0)/KEY_END_S-g,z1,max((KEY_END_A-z1)/KEY_END_S-g,0.05))
    # tip: a bevelled rounded end - a cone on the slot's centre line, radius KEY_TIP_RF at the floor, widening
    # going up at the same slope as the wide end; everything before the cone's centre is open
    T=KEY_TIP_T; zf=KEY_TIP_Z0
    za=zf-KEY_TIP_RF*KEY_END_S                 # height where the cone's radius would be zero (its point)
    tipcone=_cone_down(T[0],T[1],za-g*KEY_END_S,0.02,za+15.0,15.0/KEY_END_S+g)
    tipkeep=BIG.trim_by_plane([-1.0,0,0],-float(T[0]))+tipcone
    rightof=BIG.trim_by_plane([1.0,0,0],float(LOGO_C[0]))        # only on the key side of the logo
    return r^tipkeep^rightof
REC=lcd_recess(0.0)+logo_recess(0.0)+key_recess(0.0)
KEEP=lcd_recess(T_TOP)+logo_recess(T_TOP)+key_recess(T_TOP)
# LCD window: the opening is the frame's inner edge (where the four frame faces meet the floor plane); the clear
# acrylic (piece D) goes in from behind into a pocket, its face LCD_FRONT_LIP below the frame edge, held by a ring
# that hangs down like the original's (inside scan: ring to ~18-19 mm, old lens back at ~20 mm).
LCD_LENS_T=2.0; LCD_LEDGE=1.5; LCD_CLEAR=0.15; LCD_FRONT_LIP=0.6; LCD_RING_W=1.6; LCD_RING_LIP=0.6
def _plane_line(i,j,z):
    (n1,d1),(n2,d2)=_real_plane(i),_real_plane(j)
    A_=np.array([[n1[0],n1[1]],[n2[0],n2[1]]]); b_=-np.array([d1+n1[2]*z,d2+n2[2]*z]); return np.linalg.solve(A_,b_)
_nf,_df=_real_plane(LCD_FLOOR)
def _floor_z(x,y): return -(_nf[0]*x+_nf[1]*y+_df)/_nf[2]
order=[12,8,9,7]                      # left, top, right, bottom: corners between neighbours
# The opening is where the four frame faces reach the height LCD_Z. The user's caliper on the original window:
# 54 x 31.5 mm - pick the height at which the frame's inner edge has that size.
LCD_OPEN_WANT=(54.0,31.5)
def _quad_at(z):
    Q_=np.array([_plane_line(order[k],order[(k+1)%4],z) for k in range(4)])
    e=[np.linalg.norm(Q_[(k+1)%4]-Q_[k]) for k in range(4)]; return Q_,((e[0]+e[2])/2,(e[1]+e[3])/2)
def _err(z):
    _,(a,b)=_quad_at(z); L_,S_=max(a,b),min(a,b); return (L_-LCD_OPEN_WANT[0])**2+(S_-LCD_OPEN_WANT[1])**2
from scipy.optimize import minimize_scalar
LCD_Z=float(minimize_scalar(_err,bounds=(20.0,27.0),method='bounded').x)
LCD_QUAD,_dims=_quad_at(LCD_Z)
print('LCD frame inner edge at z %.2f (scan floor was %.2f): %.1f x %.1f'%(LCD_Z,float(_floor_z(26.0,-3.0)),max(_dims),min(_dims)))
LCD_QUAD=np.array(sg.polygon.orient(sg.Polygon(LCD_QUAD),1.0).exterior.coords)[:-1]
_q=sg.Polygon(LCD_QUAD)
print('LCD opening: %.1f x %.1f mm (frame inner edge at z %.2f)'%tuple(list(np.sort([np.linalg.norm(LCD_QUAD[1]-LCD_QUAD[0]),np.linalg.norm(LCD_QUAD[2]-LCD_QUAD[1])])[::-1])+[LCD_Z]))
_lens_top=LCD_Z-LCD_FRONT_LIP; _lens_bot=_lens_top-LCD_LENS_T; _ring_bot=_lens_bot-LCD_RING_LIP
def _ext(poly,z0,z1): return mf.Manifold.extrude(to_cs(poly),z1-z0).translate([0,0,z0])
LCD_OPEN=_ext(_q,_lens_top-0.5,60)
LCD_POCKET=_ext(_q.buffer(LCD_LEDGE+LCD_CLEAR,join_style=2),-10,_lens_top)
LCD_RING=_ext(_q.buffer(LCD_LEDGE+LCD_CLEAR+LCD_RING_W,join_style=2),_ring_bot,40)
# Logo and key: through-openings at the insert's edge, the insert (acrylic B / C) goes in from behind into a pocket
# just under the opening, held by a ring - the same as the LCD window.
LOGO_OPEN_D=15.0     # user's caliper on the original logo window
LOGO_OPEN_2D=sg.Point(*LOGO_C).buffer(LOGO_OPEN_D/2,resolution=64)
_nk,_dk=_real_plane(KEY_FLOOR); KEY_Z=float(-(_nk[0]*16+_nk[1]*25+_dk)/_nk[2])
def _floor_line(i):   # where sloped face i meets the key floor, as two points
    return [_plane_line(i,KEY_FLOOR,KEY_Z) for _ in [0]][0]
def _line_pts(i,z):
    (n1,d1),(n2,d2)=_real_plane(i),_real_plane(KEY_FLOOR)
    pts=[]
    for xx in (-20.0,60.0):   # solve for y at this x on both planes (z from the floor plane)
        A_=np.array([[n1[1],n1[2]],[n2[1],n2[2]]]); b_=-np.array([d1+n1[0]*xx,d2+n2[0]*xx]); yy,zz=np.linalg.solve(A_,b_); pts.append((xx,yy))
    return np.array(pts)
_up=_line_pts(KEY_SLOPES[1],KEY_Z); _lo=_line_pts(KEY_SLOPES[0],KEY_Z)
_band=sg.Polygon([_lo[0],_lo[1],_up[1],_up[0]]).buffer(0)
_tipx=KEY_FLOOR_XMAX
_rt=KEY_TIP_RF
KEY_OPEN_2D=(_band.intersection(sg.box(-50,-50,KEY_TIP_T[0],80).union(sg.Point(*KEY_TIP_T).buffer(max(_rt,0.3),resolution=48)))
             .difference(sg.Point(*LOGO_C).buffer((KEY_END_A-KEY_Z)/KEY_END_S,resolution=96)))
KEY_OPEN_2D=max(getattr(KEY_OPEN_2D,'geoms',[KEY_OPEN_2D]),key=lambda q:q.area)
_rr=0.4; KEY_OPEN_2D=KEY_OPEN_2D.buffer(-_rr,join_style=1).buffer(_rr,join_style=1)       # soft corners
# no flat lip between the bevels and the opening: the opening reaches a little past where the bevels meet the
# floor, so every bevel runs straight down into the hole (user)
KEY_OPEN_2D=KEY_OPEN_2D.buffer(0.35,join_style=1)
print('key opening: %.1f mm long, %.1f mm wide at the wide end; logo opening %.2f mm'%(KEY_OPEN_2D.bounds[2]-KEY_OPEN_2D.bounds[0],
      max(np.ptp(np.array(KEY_OPEN_2D.intersection(sg.box(x_,-99,x_+0.2,99)).bounds)[[1,3]]) for x_ in [KEY_OPEN_2D.bounds[0]+1.0]),LOGO_OPEN_D))
INS_LENS_T=2.0; INS_LEDGE=1.5; INS_CLEAR=0.15; INS_FRONT_LIP=0.6; INS_RING_W=1.6; INS_RING_LIP=0.6
def window_parts(open2d,zf):
    lt=zf-INS_FRONT_LIP; lb=lt-INS_LENS_T; rb=lb-INS_RING_LIP
    op=_ext(open2d,lt-0.5,60)
    pk=_ext(open2d.buffer(INS_LEDGE+INS_CLEAR,join_style=1),-10,lt)
    rg=_ext(open2d.buffer(INS_LEDGE+INS_CLEAR+INS_RING_W,join_style=1),rb,40)
    return op,pk,rg
LOGO_OPEN,LOGO_POCKET,LOGO_RING=window_parts(LOGO_OPEN_2D,LOGO_Z)
KEY_OPEN,KEY_POCKET,KEY_RING=window_parts(KEY_OPEN_2D,KEY_Z)
SL=mf.Manifold.cube([140,200,80]).translate([-18-140,-100,-20])
for tag,clip in [('',None),('_slice',SL)]:
    outer=(roofO-REC)^PO; inner=(roofI-KEEP)^PI
    if clip is not None: outer=outer^clip; inner=inner^clip
    body=outer-inner
    # LCD window: ring that holds the acrylic, then the pocket (from behind) and the opening
    body=(body+(LCD_RING^outer))-LCD_POCKET-LCD_OPEN
    body=(body+((LOGO_RING+KEY_RING)^outer))-LOGO_POCKET-KEY_POCKET-LOGO_OPEN-KEY_OPEN
    for nm,Mx in [('cover_outer',outer),('cover_body',body)]:
        t=from_mf(Mx); t.export(f'{REPO}/meshes/{nm}{tag}.stl')
        print(nm+tag,len(t.faces),'watertight',t.is_watertight,'vol',round(t.volume,1))
# LCD lens (piece D) outline for the .scad / DXF: the opening grown by the ledge
with open(f'{REPO}/cover_geometry.scad','a') as fh:
    fh.write('\n// LCD window: opening (frame inner edge) and the clear acrylic D (opening + ledge), real frame\n')
    fh.write('lcd_opening = ['+', '.join('[%.4f, %.4f]'%tuple(q) for q in LCD_QUAD)+'];\n')
    fh.write('lcd_ledge = %.2f;\nlcd_lens_t = %.2f;\n'%(LCD_LEDGE,LCD_LENS_T))
    fh.write('logo_centre = [%.3f, %.3f];\nlogo_diameter = %.3f;\nlogo_floor_z = %.3f;\n'%(LOGO_C[0],LOGO_C[1],2*LOGO_R,LOGO_Z))
    fh.write('logo_opening_diameter = %.3f;\n'%LOGO_OPEN_D)
    fh.write('// logo insert B = logo opening + ledge; key insert C = key opening + ledge\n')
    fh.write('key_opening = ['+', '.join('[%.4f, %.4f]'%tuple(q) for q in np.array(sg.polygon.orient(KEY_OPEN_2D,1.0).exterior.coords)[:-1])+'];\n')
    fh.write('insert_ledge = %.2f;\n'%INS_LEDGE)

