"""Builds aeropress-timer.kicad_sym (Pico 2 W symbol) and aeropress-timer.kicad_sch (v1)
from scripts/netlist.json, the same netlist the PCB script uses.
Only used to create the first version; edit in KiCad from now on."""
import json, os, re, uuid

HERE = os.path.dirname(os.path.abspath(__file__)); PRJ = os.path.dirname(HERE)
SYMDIR = os.environ.get("KICAD7_SYMBOL_DIR", "/usr/share/kicad/symbols")
NETLIST = json.load(open(os.path.join(HERE, "netlist.json")))
U = lambda: str(uuid.uuid4())

# ---------------- tiny s-expression reader ----------------
def parse(text):
    toks = re.findall(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()]+', text)
    stack = [[]]
    for t in toks:
        if t == "(": stack.append([])
        elif t == ")": e = stack.pop(); stack[-1].append(e)
        else: stack[-1].append(t)
    return stack[0][0]
def dump(e, ind=0):
    if not isinstance(e, list): return e
    inner = " ".join(dump(x, ind + 1) for x in e)
    return "(" + inner + ")"
def find_symbol(lib, name):
    tree = parse(open(os.path.join(SYMDIR, lib + ".kicad_sym")).read())
    for e in tree:
        if isinstance(e, list) and e[0] == "symbol" and e[1] == f'"{name}"':
            assert not any(isinstance(x, list) and x[0] == "extends" for x in e), name
            return e
    raise KeyError(name)
def pins_of(sym):
    out = {}
    def walk(e):
        if isinstance(e, list):
            if e and e[0] == "pin":
                at = next(x for x in e if isinstance(x, list) and x[0] == "at")
                num = next(x for x in e if isinstance(x, list) and x[0] == "number")[1].strip('"')
                out[num] = (float(at[1]), float(at[2]), float(at[3]))
            for x in e: walk(x)
    walk(sym); return out

# ---------------- Pico 2 W symbol ----------------
PICO = {1: "GP0", 2: "GP1", 3: "GND", 4: "GP2", 5: "GP3", 6: "GP4", 7: "GP5", 8: "GND", 9: "GP6", 10: "GP7",
        11: "GP8", 12: "GP9", 13: "GND", 14: "GP10", 15: "GP11", 16: "GP12", 17: "GP13", 18: "GND", 19: "GP14",
        20: "GP15", 21: "GP16", 22: "GP17", 23: "GND", 24: "GP18", 25: "GP19", 26: "GP20", 27: "GP21", 28: "GND",
        29: "GP22", 30: "RUN", 31: "GP26", 32: "GP27", 33: "AGND", 34: "GP28", 35: "ADC_VREF", 36: "3V3(OUT)",
        37: "3V3_EN", 38: "GND", 39: "VSYS", 40: "VBUS"}
def ptype(n):
    nm = PICO[n]
    if nm in ("GND", "AGND"): return "power_in"
    if nm == "3V3(OUT)": return "power_out"
    if nm in ("VSYS", "VBUS", "ADC_VREF"): return "passive"
    if nm in ("RUN", "3V3_EN"): return "input"
    return "bidirectional"
def pico_pin_xy(n):   # library coordinates (Y up)
    return (-15.24, 24.13 - (n - 1) * 2.54, 0) if n <= 20 else (15.24, -24.13 + (n - 21) * 2.54, 180)
font = '(effects (font (size 1.27 1.27)))'
lines = ['(symbol "Pico2W" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',
         f'  (property "Reference" "U" (at 0 29.21 0) {font})',
         f'  (property "Value" "Pico2W" (at 0 -29.21 0) {font})',
         f'  (property "Footprint" "aeropress-timer:RaspberryPi_Pico_Socketed" (at 0 -31.75 0) (effects (font (size 1.27 1.27)) hide))',
         f'  (property "Datasheet" "https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf" (at 0 -34.29 0) (effects (font (size 1.27 1.27)) hide))',
         f'  (property "ki_description" "Raspberry Pi Pico 2 W (RP2350 + Wi-Fi), physical pin numbering, top view with USB at the top" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))',
         '  (symbol "Pico2W_0_1"',
         '    (rectangle (start -12.7 26.67) (end 12.7 -26.67) (stroke (width 0.254) (type default)) (fill (type background)))',
         f'    (text "USB" (at 0 24.13 0) {font})',
         '  )', '  (symbol "Pico2W_1_1"']
for n in range(1, 41):
    x, y, a = pico_pin_xy(n)
    lines.append(f'    (pin {ptype(n)} line (at {x} {y:.2f} {a}) (length 2.54) (name "{PICO[n]}" {font}) (number "{n}" {font}))')
lines += ['  )', ')']
pico_sym = "\n".join(lines)
open(os.path.join(PRJ, "aeropress-timer.kicad_sym"), "w").write(
    '(kicad_symbol_lib (version 20220914) (generator kicad_symbol_editor)\n' + pico_sym + '\n)\n')

# ---------------- library symbols used ----------------
LIB = {}
def use(lib, name):
    key = f"{lib}:{name}"
    if key not in LIB:
        if lib == "aeropress-timer": e = parse(pico_sym)
        else: e = find_symbol(lib, name)
        e[1] = f'"{key}"'; LIB[key] = e
    return key, pins_of(LIB[key])

ROOT = "6f1c2b1e-4d1a-4c55-9a43-aeb0e55e7101"; PROJ = "aeropress-timer"
body = []; pwr_count = [0]
def libprop(lib_id, prop):
    for e in LIB[lib_id]:
        if isinstance(e, list) and e[0] == "property" and e[1] == f'"{prop}"':
            at = next(a for a in e if isinstance(a, list) and a[0] == "at")
            eff = next((a for a in e if isinstance(a, list) and a[0] == "effects"), None)
            just = next((a for a in eff if isinstance(a, list) and a[0] == "justify"), None) if eff else None
            return float(at[1]), float(at[2]), (" " + dump(just)) if just else "", (at[3] if len(at) > 3 else "0")
    return 0, 0, "", "0"
NS = uuid.UUID("6f1c2b1e-4d1a-4c55-9a43-aeb0e55e7100")   # shared with make_pcb.py so footprints link to symbols
def symbol(lib_id, ref, value, fp, x, y, pins, rot=0, extra_props="", hide_ref=False, mirror=None):
    rx, ry, rj, ra = libprop(lib_id, "Reference"); vx, vy, vj, va = libprop(lib_id, "Value")
    if lib_id in ("Device:R", "Device:C"):
        rx, ry, rj, ra, vx, vy, vj, va = 2.54, 1.27, " (justify left)", "0", 2.54, -1.27, " (justify left)", "0"
    pin_lines = " ".join(f'(pin "{p}" (uuid {U()}))' for p in pins)
    hide = " hide" if hide_ref else ""
    body.append(f'''(symbol (lib_id "{lib_id}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (in_bom {"no" if ref.startswith("#") else "yes"}) (on_board {"no" if ref.startswith("#") else "yes"}) (dnp no) (uuid {uuid.uuid5(NS, ref)})
  (property "Reference" "{ref}" (at {x + rx:.2f} {y - ry:.2f} {ra}) (effects (font (size 1.27 1.27)){rj}{hide}))
  (property "Value" "{value}" (at {x + vx:.2f} {y - vy:.2f} {va}) (effects (font (size 1.27 1.27)){vj}))
  (property "Footprint" "{fp}" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))
  (property "Datasheet" "~" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))
  {extra_props}{pin_lines}
  (instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit 1))))
)''')
def wire(a, b):
    body.append(f'(wire (pts (xy {a[0]:.2f} {a[1]:.2f}) (xy {b[0]:.2f} {b[1]:.2f})) (stroke (width 0) (type default)) (uuid {U()}))')
def power(name, x, y, rot=0, side=0):
    pwr_count[0] += 1
    key, _ = use("power", name)
    ref = f"#PWR{pwr_count[0]:02d}" if name != "PWR_FLAG" else f"#FLG{pwr_count[0]:02d}"
    if side:
        vx, vy, vj, va = x + side * 4.3, y, " (justify right)" if (side < 0) == (rot == 270) else " (justify left)", 90
    else:
        vx, vy, vj, va = x, y + (5.0 if name == "GND" else -3.8), "", 0
    body.append(f'''(symbol (lib_id "{key}") (at {x:.2f} {y:.2f} {rot}) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid {U()})
  (property "Reference" "{ref}" (at {x:.2f} {y + 6:.2f} 0) (effects (font (size 1.27 1.27)) hide))
  (property "Value" "{name}" (at {vx:.2f} {vy:.2f} {va}) (effects (font (size 1.27 1.27)){vj}))
  (property "Footprint" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))
  (property "Datasheet" "" (at {x:.2f} {y:.2f} 0) (effects (font (size 1.27 1.27)) hide))
  (pin "1" (uuid {U()}))
  (instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit 1))))
)''')
def label(name, x, y, side):
    ang, just = (180, "right") if side == "left" else (0, "left")
    body.append(f'(label "{name}" (at {x:.2f} {y:.2f} {ang}) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid {U()}))')
def noconnect(x, y):
    body.append(f'(no_connect (at {x:.2f} {y:.2f}) (uuid {U()}))')
def text(s, x, y, size=1.27):
    s = s.replace('"', "'")
    body.append(f'(text "{s}" (at {x:.2f} {y:.2f} 0) (effects (font (size {size} {size})) (justify left bottom)) (uuid {U()}))')

def attach(netname, end, direction, stub=5.08):
    """direction: unit vector pointing away from the symbol"""
    dx, dy = direction
    e2 = (end[0] + dx * stub, end[1] + dy * stub)
    wire(end, e2)
    if netname in ("GND", "+3V3"):
        if dx == 0:
            power(netname, *e2, 0)
        else:   # point the power symbol outward, away from the part
            rot = {("GND", -1): 270, ("GND", 1): 90, ("+3V3", -1): 90, ("+3V3", 1): 270}[(netname, dx)]
            power(netname, *e2, rot, side=dx)
    else:
        label(netname, *e2, "left" if dx < 0 else "right")

def place(lib, name, ref, value, fp, X, Y, nets):
    key, pins = use(lib, name)
    symbol(key, ref, value, fp, X, Y, pins.keys())
    for num, (px, py, ang) in pins.items():
        end = (X + px, Y - py)
        # pin angle points from connection point into the body; outward is the opposite
        out = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[int(ang)]
        stub = 5.08
        if ref.startswith("J") and nets.get(num) in ("GND", "+3V3"):
            stub = 12.7 if int(num) % 2 else 20.32
        if num in nets: attach(nets[num], end, out, stub)
        else: noconnect(*end)

# ---------------- place everything ----------------
G = 2.54
place("aeropress-timer", "Pico2W", "U1", "Pico 2 W", "aeropress-timer:RaspberryPi_Pico_Socketed",
      40 * G, 40 * G, NETLIST["U1"])
CX = 90 * G
place("Connector_Generic", "Conn_01x04", "J2", "OLED", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Horizontal", CX, 26 * G, NETLIST["J2"])
place("Connector_Generic", "Conn_01x05", "J3", "ENCODER", "Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Horizontal", CX, 38 * G, NETLIST["J3"])
place("Connector_Generic", "Conn_01x03", "J4", "BUZZER", "Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Horizontal", CX, 51 * G, NETLIST["J4"])
place("Device", "R", "R1", "10k", "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", 66 * G, 62 * G, NETLIST["R1"])
place("Device", "C", "C1", "100nF", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm", 20 * G, 66 * G, NETLIST["C1"])
place("Device", "C", "C2", "10uF", "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm", 28 * G, 66 * G, NETLIST["C2"])
# PWR_FLAG on GND (the Pico's GND pins are inputs; this tells ERC the net is driven)
power("GND", 12 * G, 72 * G); power("PWR_FLAG", 12 * G, 72 * G)
for ref, hx in [("H1", 8), ("H2", 12), ("H3", 16), ("H4", 20)]:
    key, pins = use("Mechanical", "MountingHole")
    symbol(key, ref, "M3", "MountingHole:MountingHole_3.2mm_M3", hx * G, 50 * G, pins.keys())
text("Mounting holes: M3 nylon standoffs into the box floor", 6 * G, 45 * G)

T = 8 * G
notes = [
    "AeroPress timer carrier board v1 - Raspberry Pi Pico 2 W in two 1x20 female headers (removable).",
    "Modules plug in with short female-female jumper wires. Wire by the labels printed on each module.",
    "J2 OLED: 1.3in SH1106 (or 0.96in SSD1306) I2C, address 0x3C.  I2C0: SDA = GP4, SCL = GP5.",
    "J3 ENCODER: KY-040.  CLK = GP10, DT = GP11, SW = GP12 (pressed = 0).  R1 adds the SW pull-up most KY-040s lack.",
    "J4 BUZZER: 3-pin low-level-trigger module.  I/O = GP15, active LOW: firmware idles the pin HIGH.",
    "Everything runs from the Pico's 3V3(OUT) pin. Never connect a module to VBUS or VSYS (5 V).",
    "C1 + C2: local decoupling for the modules' 3.3 V supply.",
]
for i, n in enumerate(notes):
    text(n, T, 10 * G + i * 4)

lib_syms = "\n".join(dump(e) for e in LIB.values())
sch = f'''(kicad_sch (version 20230121) (generator eeschema)
(uuid {ROOT})
(paper "A4")
(title_block (title "AeroPress Timer - Pico 2 W carrier") (date "2026-12-13") (rev "1.0") (comment 1 "Fits a Hammond 1591CBK on 4x M3 standoffs"))
(lib_symbols
{lib_syms}
)
{chr(10).join(body)}
(sheet_instances (path "/" (page "1")))
)
'''
open(os.path.join(PRJ, "aeropress-timer.kicad_sch"), "w").write(sch)
print("schematic written")
