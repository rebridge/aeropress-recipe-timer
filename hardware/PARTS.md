# Parts List — v1 (breadboard)

Target: ~$25–30, which leaves room for spares inside the $40 budget. See
[Where to buy](#where-to-buy) for specific shops. Expect to ruin a part or two while
learning, so spares are worth it.

## Core parts

| # | Part | Search for | Approx. | Notes |
|---|---|---|---|---|
| 1 | **Raspberry Pi Pico 2 WH** | "Raspberry Pi Pico 2 WH" | $7–9 | **W** = Wi-Fi + Bluetooth. **H** = headers (pins) pre-soldered, so it plugs straight into a breadboard with no soldering. Make sure you get the **H**. |
| 2 | **1.3" I2C OLED, 128×64** | "1.3 inch OLED I2C SH1106" (or 0.96" SSD1306) | $5–8 | Get the **4-pin I2C** version (pins: GND, VCC, SCL, SDA), not the 7-pin SPI one. Note which chip it uses (**SH1106** or **SSD1306**), because the driver differs. |
| 3 | **Passive piezo buzzer** | "passive buzzer module 3 pin" | $2 (pack) | Must say **passive**. An *active* buzzer can only make one fixed tone. A 3-pin module (VCC/GND/I/O) has a small transistor built in, which is gentler on the Pico's pin. |
| 4 | **Rotary encoder with push button** | "KY-040 rotary encoder" | $2 (pack) | A knob that clicks as you turn it and also presses down like a button. |
| 5 | **Breadboard** | "full size breadboard 830" | $5 | A full-size board gives room to spread out. |
| 6 | **Jumper wires** | "dupont jumper wires male to male" | $4 | Get male-to-male *and* male-to-female (the modules have pins sticking out). Kits often include both. |

**Core total: ~$26–30**

## Cable

The Pico 2 uses **micro-USB**, not USB-C. If your computer only has USB-C, get a
**USB-C to micro-USB data cable** (~$5). It has to be a *data* cable: some cheap ones
only carry power, and with those the Pico won't show up on your computer. This is the
most common beginner problem.

## Nice to have (still under budget)

| Part | Approx. | Why |
|---|---|---|
| Assorted tactile buttons (6×6 mm or 12×12 mm) | $3 | Extra buttons, and a simple way to learn pull-up resistors before the encoder |
| Assorted LEDs + 220 Ω / 330 Ω resistors | $5 | Learn why LEDs need a resistor. Could also make a "step" indicator light. |
| Spare Pico 2 WH | $7–9 | In case you wire 5 V to a pin by mistake |

## Where to buy

Prices and stock change often, so check the listing before you order. Prices below
were checked in December 2026.

**Rule of thumb:** buy the **Pico from an approved Raspberry Pi reseller**, so you know
it's genuine, and buy the **cheap modules in multipacks** from Amazon or AliExpress,
so you get spares. Raspberry Pi keeps the official reseller list on each product page
at [raspberrypi.com](https://www.raspberrypi.com/products/) (click **Buy**, then pick
your country).

| Part | US shops | Outside the US | Tips |
|---|---|---|---|
| **Pico 2 WH** | [Micro Center](https://www.microcenter.com/) (~$7, also in store), [PiShop.us](https://www.pishop.us/), [CanaKit](https://www.canakit.com/), [Vilros](https://vilros.com/), [SparkFun](https://www.sparkfun.com/), [Digi-Key](https://www.digikey.com/) | UK: The Pi Hut, Pimoroni · EU: TME, Kiwi Electronics, Berrybase · AU: Core Electronics, Little Bird | Manufacturer part number **SC1634**. Some shops list it as "Pico 2 W with header". Digi-Key sometimes shows long lead times, so check stock. |
| **1.3" I2C OLED** | Amazon, 2- or 3-packs (~$12–16) | AliExpress (~$3–4 each, 2–4 weeks) | Generic modules are fine. **Look at the pin labels in the photo:** some modules put VCC first, others GND. Wire by the labels on *your* board. |
| **KY-040 encoder** | Amazon, 5-packs (~$8–10) | AliExpress | Many come with a knob cap. |
| **Passive buzzer module** | Amazon, 5- or 10-packs (~$6–8) | AliExpress | Or Adafruit's small piezo (PS1240) plus a ~100 Ω resistor, as in BUILD-PLAN.md. |
| **Breadboard + jumpers** | Amazon kits (830-hole board + M-M and M-F wires, ~$10), [Adafruit](https://www.adafruit.com/), SparkFun, Micro Center | Any electronics shop | A kit with both wire types is cheaper than buying them separately. |
| **USB-C to micro-USB data cable** | Amazon, Micro Center, Adafruit | Anywhere | The listing should say **data** or **sync**, not just "charging". |

**Shortcut for the modules:** a **"37-in-1 sensor kit"** (Elegoo, Keyestudio, Elecrow
and others sell them on Amazon) usually includes both the **KY-040 encoder** and the
**KY-006 passive buzzer**, plus about 35 other modules (temperature, light, buttons, IR)
for later projects. Contents vary by seller, so check the module list for KY-040 and
KY-006 before buying.

**A simple first order (US):**

1. **Micro Center or PiShop.us:** 2× Pico 2 WH (one spare).
2. **Amazon:** OLED 2-pack, KY-040 5-pack, passive buzzer pack, breadboard + jumper
   kit, USB-C to micro-USB data cable.

That's two orders and about $40 with spares, or about $30 without the spare Pico.

## Enclosure (v2)

v1 lives on the breadboard. When it's time for a case, here is what it has to fit
and the ways to get one, easiest first.

### What the box needs

- **Size:** at least about **110 × 60 mm inside**, and **30 mm or more inside height**.
  The Pico on its headers is about 14 mm tall on the floor, and the OLED and encoder
  hang about 12–15 mm down from the lid.
- **Lid thickness 3 mm or less,** so enough of the encoder's threaded bushing (M7)
  sticks through to put its nut on.
- **Cut-outs:**
  - Screen window, about **31 × 17 mm** (measure your module's glass first).
  - **7–7.5 mm** hole for the encoder bushing.
  - A few **2.5 mm** holes over the buzzer.
  - A **12 × 8 mm** slot at the Pico's end for the micro-USB plug. The plug's shell is
    bigger than the port.

The [3D simulator](https://claude.ai/artifact/Y1Wdp55hbM3QqLgFsK52An)'s blow-up view
shows this layout.

### Option A: off-the-shelf box + drill (recommended for v2)

Buy a plastic project box and cut the holes yourself. It's cheap and quick, and you
learn a bit of mechanical layout.

- **Box:** **Hammond 1591XXCBK** (black ABS, about 121 × 67 × 40 mm outside,
  36 mm inside height; the lid screws into brass inserts). About $6–10 from Digi-Key,
  Mouser, Newark or Amazon. Check the datasheet on
  [hammfg.com](https://www.hammfg.com/) before ordering. Cheaper option: a generic
  "ABS project box 120 × 70 × 40 mm" multipack on Amazon. The plastic is thinner, but
  that's fine here.
- **How to cut it:**
  - Print a 1:1 paper template, tape it to the lid and centre-punch the holes.
  - Drill the round holes with a **step drill bit**. It cuts clean holes in thin plastic.
  - For the screen window, drill a hole inside each corner, then cut between them
    with a **hand nibbler** and file to the line.
  - Clamp the lid to scrap wood and drill slowly, because ABS melts if the bit spins
    too fast.
- **Mounting:**
  - **Pico:** M2 nylon standoffs (its mounting holes take M2 screws) or double-sided
    foam tape.
  - **OLED:** M2 or M2.5 screws and standoffs (check your module's holes), or a few
    dots of hot glue.
  - **Encoder:** held by its own nut.
  - **Buzzer:** foam tape under the grille.

| Item | Approx. | Where |
|---|---|---|
| Hammond 1591XXCBK (or generic 120 × 70 × 40 mm ABS box) | $6–10 | Digi-Key, Mouser, Newark, Amazon |
| Step drill bit (or a small set) | $10–20 | Hardware store, Amazon |
| Hand nibbler tool | ~$10 | Amazon |
| Needle file set | ~$10 | Hardware store |
| M2 / M2.5 nylon standoff + screw kit | ~$10 | Amazon |
| Knob for a 6 mm D-shaft (nicer than the stock cap) | $2–6 | Amazon, Adafruit, Digi-Key |
| Adafruit Perma-Proto protoboard | ~$5 | Adafruit |
| 22 AWG solid-core hookup wire kit | $10–15 | Adafruit, SparkFun, Amazon |

### Option B: custom 3D print, ordered online (no printer needed)

Design the case, upload the file, and a print service mails you the part.

- **Design it:**
  - **OpenSCAD** (free) is a good fit if you're comfortable with code: the box is a
    script, so it can live in this repo next to the firmware and be changed by editing
    numbers.
  - **Tinkercad** (free, in the browser) is the easiest drag-and-drop option.
  - **Onshape** or **Fusion** give you full CAD.
  - To start from someone else's design, search [Printables](https://www.printables.com/)
    for "Pico OLED rotary encoder enclosure" and remix one.
- **Order it:**
  - [JLC3DP](https://jlc3dp.com/): cheap, instant quotes, ships from China in about
    1–2 weeks.
  - [Craftcloud](https://craftcloud3d.com/): compares quotes from many print shops,
    including local ones.
  - A **public library or makerspace**: many have printers and charge little or nothing.
  - Upload the STL to a couple of these and compare the quotes.
- **Material:** pick **PETG, ABS or ASA** for a box that sits next to a kettle. PLA
  can soften from heat and steam. Resin (SLA) gives the smoothest finish.
- **Design tips:**
  - 2–2.5 mm walls.
  - About 0.3 mm of clearance around each part.
  - Screw posts for M2 screws.
  - A lid that's thin (or recessed) where the encoder goes through.
  - The USB slot.
  - Lettering embossed on the lid.

### Option C: laser-cut panels

Generate a finger-jointed box with [boxes.py](https://festi.info/boxes.py/), add the
holes in Inkscape, and have it cut from 3 mm acrylic or plywood. A makerspace laser
works, or an online service like [SendCutSend](https://sendcutsend.com/) or Ponoko.
**Clear acrylic** shows off the wiring, which suits a learning project.

### Option D: found boxes (fastest)

A small wooden craft box, a cigar box, or a mint tin all work. **Line a metal tin**
with electrical tape or a plastic sheet first, because the pins will short against
bare metal.

### Later: the PCB is the lid

At the KiCad milestone in [ROADMAP.md](ROADMAP.md), the custom circuit board can be
the front panel:

- Black solder mask with white printed labels.
- A cut-out for the screen.
- Standoffs down to a second board as the base.

JLCPCB and PCBWay make five boards for a few dollars. It's a neat-looking result and
good ECE practice.

**Suggested path:** Option A for v2, because you can have it done in an evening.
Move to Option B when you want it to look like a finished product.

## Later (v2, not in the v1 budget)

| Part | Approx. | Why |
|---|---|---|
| **1.28" round TFT, GC9A01** (240×240, SPI) | $8–12 | Round color screen, like the web app's dial |
| Soldering iron (**Pinecil** is a great one) + solder + flux | $30–40 | For a permanent build |
| Protoboard / perfboard ("Adafruit Perma-Proto" is breadboard-shaped, which makes moving the circuit over easy) | $5 | Permanent version of the breadboard |
| Project box + tools to cut it | $15–40 | See [Enclosure (v2)](#enclosure-v2) |
| Custom PCB via KiCad (free) + JLCPCB / PCBWay | ~$5–15 for 5 boards | The real ECE path: design your own board |

## Before ordering: compatibility checklist

- [ ] Pico listing says **2 WH** (pre-soldered headers)
- [ ] OLED listing says **I2C** with **4 pins**, and works at **3.3 V** (almost all do)
- [ ] Noted the OLED's **pin order** from the photo (VCC and GND are swapped on some)
- [ ] Buzzer listing says **passive**
- [ ] The USB cable carries **data**
- [ ] Jumper wires include **male-to-female**
