# XT660R cluster top cover

A replacement top cover for the Yamaha XT660R instrument cluster, rebuilt from 3D scans of the
cover from a compatible aftermarket cluster.

## Files

| File | What it is |
|---|---|
| `xt660r_cover.scad` | The model. Settings at the top: which part to make, rim, screw posts, buttons, lens pocket. |
| `cover_outline.scad` | Outline of the cover at the rim, used for the rim groove. Generated. |
| `cover_data.scad` | Geometry measured from the scans (window outline, posts, buttons). Generated, don't edit by hand. |
| `meshes/cover_body.stl` | The cleaned, hollow cover body rebuilt from the scans (whole cover). |
| `meshes/cover_outer.stl` | The same outer shape, filled solid. Keeps added features inside the cover. |
| `meshes/*_slice.stl` | Both meshes cut down to the test-slice area (faster to render). |
| `scan/` | Cleaned scan references, measurements and drawings. |
| `tools/` | Scripts that cleaned and aligned the scans and wrote `cover_data.scad`. |
| `measurement-guide.html` | The photo and measurement guide. |
| `prints/xt660r_test_slice.stl` | Ready-to-print test slice (rendered from the .scad with default settings). |
| `prints/lens_a_outline.dxf` | Indicator acrylic outline (2 mm acrylic, 1.5 mm overlap). |

## Making the parts

Open `xt660r_cover.scad` in OpenSCAD and set `part`:

- `test_slice`: the arm, the button area and two screw posts. Print this first to check the fit.
- `full`: the whole cover.
- `lens_a`: flat outline of the indicator acrylic. Render (F6), then export as DXF or SVG.

From the command line:

```
openscad -o test_slice.stl -D 'part="test_slice"' xt660r_cover.scad
openscad -o lens_a.dxf     -D 'part="lens_a"'     xt660r_cover.scad
```

Use OpenSCAD 2024 or newer if you can (Preferences → Advanced → Backend: Manifold): it renders in
seconds. Version 2021 works but takes several minutes.

## Printing the test slice (PETG)

- Rim down on the bed, supports inside (tree supports), 0.2 mm layers, 4 walls.
- Check: rim sits flat on the bottom half, both screw posts line up, rubber buttons drop in and
  click, the acrylic (or a 2 mm card stand-in) sits flat in the window pocket.

## Orientation

Seen from the front, the indicator arm points to -X (left), the logo is at the top and the curve
under the arm is at the bottom. (Early versions were mirrored; fixed.)

## What's measured, and from where

- Cover height (rim to top face): about 24.5 mm. Tape measure 15/16 in.
- Top skin 2.4 mm, side walls 3.5 mm, side wall draft 2.3°.
- Rim: 1.4 mm outer lip, 1.4 mm groove going 3.6 mm up, inner lip set back 2.1 mm (all adjustable in the [Rim] settings).
- Window A opening: fitted to tape measurements (see `scan/README.md`).
- Screw posts and buttons: from the inside scan. Button holes have a 1 mm ridge (1 mm in from the
  hole outline), flat, its top level with the lowest point of the hole edge; the rubber clips onto it.
  The indicator window has straight sides, no bevel.

## Not done yet

- The 6-cell light divider behind window A needs the LED / light-tube positions from the OEM
  housing.
- Logo recess, key window and LCD window still have the scanned Chinese shapes. Next step: redesign
  them for the logo disc, key acrylic and clear LCD acrylic.
