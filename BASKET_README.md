# L-shaped woven corner-shelf basket

Source: `corner_shelf_basket.scad` (OpenSCAD; the Customizer works). STLs are in `stl/`, images in `renders/basket_*.png`.

## Size
- Shelf: 20" x 20" L with 10" arms. The basket stays 3 mm inside each edge (`side_clearance`).
- Outside: 502 x 502 mm, arms 248 mm wide, 165.1 mm (6.5") tall, straight walls.
- Inside: about 237 mm across each arm (with the 2.4 mm core wall).

## Parts (all fit the 256 x 256 P1S bed)
| File | What | Footprint |
|---|---|---|
| `basket_left.stl` | A: left arm, with handle | 251 x 248 mm |
| `basket_corner.stl` | B: back-right corner | 251 x 251 mm |
| `basket_front.stl` | C: front arm, with handle | 248 x 251 mm |
| `basket_keys.stl` | 4 long wall keys + 4 short floor keys | 168 x 164 mm |
| `basket_joint_test.stl` | small coupon to check key fit first | 43 x 38 mm |

## Printing (PLA, P1S)
- Print the pieces upright, as exported (floor on the bed). No supports: the weave's undersides are capped at 45 degrees.
- There is no room for a brim, so clean the plate well. A 0.6 mm elephant-foot chamfer is already in the model.
- Suggested: 0.2 mm layers, 3 walls, 15% gyroid infill, 4 top and bottom layers.
- The top edge of each handle opening is a bridge of about 85 mm. Bambu Studio's default bridging handles it; a little sag is hidden behind the rope frame.
- Keys print flat, as exported.
- Print `basket_joint_test.stl` first. If the key is too tight or too loose, change `key_tol` (default 0.2 mm per side) and re-export.

## Assembly
1. Stand B and A side by side and slide a long key down into each of the two wall sockets on that seam, from the top. Drop two short keys into the floor pads.
2. Repeat for B and C.
3. Keys sit flush with the rim. A drop of CA glue makes the basket permanent; without glue it can be taken apart again.

## Useful parameters
`mirror_L` (notch on the other side), `side_clearance`, `height_in`, `core_wall`, `texture_depth`, `handles`, `handle_width`/`handle_height`, weave sizes. `quality="draft"` gives a fast preview.
