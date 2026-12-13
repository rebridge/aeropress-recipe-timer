"""Writes the socketed Raspberry Pi Pico 2 W footprint (two 1x20 female headers).

Origin is pin 1. USB end points to -X. Pins 1-20 run along +X at Y=0,
pins 21-40 run back along the row at Y=-17.78 (top view, Pico face up).
"""
import sys, uuid
P = 2.54
ROW = 17.78
out = []
u = lambda: str(uuid.uuid4())
out.append('(footprint "RaspberryPi_Pico_Socketed" (version 20221018) (generator pcbnew)')
out.append('  (layer "F.Cu")')
out.append('  (descr "Raspberry Pi Pico / Pico W / Pico 2 / Pico 2 W plugged into two 1x20 2.54 mm female headers (17.78 mm apart). USB end toward -X.")')
out.append('  (tags "Raspberry Pi Pico 2 W socket female header")')
out.append(f'  (fp_text reference "U1" (at 24.13 -14.6) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))) (tstamp {u()}))')
out.append(f'  (fp_text value "Pico2W" (at 24.13 -6.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))) (tstamp {u()}))')
# Pico outline: 51 x 21 mm. Pin 1 is 1.37 mm from the USB edge and 1.61 mm from the side.
x0, x1 = -1.37, 49.63
y0, y1 = -ROW - 1.61, 1.61
def rect(layer, a, b, c, d, w):
    for (sx, sy, ex, ey) in [(a, b, c, b), (c, b, c, d), (c, d, a, d), (a, d, a, b)]:
        out.append(f'  (fp_line (start {sx:.3f} {sy:.3f}) (end {ex:.3f} {ey:.3f}) (stroke (width {w}) (type solid)) (layer "{layer}") (tstamp {u()}))')
rect("F.Fab", x0, y0, x1, y1, 0.1)
rect("F.SilkS", x0 - 0.12, y0 - 0.12, x1 + 0.12, y1 + 0.12, 0.12)
# Courtyard covers only the two socket strips: the Pico itself sits 8.5 mm up,
# so short parts (R1) may go underneath it.
rect("F.CrtYd", -1.27 - 0.25, -1.27 - 0.25, 19 * P + 1.27 + 0.25, 1.27 + 0.25, 0.05)
rect("F.CrtYd", -1.27 - 0.25, -ROW - 1.27 - 0.25, 19 * P + 1.27 + 0.25, -ROW + 1.27 + 0.25, 0.05)
# USB connector (micro-USB sticks out ~1.3 mm past the Pico edge)
rect("F.Fab", x0 - 1.3, -ROW / 2 - 4, x0, -ROW / 2 + 4, 0.1)
cy = -ROW / 2
out.append(f'  (fp_text user "USB" (at {x0 + 6.4:.2f} {cy:.2f} 90) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))) (tstamp {u()}))')
out.append(f'  (fp_line (start {x0 + 4.8:.2f} {cy:.2f}) (end {x0 + 1.4:.2f} {cy:.2f}) (stroke (width 0.2) (type solid)) (layer "F.SilkS") (tstamp {u()}))')
out.append(f'  (fp_line (start {x0 + 1.4:.2f} {cy:.2f}) (end {x0 + 2.6:.2f} {cy - 1.0:.2f}) (stroke (width 0.2) (type solid)) (layer "F.SilkS") (tstamp {u()}))')
out.append(f'  (fp_line (start {x0 + 1.4:.2f} {cy:.2f}) (end {x0 + 2.6:.2f} {cy + 1.0:.2f}) (stroke (width 0.2) (type solid)) (layer "F.SilkS") (tstamp {u()}))')
out.append(f'  (fp_text user "Raspberry Pi Pico 2 W" (at 26 {cy - 1.2:.2f}) (layer "F.SilkS") (effects (font (size 1.2 1.2) (thickness 0.18))) (tstamp {u()}))')
out.append(f'  (fp_text user "this side up, USB to the left" (at 26 {cy + 1.0:.2f}) (layer "F.SilkS") (effects (font (size 0.9 0.9) (thickness 0.14))) (tstamp {u()}))')
# pin 1 marker (silk triangle-ish dot outside the outline)
out.append(f'  (fp_circle (center 0 {y1 + 0.9:.2f}) (end 0.3 {y1 + 0.9:.2f}) (stroke (width 0.3) (type solid)) (fill solid) (layer "F.SilkS") (tstamp {u()}))')
for n in range(1, 41):
    if n <= 20:
        x, y = (n - 1) * P, 0
    else:
        x, y = (40 - n) * P, -ROW
    shape = "rect" if n == 1 else "oval"
    out.append(f'  (pad "{n}" thru_hole {shape} (at {x:.2f} {y:.2f}) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask") (tstamp {u()}))')
out.append(')')
open(sys.argv[1], "w").write("\n".join(out) + "\n")
