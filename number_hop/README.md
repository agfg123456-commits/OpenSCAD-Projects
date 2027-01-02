# Number Hop 0-50 (T-track version)

![assembled](renders/assembled.png)

Two-layer boards with a captive T-track. Based on the Number Hop V6 prototype,
with these changes:

- Ten press-fit dowels per board line the top up with the bottom.
- A removable end cap covers the joint sockets after 50 and closes the track.
- The bunny, ladybug, apple and rocket pegs moved so they no longer hit the tick marks.
- Joint tabs sit 0.2 mm lower so neighbouring boards lie flat.

## Print

Filaments: 1 white, 2 green, 3 black, 4 red. The process profiles in
`../number_line/profiles/` work here too. No supports.

| Plate in `3mf/` | Contents |
|---|---|
| `press_fit_gauge` | one pin and five hole sizes, to check the dowel fit |
| `characters_face_only` | frog, car, bunny, ladybug, apple, rocket: white bodies, colour only in the first 0.6 mm (fastest) |
| `characters_more_face_only` | penguin, panda, turtle, dinosaur, strawberry, watermelon, mushroom, football, same style |
| `characters` | frog, car, bunny, ladybug, apple, coloured all the way through |
| `bottoms_0-30`, `bottoms_31-50` | bottom layers with pins, end cap |
| `tops_fit4.9_0-30`, `tops_fit4.9_31-50` | lids with numbers |

## Dowel fit

The tops use the 4.9 hole, chosen with the printed gauge. Leave X-Y hole
compensation at 0. For another printer or filament, print the gauge again and
set `dowel_af` in `Regua_T.scad`, then rebuild. If a fit is loose, put a tiny
drop of super glue in the hole, not on the pin or near the track.

## Extend to 100

    ./build.py --start 51 --end 100

Lift off the end cap, join the new boards, and put the cap back after 100.
Needs OpenSCAD and the Nunito Bold font.

**Safety:** small parts, a choking hazard for children under 3.
