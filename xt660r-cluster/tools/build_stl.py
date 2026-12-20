"""Build the cover STL with Manifold, step for step the same as xt660r_cover.scad.

OpenSCAD 2021 (CGAL) fails on these meshes; recent OpenSCAD uses Manifold and renders the .scad
directly. This script reads the settings from the top of xt660r_cover.scad and the generated data
files, so the two stay in step.

    python build_stl.py [test_slice|full] [out.stl]
"""
import os, re, sys
import numpy as np, trimesh, manifold3d as mf
import shapely.geometry as sg

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
part = sys.argv[1] if len(sys.argv) > 1 else 'test_slice'
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'prints', f'xt660r_{part}.stl')

def scad_values(path):
    """name = value; lines, evaluated in order (values may use earlier names)."""
    env = {}
    for line in open(path):
        m = re.match(r'^([a-zA-Z_]\w*)\s*=\s*(.+?);\s*(//.*)?$', line.strip())
        if not m:
            continue
        try:
            env[m.group(1)] = eval(m.group(2).replace('true', 'True').replace('false', 'False').replace('undef', 'None'), {}, env)
        except Exception:
            pass
    return env

S = scad_values(os.path.join(HERE, 'xt660r_cover.scad'))
D = scad_values(os.path.join(HERE, 'cover_data.scad'))
G = scad_values(os.path.join(HERE, 'cover_geometry.scad'))
g = lambda k: S[k]
FN = int(S.get('$fn', 64)) if '$fn' in S else 64

def load(name):
    m = trimesh.load(os.path.join(HERE, 'meshes', name))
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))

tag = '_slice' if part == 'test_slice' else ''
body_mesh = load(f'cover_body{tag}.stl')
outer = load(f'cover_outer{tag}.stl')

def cs(poly):
    p = sg.polygon.orient(sg.Polygon(poly), 1.0)
    return mf.CrossSection([np.array(p.exterior.coords)[:-1].tolist()])

def offset(c, delta):   # OpenSCAD offset(delta=...): sharp corners
    return c.offset(delta, mf.JoinType.Miter, 100.0) if delta else c

def extrude(c, z0, h):
    return mf.Manifold.extrude(c, h).translate([0, 0, z0])

def cyl(x, y, z, d, h):
    return mf.Manifold.cylinder(h, d / 2, d / 2, FN).translate([x, y, z])

Mw = np.array(G['win_a_frame'])[:3, :]
arm_top = cs(G['arm_top_poly'])
def win_a_2d(grow=0):
    return offset(arm_top, grow - g('window_border'))
def win_a_prism(grow, w0, w1):
    return extrude(win_a_2d(grow), w0, w1 - w0).transform(Mw)

pocket_grow = g('lens_ledge') + g('lens_clearance')
pocket_bottom_w = -(g('front_wall') + g('lens_t') + g('pocket_lip'))
window_a_add = win_a_prism(pocket_grow + g('pocket_wall'), pocket_bottom_w, 0) ^ outer
window_a_cut = (win_a_prism(pocket_grow, pocket_bottom_w - 1, -g('front_wall'))
                + win_a_prism(0, -g('front_wall') - 0.01, 3))

jp, jd = np.array(G['joint_point']), np.array(G['joint_dir'])
ang = np.degrees(np.arctan2(jd[1], jd[0]))
def joint_slab(w, z0, z1):
    return (mf.Manifold.cube([300, w, z1 - z0]).translate([-150, -w / 2, 0])
            .rotate([0, 0, ang]).translate([jp[0], jp[1], z0]))
slot_bottom = G['joint_arm_top_z'] - g('joint_gap_depth')
joint_rib = joint_slab(g('joint_gap_w') + 2 * g('joint_rib_wall'), slot_bottom - g('joint_rib_wall'), 40) ^ outer
joint_slot = joint_slab(g('joint_gap_w'), slot_bottom, 40)
if g('slot_edge_chamfer') > 0:
    c, h = g('slot_edge_chamfer'), g('joint_gap_w') / 2
    for sgn, zt in [(G['joint_arm_side'], G['joint_arm_top_z']), (-G['joint_arm_side'], G['joint_body_top_z'])]:
        tri = mf.CrossSection([[[sgn * h, zt - c], [sgn * (h + c + 3), zt + 3], [sgn * h, zt + 3]]])
        if sgn < 0:
            tri = mf.CrossSection([[[sgn * h, zt - c], [sgn * h, zt + 3], [sgn * (h + c + 3), zt + 3]]])
        w = (mf.Manifold.extrude(tri, 300).translate([0, 0, -150]).rotate([90, 0, 90])
             .rotate([0, 0, ang]).translate([jp[0], jp[1], 0]))
        joint_slot = joint_slot + w

def post_tip(p):
    return g('rim_z') + g('rim_inner_lip_setback') if p[4] else p[3]
def post_add(p):
    tip = post_tip(p)
    m = cyl(p[0], p[1], tip, p[2], 40) ^ (outer + cyl(p[0], p[1], tip, p[2] + 1, max(0, g('rim_z') - tip) + 1))
    if p[5] is not None:
        dx, dy = p[5] - p[0], p[6] - p[1]; ln = float(np.hypot(dx, dy)); t = g('post_rib_t')
        rb = g('rim_z') + g('rim_inner_lip_setback')
        rib = (mf.Manifold.cube([ln + 1.5, t, 40]).translate([0, -t / 2, 0])
               .rotate([0, 0, float(np.degrees(np.arctan2(dy, dx)))]).translate([p[0], p[1], rb]))
        m = m + (rib ^ outer)
    return m
def post_cut(p):
    return cyl(p[0], p[1], post_tip(p) - 1, g('post_hole_d'), g('post_hole_depth') + 1)

def oval(L, W, n=2.0):
    t = np.radians(np.arange(FN) * 360.0 / FN)
    c, s_ = np.cos(t), np.sin(t)
    pts = np.c_[L / 2 * np.sign(c) * np.abs(c) ** (2 / n), W / 2 * np.sign(s_) * np.abs(s_) ** (2 / n)]
    return mf.CrossSection([pts.tolist()])
def place(c, b):
    return c.rotate(b[4]).translate([b[0], b[1]])
bc = g('button_clearance')
def button_hole(b):
    return extrude(place(oval(b[2] + 2 * bc, b[3] + 2 * bc, b[6]), b), -1, 45)
def button_ridge(b):
    L, W = b[2] + 2 * bc, b[3] + 2 * bc
    top = b[5] + g('button_ridge_offset')
    ring = oval(L + 0.4, W + 0.4, b[6]) - oval(L - 2 * g('button_ridge_w'), W - 2 * g('button_ridge_w'), b[6])
    return extrude(place(ring, b), top - g('button_ridge_t'), g('button_ridge_t')) ^ outer
def button_ring(b):
    rw = g('button_ring_wall')
    return extrude(place(oval(b[2] + 2 * (bc + rw), b[3] + 2 * (bc + rw), b[6]), b), g('button_ring_bottom_z'), 30) ^ outer

outline = cs(G['cover_outline'])
def outline_2d(inset):
    return offset(outline, -inset)
lip, gw = g('rim_outer_lip'), g('rim_groove_w')
lip_zone = mf.Manifold.cube([600, 600, 100]).translate([g('rim_inner_lip_from_x'), -300, -50])
chamfer_zone = mf.Manifold.cube([600, 600, 100]).translate([g('rim_inner_lip_from_x') - 600, -300, -50])
rim_groove = extrude(outline_2d(lip) - outline_2d(lip + gw), g('rim_z') - 1, g('rim_groove_depth') + 1) ^ lip_zone
st, cs0, wt = 0.25, g('rim_chamfer_start'), g('wall_t')
rim_chamfer = None
for i in range(int(np.ceil((1 + wt - cs0) / st))):
    z0 = g('rim_z') - 1 + i * st
    lay = extrude(outline_2d(cs0 + max(0, z0 + st - g('rim_z'))) - outline_2d(wt + 0.3), z0, st + 0.01)   # wall band only
    rim_chamfer = lay if rim_chamfer is None else rim_chamfer + lay
rim_chamfer = rim_chamfer ^ chamfer_zone
rim_cut = rim_groove + (extrude(outline_2d(lip + gw), g('rim_z') - 1, g('rim_inner_lip_setback') + 1) ^ lip_zone) + rim_chamfer

bu, bl = D['button_upper'], D['button_lower']
posts = [D['post_logo_side'], D['post_arm_tip']]
if part != 'test_slice':
    posts += [D['post_lcd_top'], D['post_lcd_bottom']]

add = (body_mesh - rim_cut) + window_a_add + joint_rib + button_ring(bu) + button_ring(bl)
for p in posts:
    add = add + post_add(p)
cut = window_a_cut + joint_slot + rim_groove + rim_chamfer + button_hole(bu) + button_hole(bl)
for p in posts:
    cut = cut + post_cut(p)
cover = (add - cut) + button_ridge(bu) + button_ridge(bl)
if part == 'test_slice':
    sx = g('slice_x')
    cover = cover ^ mf.Manifold.cube([120, 140, 50]).translate([-sx - 120, -70, -10])

m = cover.to_mesh()
t = trimesh.Trimesh(m.vert_properties[:, :3], m.tri_verts, process=True)
os.makedirs(os.path.dirname(out), exist_ok=True)
t.export(out)
parts = t.split(only_watertight=False)
print(f'{out}: {len(t.faces)} triangles, watertight {t.is_watertight}, volume {t.volume:.1f} mm3, pieces {len(parts)}')
