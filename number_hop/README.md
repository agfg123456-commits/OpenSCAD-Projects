# Number Hop 0-50 (T-track version)

![assembled](renders/assembled.png)

Two-layer boards with a captive T-track. Based on the Number Hop V6 prototype,
with these changes:

- Ten press-fit dowels per board line the top up with the bottom.
- A removable end cap covers the joint sockets after 50 and closes the track.
- The bunny, ladybug and apple pegs moved so they no longer hit the tick marks.
- Joint tabs sit 0.2 mm lower so neighbouring boards lie flat.

## Print

Filaments: 1 white, 2 green, 3 black, 4 red. The process profiles in
`../number_line/profiles/` work here too. No supports.

| Plate in `3mf/` | Contents |
|---|---|
| `press_fit_gauge` | one pin and five hole sizes; print this first |
| `characters` | frog, car, bunny, ladybug, apple (face down) |
| `bottoms_0-30`, `bottoms_31-50` | bottom layers with pins, end cap |
| `tops_0-30`, `tops_31-50` | lids with numbers |

## Dowel fit

Boards use the 5.0 hole. Press the gauge pin into each hole. If a different one
feels best, set **X-Y hole compensation** on the *tops* plates:

| Best hole | 4.9 | 5.0 | 5.1 | 5.2 | 5.3 |
|---|---|---|---|---|---|
| Compensation (mm) | -0.05 | 0 | 0.05 | 0.10 | 0.15 |

Or change `dowel_af` in `Regua_T.scad` and rebuild. If a fit is still loose, put
a tiny drop of super glue in the hole, not on the pin or near the track.

## Extend to 100

    ./build.py --start 51 --end 100

Lift off the end cap, join the new boards, and put the cap back after 100.
Needs OpenSCAD and the Nunito Bold font.

**Safety:** small parts, a choking hazard for children under 3.
