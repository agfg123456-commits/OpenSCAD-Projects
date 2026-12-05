# L-shaped woven corner-shelf basket

Source: `corner_shelf_basket.scad` (OpenSCAD; the Customizer works). Print files are in `3mf/` and `stl/` (same geometry), images in `renders/basket_*.png`.

## Size
- Shelf: 20" x 20" L with 10" arms. The basket stays 3 mm inside each edge (`side_clearance`).
- Outside: 474 x 474 mm, arms 248 mm wide, 165.1 mm (6.5") tall, straight walls.
- Shelf posts: the 5 round posts (1 1/8") at the outside corners of the L are inside the 20"/10" measurements. The two end pieces sit 28 mm in from the shelf edge to clear them, and the back-right corner has a rounded notch around its post. About 2.4 mm clearance at every post.
- Inside: about 237 mm across each arm (with the 2.4 mm core wall).

## Pieces
Looking down at the shelf, as in the sketch:

```
+-------------- 20" --------------+
|          :          :          |
|    p1    :    p2    :    p3    |
|          :          :          |
+----------------+....:..........|
                 |       p4      |
                 |...............|
                 |       p5      |
                 +---------------+
```

| File | What | Footprint |
|---|---|---|
| `basket_p1` | left end, with handle | 167 x 248 mm |
| `basket_p2` | back middle, holds the inside corner | 139 x 251 mm |
| `basket_p3` | back-right corner, notched around the post | 167 x 251 mm |
| `basket_p4` | front arm, middle | 248 x 97 mm |
| `basket_p5` | front end, with handle | 248 x 126 mm |
| `basket_keys_wall` | 7 long wall keys | 204 x 164 mm |
| `basket_keys_floor` | 12 flat bow-tie floor keys | 218 x 83 mm |
| `basket_joint_test` | coupon to check both key fits first | 67 x 110 mm |

p1 and p5 are unchanged from the first five-piece version (only their position moved), so an end that is already printed is still good. p2 and p4 are each 28 mm shorter to make room for the posts.

Every piece has one side of 167 mm or less, so it fits on the P1S plate with room to spare, clear of the 18 x 28 mm wipe area Bambu Studio blocks off in the front-left corner.

3MF: one file per part in `3mf/`, each centred on a 256 mm bed. `basket_all_parts.3mf` holds all eight parts as separate named objects in a row. In Bambu Studio, press Arrange or drag each one onto its own plate.

## Printing (PLA, P1S)
- Print the pieces upright, as exported (floor on the bed). No supports: the weave's undersides are capped at 45 degrees.
- A 0.6 mm elephant-foot chamfer is already in the model. A brim isn't needed, but now there is room for one if a piece lifts.
- Full slicer settings: see `PRINT_PROFILE.md` (0.2 mm layers, 3 walls, 15% gyroid, no supports, seam painted onto the cut end faces).
- The top edge of each handle opening is a bridge of about 85 mm. Bambu Studio's default bridging handles it; a little sag is hidden behind the rope frame.
- Keys print flat, as exported.
- Print the joint test first. Wall keys should slide in by hand (`key_tol`, 0.2 mm per side). Floor keys should press in snugly (`floor_key_tol`, 0.1 mm per side). Adjust and re-export if needed.

## Assembly
1. Lay all five pieces upside down in their places. Press the bow-tie keys into the pockets across each floor seam: 3 on each seam (p1|p2, p2|p3, p4|p5 and across the p2/p3 to p4 seam). They sit 0.2 mm below the bottom, so nothing sticks out.
2. Turn the basket upright and slide the 7 long keys down into the wall sockets from the top. They finish flush with the rim.
3. Optional: a drop of CA glue in each pocket and socket makes it permanent. Without glue it can be taken apart again.

The inside floor is completely flat. The only things inside are the slim joint posts where the seams meet the walls.

## Useful parameters
`mirror_L` (notch on the other side), `side_clearance`, `height_in`, `core_wall`, `texture_depth`, `handles`, `handle_width`/`handle_height`, weave sizes. `quality="draft"` gives a fast preview.
