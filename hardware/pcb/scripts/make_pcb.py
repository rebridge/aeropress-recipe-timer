"""Builds aeropress-timer.kicad_pcb (v1). Run with KiCad's Python:  python3 scripts/make_pcb.py
Only used to create the first version; edit the board in KiCad from now on."""
import json, os, sys
import pcbnew
from pcbnew import VECTOR2I_MM as V, FromMM as MM

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
FP = "/usr/share/kicad/footprints"
OUT = os.path.join(PRJ, "aeropress-timer.kicad_pcb")
W, H = 70.0, 40.0             # board size, mm
X0, Y0 = 100.0, 80.0          # board origin on the KiCad page

board = pcbnew.NewBoard(OUT)
ds = board.GetDesignSettings()
ds.m_TrackMinWidth = MM(0.2); ds.m_ViasMinSize = MM(0.6); ds.m_ViasMinDrill = MM(0.3)
ds.m_MinClearance = MM(0.2); ds.m_CopperEdgeClearance = MM(0.5); ds.m_HoleClearance = MM(0.25)
ds.m_MinThroughDrill = MM(0.3); ds.m_HoleToHoleMin = MM(0.5)
ds.SetCopperLayerCount(2)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(MM(0.25)); nc.SetTrackWidth(MM(0.4)); nc.SetViaDiameter(MM(0.8)); nc.SetViaDrill(MM(0.4))

def P(x, y): return V(X0 + x, Y0 + y)

nets = {}
def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); nets[name] = n
    return nets[name]

# ---------- board outline (rounded rectangle, r = 3 mm) ----------
r = 3.0
def seg(a, b):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetWidth(MM(0.1)); board.Add(s)
def arc(c, start, mid, end):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetLayer(pcbnew.Edge_Cuts)
    s.SetArcGeometry(P(*start), P(*mid), P(*end)); s.SetWidth(MM(0.1)); board.Add(s)
k = r * (1 - 0.70710678)
seg((r, 0), (W - r, 0)); seg((W, r), (W, H - r)); seg((W - r, H), (r, H)); seg((0, H - r), (0, r))
arc(None, (W - r, 0), (W - k, k), (W, r)); arc(None, (W, H - r), (W - k, H - k), (W - r, H))
arc(None, (r, H), (k, H - k), (0, H - r)); arc(None, (0, r), (k, k), (r, 0))

# ---------- footprints ----------
def place(lib, name, ref, value, x, y, rot=0, libdir=None):
    fp = pcbnew.FootprintLoad(libdir or os.path.join(FP, lib + ".pretty"), name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref); fp.SetValue(value)
    board.Add(fp)
    fp.SetPosition(P(x, y)); fp.SetOrientation(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
    return fp

pico_y = 27.89                      # row with pins 1-20 (top row is 17.78 mm above)
U1 = place("aeropress-timer", "RaspberryPi_Pico_Socketed", "U1", "Pico 2 W", 2.37, pico_y,
           libdir=os.path.join(PRJ, "aeropress-timer.pretty"))
HDR = "PinHeader_1x{:02d}_P2.54mm_Horizontal"
CY = 35.5                           # connector pin row
J2 = place("Connector_PinHeader_2.54mm", HDR.format(4), "J2", "OLED", 22.69, CY, -90)
J3 = place("Connector_PinHeader_2.54mm", HDR.format(5), "J3", "ENCODER", 45.55, CY, -90)
J4 = place("Connector_PinHeader_2.54mm", HDR.format(3), "J4", "BUZZER", 55.71, CY, -90)
R1 = place("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal", "R1", "10k", 32.85, 23.0)
C1 = place("Capacitor_THT", "C_Disc_D5.0mm_W2.5mm_P5.00mm", "C1", "100nF", 57.5, 23.0)
C2 = place("Capacitor_THT", "C_Disc_D5.0mm_W2.5mm_P5.00mm", "C2", "10uF", 57.5, 28.0)
holes = []
for i, (hx, hy) in enumerate([(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)]):
    holes.append(place("MountingHole", "MountingHole_3.2mm_M3", f"H{i+1}", "M3", hx, hy))

# ---------- netlist (single source of truth, also used for the schematic) ----------
PICO_GND = [3, 8, 13, 18, 23, 28, 33, 38]
NETLIST = {
    "U1": {**{str(p): "GND" for p in PICO_GND}, "36": "+3V3", "6": "SDA", "7": "SCL",
            "14": "ENC_CLK", "15": "ENC_DT", "16": "ENC_SW", "20": "BUZZER"},
    "J2": {"1": "GND", "2": "+3V3", "3": "SCL", "4": "SDA"},
    "J3": {"1": "GND", "2": "+3V3", "3": "ENC_SW", "4": "ENC_DT", "5": "ENC_CLK"},
    "J4": {"1": "+3V3", "2": "BUZZER", "3": "GND"},
    "R1": {"1": "+3V3", "2": "ENC_SW"},
    "C1": {"1": "+3V3", "2": "GND"},
    "C2": {"1": "+3V3", "2": "GND"},
}
fps = {f.GetReference(): f for f in board.GetFootprints()}
import uuid
NS = uuid.UUID("6f1c2b1e-4d1a-4c55-9a43-aeb0e55e7100")   # same as make_sch.py
for ref, f in fps.items():
    f.SetPath(pcbnew.KIID_PATH("/" + str(uuid.uuid5(NS, ref))))
for ref, pads in NETLIST.items():
    for pad in fps[ref].Pads():
        if pad.GetNumber() in pads:
            pad.SetNet(net(pads[pad.GetNumber()]))
json.dump(NETLIST, open(os.path.join(HERE, "netlist.json"), "w"), indent=1)

# print pad positions so the routing below can be checked
for ref in ["J2", "J3", "J4", "R1", "C1", "C2"]:
    for pad in fps[ref].Pads():
        p = pad.GetPosition()
        print(ref, pad.GetNumber(), pad.GetNetname(), round(pcbnew.ToMM(p.x) - X0, 2), round(pcbnew.ToMM(p.y) - Y0, 2))

# ---------- tracks ----------
F, B = pcbnew.F_Cu, pcbnew.B_Cu
def track(netname, layer, width, *pts):
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board); t.SetStart(P(*a)); t.SetEnd(P(*b))
        t.SetWidth(MM(width)); t.SetLayer(layer); t.SetNet(net(netname)); board.Add(t)
def via(netname, x, y):
    v = pcbnew.PCB_VIA(board); v.SetPosition(P(x, y)); v.SetWidth(MM(0.8)); v.SetDrill(MM(0.4))
    v.SetNet(net(netname)); board.Add(v)

pin = lambda n: (2.37 + (n - 1) * 2.54, pico_y) if n <= 20 else (2.37 + (40 - n) * 2.54, pico_y - 17.78)
SIG = 0.4; PWR = 0.6
# I2C to the OLED header (top layer, straight down)
track("SDA", F, SIG, pin(6), (pin(6)[0], CY))
track("SCL", F, SIG, pin(7), (pin(7)[0], CY))
# Encoder
track("ENC_CLK", F, SIG, pin(14), (pin(14)[0], CY))
track("ENC_DT", F, SIG, pin(15), (pin(15)[0], CY))
track("ENC_SW", F, SIG, (pin(16)[0], 23.0), pin(16), (pin(16)[0], CY))
# Buzzer: jog right one pin
bx = pin(20)[0]
track("BUZZER", F, SIG, pin(20), (bx, 29.6), (bx + 2.54, 32.14), (bx + 2.54, CY))
# 3V3 bus on the bottom layer: pin 36 -> under the Pico -> round the far end -> along the connectors
p36 = pin(36)
track("+3V3", B, PWR, p36, (p36[0], 19.0), (57.5, 19.0), (57.5, 23.0))
track("+3V3", B, PWR, (57.5, 23.0), (57.5, 28.0))
track("+3V3", B, PWR, (57.5, 28.0), (57.5, 32.0), (20.15, 32.0), (20.15, CY))
track("+3V3", B, PWR, (43.01, 32.0), (43.01, CY))
track("+3V3", B, PWR, (55.71, 32.0), (55.71, CY))
track("+3V3", B, PWR, (32.85, 19.0), (32.85, 23.0))   # R1 pull-up

# ground stitching vias
for (x, y) in [(12, 4), (24, 4), (36, 4), (48, 4), (58, 4), (66, 12), (66, 20), (66, 32),
               (8, 15), (8, 22), (26, 14), (45, 14), (27, 23), (48, 23), (62, 36.5), (10, 37), (30, 37.6)]:
    via("GND", x, y)

# ---------- ground pours on both layers ----------
for layer in (F, B):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(net("GND"))
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in [(0, 0), (W, 0), (W, H), (0, H)]:
        ol.Append(MM(X0 + x), MM(Y0 + y))
    z.SetLocalClearance(MM(0.3)); z.SetMinThickness(MM(0.25))
    z.SetThermalReliefGap(MM(0.4)); z.SetThermalReliefSpokeWidth(MM(0.5))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetIsFilled(False); board.Add(z)

# ---------- silkscreen ----------
def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS, bold=False, angle=0):
    t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(V(size, size)); t.SetTextThickness(MM(size * (0.2 if bold else 0.15)))
    t.SetTextAngle(pcbnew.EDA_ANGLE(angle, pcbnew.DEGREES_T))
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    board.Add(t); return t
text("AEROPRESS TIMER", 30.0, 2.3, 1.3, bold=True)
text("v1.0  2026-12", 30.0, 4.6 + 0.2, 0.8)
for (s, x) in [("SDA", 15.07), ("SCL", 17.61), ("VCC", 20.15), ("GND", 22.69),
               ("CLK", 35.39), ("DT", 37.93), ("SW", 40.47), ("+", 43.01), ("GND", 45.55),
               ("GND", 50.63), ("I/O", 53.17), ("VCC", 55.71)]:
    text(s, x, 33.55, 0.8, angle=0)
text("OLED", 18.88, 30.9, 0.9, bold=True)
text("ENCODER", 40.47, 30.9, 0.9, bold=True)
text("BUZZER", 53.17, 30.9, 0.9, bold=True)
text("AeroPress timer carrier for Pico 2 W", W / 2, 13, 1.0, layer=pcbnew.B_SilkS)
text("github.com/rebridge/aeropress-recipe-timer", W / 2, 16, 0.9, layer=pcbnew.B_SilkS)
text("Hammond 1591CBK  -  4x M3 standoffs", W / 2, 25, 0.9, layer=pcbnew.B_SilkS)

# ---------- tidy footprint silkscreen ----------
for h in holes:
    h.Reference().SetVisible(False)
R1.Reference().SetPosition(P(36.66, 25.3)); R1.Reference().SetTextSize(V(0.8, 0.8)); R1.Reference().SetTextThickness(MM(0.12))
for J in (J2, J3, J4):
    J.Reference().SetVisible(False)
    for item in list(J.GraphicalItems()):
        if item.GetLayer() == pcbnew.F_SilkS:
            bb = item.GetBoundingBox()
            if pcbnew.ToMM(bb.GetBottom()) - Y0 > H - 0.4:
                J.Remove(item)
for C in (C1, C2):
    C.Reference().SetPosition(P(60.0, C.GetPosition().y / 1e6 - Y0 - 1.9)); C.Reference().SetTextSize(V(0.8, 0.8)); C.Reference().SetTextThickness(MM(0.12))

# ---------- drilling-template helpers (Cmts.User is not sent to the fab) ----------
def cline(a, b, w=0.15):
    g = pcbnew.PCB_SHAPE(board); g.SetShape(pcbnew.SHAPE_T_SEGMENT); g.SetLayer(pcbnew.Cmts_User)
    g.SetStart(P(*a)); g.SetEnd(P(*b)); g.SetWidth(MM(w)); board.Add(g)
for h in holes:
    hx, hy = pcbnew.ToMM(h.GetPosition().x) - X0, pcbnew.ToMM(h.GetPosition().y) - Y0
    cline((hx - 5, hy), (hx + 5, hy)); cline((hx, hy - 5), (hx, hy + 5))
cline((0, H + 12), (50, H + 12), 0.3); cline((0, H + 10.5), (0, H + 13.5), 0.3); cline((50, H + 10.5), (50, H + 13.5), 0.3)
text("Print at 100 % (no 'fit to page'): this line must measure 50 mm", 25, H + 15.5, 1.5, layer=pcbnew.Cmts_User)
text("Cut out on the outline, test-fit in the box, then drill the 4 crosses (3.2-3.5 mm)", 25, H + 19, 1.5, layer=pcbnew.Cmts_User)
text("USB end: slide the board toward this wall", -2, H / 2, 1.5, layer=pcbnew.Cmts_User, angle=90)
tb = board.GetTitleBlock()
tb.SetTitle("AeroPress Timer carrier v1.0"); tb.SetRevision("1.0"); tb.SetDate("2026-12-13")
tb.SetComment(0, "70 x 40 mm, 2 layers, 1.6 mm, fits Hammond 1591CBK")

# ---------- fill zones, save ----------
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
pcbnew.SaveBoard(OUT, board)
print("saved", OUT)
