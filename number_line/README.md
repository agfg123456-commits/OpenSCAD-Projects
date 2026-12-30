# Hopping number line 0-50

![assembly](renders/assembly.png)

Five boards that join with hidden puzzle knobs (918 mm in total), plus five
characters that hop along the channel and drop into the hole at each number.

| Part | Size | Print |
|---|---|---|
| Board 1 (0-10) | 198 x 50 mm | face up, no supports |
| Boards 2-5 | 189 x 50 mm incl. knobs | face up, no supports |
| 5 tokens | about 15 mm | face up, no supports |
| 5 pegs | 5.6 mm dia. | wide end down, use a brim |

**Multi-colour (Bambu Studio):** open the plates in `3mf/` one at a time.
Choose your own printer, and load filament 1 white, 2 green, 3 black, 4 red.
Accept those colours if a colour-matching window appears. If the prime tower
overlaps a part, drag it to the empty strip at the front.

| Plate | Contents |
|---|---|
| `plate1_test_boards_0-20_frog` | boards 0-10 and 11-20, frog, one peg: check the fit first |
| `plate2_boards_21-50` | the other three boards |
| `plate3_characters` | car, bunny, ladybug, apple, four pegs |

Print profiles for A1, P1S/X1 and P2S (0.4 mm nozzle) are in `profiles/`:
File > Import > Import Configs, then pick "Number line 0.20mm" as the process.

`./make_3mf.py` regenerates both folders from `stl/`. For other slicers, import
all `stl/<part>_*.stl` files together as one object with multiple parts.

**Single extruder:** set `inlay_gap = 0.15`, rebuild, print each colour
separately and glue the pieces into their recesses.

**Assembly:** glue the peg's thin end into the hole under the token. Lower the
sockets of one board over the knobs of the next.

Tight or loose joints: adjust `joint_gap`. Longer or shorter line: set
`max_number` (10-100). Rebuild the 0-50 set with `./build.sh`.

**Safety:** the tokens are small parts and a choking hazard for children under 3.
