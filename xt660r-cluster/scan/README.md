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
- Rim to top face: about 26.5 mm. Not confirmed yet: a tape measure gave 23.8.

`section-check.png`: cross-section through the LCD area (red = outside, green = inside).
