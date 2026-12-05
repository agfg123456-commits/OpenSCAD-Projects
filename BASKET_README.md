# L-shaped woven corner-shelf basket

Source: `corner_shelf_basket.scad` (OpenSCAD; the Customizer works). Print files are in `3mf/` and `stl/` (same geometry), images in `renders/basket_*.png`.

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
| `basket_keys.stl` | 4 long wall keys + 6 flat bow-tie floor keys | 239 x 164 mm |
| `basket_joint_test.stl` | coupon to check both key fits first | 67 x 110 mm |

3MF: `3mf/basket_A_left_arm.3mf`, `basket_B_corner.3mf`, `basket_C_front_arm.3mf`, `basket_keys.3mf` and `basket_joint_test.3mf`, one per plate, each centred on a 256 mm bed. `basket_all_parts.3mf` holds all five as separate named objects, laid out in a row; in Bambu Studio press Arrange, or drag each one onto its own plate.

## Printing (PLA, P1S)
- Print the pieces upright, as exported (floor on the bed). No supports: the weave's undersides are capped at 45 degrees.
- There is no room for a brim, so clean the plate well. A 0.6 mm elephant-foot chamfer is already in the model.
- Suggested: 0.2 mm layers, 3 walls, 15% gyroid infill, 4 top and bottom layers.
- The top edge of each handle opening is a bridge of about 85 mm. Bambu Studio's default bridging handles it; a little sag is hidden behind the rope frame.
- Keys print flat, as exported.
- Print the joint test first. Wall keys should slide in by hand (`key_tol`, 0.2 mm per side). Floor keys should press in snugly (`floor_key_tol`, 0.1 mm per side). Adjust and re-export if needed.

## Assembly
1. Turn the pieces upside down and butt B against A. Press three bow-tie keys into the pockets across the floor seam. They sit 0.2 mm below the bottom, so nothing sticks out.
2. Do the same for B and C.
3. Turn the basket upright and slide the long keys down into the four wall sockets from the top. They finish flush with the rim.
4. Optional: a drop of CA glue in each pocket and socket makes it permanent. Without glue it can be taken apart again.

The inside floor is completely flat. The only things inside are the four slim joint posts where the seams meet the walls.

## Useful parameters
`mirror_L` (notch on the other side), `side_clearance`, `height_in`, `core_wall`, `texture_depth`, `handles`, `handle_width`/`handle_height`, weave sizes. `quality="draft"` gives a fast preview.
