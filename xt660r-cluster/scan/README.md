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

Front opening, a 4-sided shape fitted to the scan (area 354 mm², scanned hole 356 mm²).
Corners in the scan frame (x, y):
bottom-left (53.83, -6.49), top-left (63.60, 5.84), tip-top (95.87, -12.10), tip-bottom (95.61, -15.28).

Edges: left end 15.7, top 36.9, tip 3.2, bottom 42.7 mm.

Border: a sloped strip about 2.1 mm wide (1.6 to 2.7 mm), measured at the undamaged narrow tip end.
The edge on the button side was damaged when the old lens came out. Design the border at a uniform 2.1 mm all round.
See `window-a-outline.png`.
