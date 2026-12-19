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

The opening at the face, scaled so the narrow end matches the 9/32 in (7.1 mm) tape measurement.
This is the four-edge fit of the scanned hole, grown 2.2 mm all round. The scanner read the hole about 2 mm small along each edge.
Corners in the scan frame (x, y):
left-bottom (49.86, -7.92), left-top (63.03, 8.70), tip-top (98.20, -10.85), tip-bottom (97.61, -17.97).

Edges: left end 21.2, top 40.2, narrow end 7.1, bottom 48.8 mm.

The edge on the button side was damaged when the old lens came out. The narrow end is undamaged and is the reference.
See `window-a-outline.png`.
