# Custom PCB: Pico 2 W carrier board (v1.0)

A small circuit board that replaces the breadboard. The Pico plugs into it (so you can
still pull it out), and the screen, knob and buzzer plug into labelled pins at the
front edge. It sits on the floor of the Hammond 1591CBK box, held up on four little
posts (standoffs).

| Top | Bottom (as seen from below) |
|---|---|
| ![Top of the board](images/board-top.png) | ![Bottom of the board](images/board-bottom.png) |

The board is black in the real thing if you pick black solder mask when you order.
These pictures are drawn from the exact files the factory gets.

## What's on it

- **U1, the Pico 2 W,** in two 20-pin female sockets. USB faces the left edge.
- **J2 OLED** (GND, VCC, SCL, SDA), **J3 ENCODER** (CLK, DT, SW, +, GND) and
  **J4 BUZZER** (GND, I/O, VCC). These are right-angle pins, so the cables leave
  sideways and stay low under the lid.
- **R1** (10 kΩ): a pull-up for the knob's button. The KY-040 usually doesn't have one.
- **C1, C2:** two capacitors that smooth the 3.3 V supply to the modules.
- **4 mounting holes** for M3 screws.

The wiring is the same as the breadboard, and the code doesn't change:

| Signal | Pico pin | Code |
|---|---|---|
| OLED SDA | 6 · GP4 | `Pin(4)` |
| OLED SCL | 7 · GP5 | `Pin(5)` |
| Encoder CLK | 14 · GP10 | `Pin(10)` |
| Encoder DT | 15 · GP11 | `Pin(11)` |
| Encoder SW | 16 · GP12 | `Pin(12)` |
| Buzzer I/O (active LOW) | 20 · GP15 | `Pin(15)` |
| 3.3 V to all modules | 36 · 3V3(OUT) | — |

Everything runs on 3.3 V. Nothing on the board touches VBUS or VSYS (5 V).

## Why it's shaped like this

- **Modules stay on the lid, the board goes on the floor.** The OLED sits behind its
  window, the encoder is held by its own nut, and the buzzer is under its grille. Each
  one connects with a short cable. This works with whatever modules you have, so their
  sizes and pin orders don't matter, and you can open the lid without unsoldering
  anything.
- **70 × 40 mm** clears the four lid-screw posts in the corners of the box, and fits
  JLCPCB's cheapest size tier (anything up to 100 × 100 mm).
- **Through-hole parts only,** so you can solder all of it with the Pinecil.
- **Two copper layers, ground on both.** Signals run on top, the 3.3 V supply on the
  bottom, and the rest of both layers is ground.

![How it sits in the box](images/box-fit.svg)

The box dimensions in that picture come from Hammond's drawing (inside about
113.5 × 58.5 × 35.9 mm). Hammond doesn't label everything on the drawing, so **do the
paper test fit below before you drill.**

## Ordering the boards (JLCPCB, step by step)

A PCB factory doesn't need KiCad. It needs **Gerber files**: one file per layer
(copper, solder mask, white printing, outline) plus a drill file. They're all zipped
together in [`fab/aeropress-timer-v1.0-gerbers.zip`](fab/aeropress-timer-v1.0-gerbers.zip).
That one file is all you upload.

1. Download the zip from GitHub. Don't unzip it.
2. Go to [jlcpcb.com](https://jlcpcb.com/), click **Order now** and upload the zip.
   After a few seconds you'll see a drawing of the board. Check that it's 70 × 40 mm
   and shows the "AEROPRESS TIMER" text.
3. Leave almost everything on its default. The settings that matter:

   | Setting | Choose | Why |
   |---|---|---|
   | Base material | FR-4 | Standard board material |
   | Layers | 2 | Detected from the files |
   | Dimensions | 70 × 40 mm | Detected from the files |
   | PCB qty | 5 | The minimum. Spares are handy if you mess one up |
   | PCB thickness | 1.6 mm | Standard |
   | PCB color | Black, or Green | Black matches the box. Green is the default and is never extra. If black adds a fee, green works just as well |
   | Silkscreen | White | Comes with the colour |
   | Surface finish | **HASL (lead-free)** | Easy to solder, no lead on the board |
   | Outer copper weight | 1 oz | Standard |
   | Remove order number | Leave the default | They may print a small order code somewhere on the board. That's fine |
   | **PCB Assembly** | **Off** | You'll solder the parts yourself |

4. Add to cart and check out. Pick the cheapest shipping you can wait for.

**Cost:** about $2–5 for five boards, plus shipping (usually more than the boards).
US orders may also add an import or tariff fee at checkout. The cart shows the real
total before you pay.

**Timing:** they make the boards in 1–3 days, then shipping takes 1–3 weeks
depending on the option you pick.

**PCBWay** works the same way: upload the same zip and pick the same settings.

**Before you order (optional but smart):**

- Look at the board drawing on the order page. If something looks wrong, stop and ask.
- Print [`fab/aeropress-timer-drill-template-1to1.pdf`](fab/aeropress-timer-drill-template-1to1.pdf)
  at **100 % / actual size** (turn off "fit to page"). Measure the 50 mm line: if it
  isn't 50 mm, the scale is off. Cut out the rectangle and lay it in the box. The
  cut-out is the board's outline. It should drop in flat between the corner posts, with
  its left end about 4 mm from the wall that will get the USB slot.

## Parts to buy

The full list with values is in [`fab/bom.csv`](fab/bom.csv) (opens as a spreadsheet).
Short version:

| Qty | Part | Notes |
|---|---|---|
| 2 | 1×20 female header, 2.54 mm | The Pico's sockets |
| 1 | Right-angle male header strip, 2.54 mm | Snap off 4 + 5 + 3 pins for J2, J3, J4 |
| 1 | 10 kΩ resistor, ¼ W | R1 |
| 1 | 100 nF ceramic capacitor (marked 104) | C1 |
| 1 | 10 µF ceramic capacitor (marked 106) | C2 |
| 4 | M3 nylon standoffs, 5–6 mm, female-female | |
| 8 | M3 × 6 mm screws | |
| 12 | Female-to-female jumper wires, 10–15 cm | Your kit doesn't have these |

All of these are a few dollars each from Adafruit, SparkFun, Digi-Key or Amazon. The
M2/M2.5 standoff kit in PARTS.md is too small for these M3 holes.

## Soldering, in order

Solder the shortest parts first so the board sits flat on the bench while you work.

1. **R1** (either way round). It sits under where the Pico goes, so it has to go in
   before the sockets.
2. **C1 and C2** (either way round if they're ceramic).
3. **The two 20-pin sockets.** Tip: plug them onto the Pico first, set the Pico and
   sockets into the board together, and solder. That keeps both rows straight and the
   right distance apart. Then lift the Pico out before you go on.
4. **J2, J3, J4,** with the long pins pointing off the front edge.

**Check before you power it up:** with the multimeter on the continuity beep, touch the
`VCC` and `GND` pins of J2. It must **not** beep. (A short there would stop the Pico
starting up.)

Then plug the Pico in with **its USB end to the left, components up**. The square pad
and the white dot mark pin 1, and the board says "USB ←". Connect the modules by
the labels on each module, then plug in USB. The timer should work exactly as it did
on the breadboard.

## Putting it in the box

1. Tape the paper template to the box floor and drill the 4 holes (3.2–3.5 mm). Drill
   slowly, because ABS melts.
2. Screw the standoffs to the floor from underneath, then screw the board onto them.
3. Plug a USB cable into the Pico and mark where the plug meets the left wall. That's
   the centre of the 12 × 8 mm USB slot. It should be about 17–18 mm above the inside
   floor.
4. Cut the lid holes as in PARTS.md (screen window, 7 mm encoder hole, buzzer
   holes), mount the modules, and connect the cables.

## Opening and editing the design

Install [KiCad](https://www.kicad.org/) (free, version 7 or newer) and open
`aeropress-timer.kicad_pro`. That opens:

- **Schematic Editor** (`aeropress-timer.kicad_sch`): the circuit drawing.
- **PCB Editor** (`aeropress-timer.kicad_pcb`): the board layout.

Press **B** in the PCB editor to refill the ground areas after you move anything,
then run **Inspect → Design Rules Checker**. The design passes DRC with 0 errors and 0
unconnected pads. KiCad may also list 3 warnings that J2–J4 "don't match the library".
That's expected: the library header outlines were trimmed so their white printing
doesn't run off the board edge.

To make new Gerbers after a change, either use **File → Fabrication Outputs** in the
PCB editor, or run `scripts/export.sh` (needs `kicad-cli`, which comes with KiCad).
Bump the version number on the board silkscreen too.

The Pico symbol and footprint live in this folder (`aeropress-timer.kicad_sym` and
`aeropress-timer.pretty/`), so the project opens on any computer without extra
libraries.

`scripts/` holds the Python that generated v1.0 (footprint, schematic, board, DRC and
netlist cross-check). Edit in KiCad from now on: rerunning `make_pcb.py` or
`make_sch.py` overwrites any manual changes.

## Files

| File | What |
|---|---|
| `aeropress-timer.kicad_pro` | KiCad project. Open this one |
| `aeropress-timer.kicad_sch` | Schematic |
| `aeropress-timer.kicad_pcb` | Board layout |
| `aeropress-timer.kicad_sym`, `aeropress-timer.pretty/` | Project symbol and footprint for the socketed Pico |
| `fab/aeropress-timer-v1.0-gerbers.zip` | **Upload this to the PCB factory** |
| `fab/bom.csv` | Parts list |
| `fab/aeropress-timer-schematic.pdf` | Schematic as a PDF |
| `fab/aeropress-timer-drill-template-1to1.pdf` | Paper template for test-fitting and drilling the box floor |
| `images/` | Pictures used in this page |
| `scripts/` | Generator scripts for v1.0 (see above) |
