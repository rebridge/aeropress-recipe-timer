# Parts List — v1 (breadboard)

Target: ~$25–30, which leaves room for spares inside the $40 budget. Good places to buy:
Adafruit, PiShop.us, Pimoroni, Digi-Key, or Amazon multipacks (cheaper, and you get
spares). Expect to ruin a part or two while learning, so spares are worth it.

## Core parts

| # | Part | Search for | Approx. | Notes |
|---|---|---|---|---|
| 1 | **Raspberry Pi Pico 2 WH** | "Raspberry Pi Pico 2 WH" | $8 | **W** = Wi-Fi + Bluetooth. **H** = headers (pins) pre-soldered, so it plugs straight into a breadboard with no soldering. Make sure you get the **H**. |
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
| Spare Pico 2 WH | $8 | In case you wire 5 V to a pin by mistake |

## Later (v2, not in the v1 budget)

| Part | Approx. | Why |
|---|---|---|
| **1.28" round TFT, GC9A01** (240×240, SPI) | $8–12 | Round color screen, like the web app's dial |
| Soldering iron (**Pinecil** is a great one) + solder + flux | $30–40 | For a permanent build |
| Protoboard / perfboard ("Adafruit Perma-Proto" is breadboard-shaped, which makes moving the circuit over easy) | $5 | Permanent version of the breadboard |
| Small plastic project box (e.g. Hammond 1591 series) | $5–10 | The case. Drill holes for the knob shaft, USB and the buzzer. |
| Custom PCB via KiCad (free) + JLCPCB / PCBWay | ~$5–15 for 5 boards | The real ECE path: design your own board |

## Before ordering: compatibility checklist

- [ ] Pico listing says **2 WH** (pre-soldered headers)
- [ ] OLED listing says **I2C** with **4 pins**, and works at **3.3 V** (almost all do)
- [ ] Buzzer listing says **passive**
- [ ] The USB cable carries **data**
- [ ] Jumper wires include **male-to-female**
