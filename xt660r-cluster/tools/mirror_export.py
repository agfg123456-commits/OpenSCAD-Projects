"""Copy the scan-frame results into the repo in the real orientation.

The scan cleanup (clean_scan.py) laid the outside scan flat with an in-plane
rotation that was a reflection, so the scan frame is the cover's mirror image.
Everything written to the repo is mirrored back here: X -> -X.
Usage: mirror_export.py <scratch dir with scan-frame outputs>
"""
import sys, os, numpy as np, trimesh, shapely.geometry as sg
from skimage import measure
src = sys.argv[1]; repo = os.path.join(os.path.dirname(__file__), '..')
def mirror_mesh(m):
    m = m.copy(); m.vertices[:, 0] *= -1; m.invert(); return m
for a, b in [('body_fixed.stl', 'meshes/cover_body.stl'), ('outer_fixed.stl', 'meshes/cover_outer.stl'),
             ('body_slice.stl', 'meshes/cover_body_slice.stl'), ('outer_slice.stl', 'meshes/cover_outer_slice.stl'),
             ('top_ref.stl', 'scan/cover-outside-ref.stl')]:
    m = mirror_mesh(trimesh.load(os.path.join(src, a)))
    m.export(os.path.join(repo, b)); print(b, len(m.faces), 'watertight', m.is_watertight)
# inside reference: aligned full-res inside scan, decimated
import fast_simplification
B = trimesh.load(os.path.join(src, 'bot_full_aligned4.stl'))
v, f = fast_simplification.simplify(B.vertices, B.faces, target_reduction=1 - 200000 / len(B.faces))
mirror_mesh(trimesh.Trimesh(v, f)).export(os.path.join(repo, 'scan/cover-inside-ref.stl'))
# rim outline
# rim outline is now written by body2.py (straight wall lines); keep the old pixel outline only as a fallback
M = np.load(os.path.join(src, 'footprint.npy')); res = 0.25; x0, y0 = -80, -55
c = max(measure.find_contours(np.pad(M, 1).astype(float), 0.5), key=len) - 1
P = np.c_[x0 + (c[:, 1] + .5) * res, y0 + (c[:, 0] + .5) * res]; P[:, 0] *= -1
poly = sg.polygon.orient(sg.Polygon(P).buffer(0).simplify(0.08), 1.0)
pts = np.array(poly.exterior.coords)[:-1]
with open(os.path.join(repo, 'cover_outline.scad'), 'w') as fh:
    fh.write('// Generated from the outside scan: outline of the cover at the rim (mm). Do not edit by hand.\n')
    fh.write('cover_outline = [' + ', '.join(f'[{x:.3f}, {y:.3f}]' for x, y in pts) + '];\n')
print('outline points', len(pts))
