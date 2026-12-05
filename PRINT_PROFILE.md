# Bambu Studio process profile: woven basket, Overture PLA, P1S 0.4 mm

Start from the system preset **0.20mm Standard @BBL** for your P1S, change only the values below, and save it as a user preset ("Basket - Overture PLA"). Filament settings (temperatures, fan, max volumetric speed) stay as you have them.

Why these values: the outside is a 3 mm-deep weave with 45 degree undersides, every wall changes direction constantly, and the joints need accurate sizes. So the outer wall runs slower with gentler acceleration, the overhangs get slowed down automatically, and dimensional settings are tuned for the key sockets. Everything else runs at normal P1S speed.

## Before the first print (once per spool type)
1. Calibration menu > **Flow Dynamics** (pressure advance) for Overture PLA, and save the K value to the filament.
2. Calibration menu > **Flow Rate** (pass 1 and 2), and save it to the filament.
3. Print `basket_joint_test.3mf` **with this same profile**. Wall key: slides in by hand. Floor key: presses in snug. If either is off, change `key_tol` / `floor_key_tol` in the .scad file, not the slicer.

## Quality tab
| Setting | Value | Why |
|---|---|---|
| Layer height | **0.20 mm** | 0.16 mm makes the weave undersides a little smoother, at about 25% more time |
| Initial layer height | 0.20 mm | |
| Line widths | leave defaults (0.42 outer / 0.45 others) | |
| Seam position | **Aligned**, then use **seam painting** (see below) | hides the seam completely |
| Wall generator | **Arachne** | handles the constantly changing wall thickness of the weave |
| Precise wall | **On** | tighter outer size, better joint fit |
| Elephant foot compensation | **0.10 mm** | the model already has a 0.6 mm chamfer at the base |
| X-Y hole / contour compensation | 0 / 0 | key fit is set in the model |
| Thick bridges | **On** | the top of each handle opening is an 85 mm bridge |
| Ironing | Off | |

**Seam painting:** select a piece, press **P** (seam painting) and paint a vertical strip on one of the flat **cut end faces**, where the piece butts against its neighbour. The seam then hides inside the joint instead of zig-zagging through the weave. p1 and p5 have one cut face each; p2, p3 and p4 have two (paint either).

## Strength tab
| Setting | Value | Why |
|---|---|---|
| Wall loops | **3** | the 2.4 mm smooth core becomes solid wall; the weave gets perimeters plus infill |
| Top shell layers | 5 | floor is 2.8 mm (14 layers): 4 bottom + 5 top + light infill |
| Bottom shell layers | 4 | |
| Top surface pattern | Monotonic line | clean inside floor |
| Sparse infill density | **15%** | |
| Sparse infill pattern | **Gyroid** | even strength in every direction inside the thick weave bumps |

## Speed tab
| Setting | Value | Default |
|---|---|---|
| Initial layer | **40 mm/s** | 50 |
| Initial layer infill | **80 mm/s** | 105 |
| Outer wall | **120 mm/s** | 200 |
| Inner wall | 200 mm/s | 300 |
| Sparse infill | 250 mm/s | 270 |
| Internal solid infill | 200 mm/s | 250 |
| Top surface | 150 mm/s | 200 |
| Gap infill | 150 mm/s | 250 |
| Bridge (external) | **30 mm/s** | 50 |
| Slow down for overhangs | **On** (keep the default overhang speeds) | |
| Travel | 500 mm/s | |

Acceleration:
| Setting | Value | Default |
|---|---|---|
| Normal printing | 8000 mm/s² | 10000 |
| Outer wall | **3000 mm/s²** | 5000 |
| Inner wall | 5000 mm/s² | |
| Top surface | 2000 mm/s² | |
| Initial layer | 500 mm/s² | |
| Travel | 10000 mm/s² | |

Your filament's max volumetric speed still caps everything, so these speeds are safe even if your Overture limit is lower.

## Support tab
**Support: Off.** The model is designed to need none: the weave undersides are capped at 45 degrees, the rim lip is chamfered, the sockets are vertical, and the floor-key pockets and the handle tops bridge. If Bambu Studio offers to add support, decline.

## Others tab
| Setting | Value |
|---|---|
| Skirt loops | 0 |
| Brim type | **No brim** (switch to **Mouse ear** for a piece only if its corners lift) |
| Prime tower | Off |
| Print sequence | By layer |
| Spiral vase | Off |

## Plates and placement
- One basket piece per plate, standing upright as exported (floor down). Press **Arrange** and it will keep clear of the front-left wipe area.
- Textured PEI plate, washed with dish soap and water first. PLA needs no glue on textured PEI.
- Print order suggestion: joint test, then p2 (it holds the inside corner, so check it fits p1/p3/p4 early), then the rest.

## Keys (separate plates)
- **Wall keys** (`basket_keys_wall`): same profile, but right-click the object > **Sparse infill density 100%**. They are only 6.5 mm thick and need to be solid.
- **Floor keys** (`basket_keys_floor`): same profile. At 1.6 mm thick they come out solid anyway.
