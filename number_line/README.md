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

**Multi-colour:** select all `stl/board1_0-10_*.stl` files, import them together
as one object with multiple parts, and give each part its filament. The same
goes for each token. `peg_print_5.stl` is one peg; print five.

**Single extruder:** set `inlay_gap = 0.15`, rebuild, print each colour
separately and glue the pieces into their recesses.

**Assembly:** glue the peg's thin end into the hole under the token. Lower the
sockets of one board over the knobs of the next.

Tight or loose joints: adjust `joint_gap`. Longer or shorter line: set
`max_number` (10-100). Rebuild the 0-50 set with `./build.sh`.

**Safety:** the tokens are small parts and a choking hazard for children under 3.
