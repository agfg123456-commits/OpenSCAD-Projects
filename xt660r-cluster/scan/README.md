> **Orientation note.** Everything in this folder made before the mirror fix (the reference STLs,
> the window corner coordinates below and the window drawings) was in the scan frame, which is the
> cover's mirror image. The reference STLs and the model data have since been mirrored back to the
> real orientation (seen from the front, the indicator arm points left). The window drawings
> `window-a-*.png` still show the window mirrored; their edge lengths are correct.

# Cover scan references

Both files are in the same frame (mm), aligned to each other:

- `cover-outside-ref.stl`: outside face, from Speedo-Top.stl. Turntable removed, 200k faces.
- `cover-inside-ref.stl`: inside, from SpeedoBottom.stl. Flipped and aligned onto the outside scan, 200k faces.
- `inside-to-outside-transform.npy`: 4x4 transform applied to the inside scan after flipping it (y and z negated).

Frame: X runs along the cover's length, Z up, the table at about Z = 0.
The main top face is at Z ≈ 27.4. The LCD lens surface is at Z ≈ 22.8.

Measured from the aligned pair:
- Top skin thickness: about 2.3–2.4 mm
- LCD flat floor: 54.1 × 32.4 mm (tape measure gave 55.6 × 31.8)
- Rim to top face: 23.8 mm (15/16 in, tape measure). The scans read about 26.5 because the turntable blended into the bottom edge, so trim that extra.

`section-check.png`: cross-section through the LCD area (red = outside, green = inside).

## Window A (indicator lens opening)

The opening at the face. Edge directions come from the scan. Edge positions are fitted to tape measurements
(narrow end 9/32 in, button end 11/16 to 3/4 in, long edges 1 3/4 and 1 9/16 in). Every edge lands within about 1/16 in of the measurement.
Corners in the scan frame (x, y):
button-end bottom (51.64, -7.52), button-end top (63.65, 7.65), narrow-end top (96.98, -10.89), narrow-end bottom (96.48, -16.95).

Edges: button end 19.3, shorter long edge 38.1, narrow end 6.1, longer long edge 45.8 mm.
The scanner read the hole about 1 to 1.5 mm small on each edge, because it picked up the sloped inner edge.
See `window-a-outline.png`.
