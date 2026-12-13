"""Compares the schematic netlist with the PCB copper nets. Usage: check_nets.py net.sexpr board.kicad_pcb"""
import re, sys, pcbnew
txt = open(sys.argv[1]).read()
sch = {}
for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]*)"\)(.*?)\)\s*(?=\(net |\)\s*\)\s*$)', txt, re.S):
    name = m.group(1).lstrip("/")
    nodes = frozenset(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2)))
    if name.startswith("unconnected-") or name.startswith("Net-("): name = "?"
    if nodes and not all(r.startswith("#") for r, _ in nodes):
        sch[nodes] = name
b = pcbnew.LoadBoard(sys.argv[2]); pcb = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname(): pcb.setdefault(p.GetNetname(), set()).add((fp.GetReference(), p.GetNumber()))
pcbsets = {frozenset(v): k for k, v in pcb.items()}
schnamed = {k: v for k, v in sch.items() if len(k) > 1 or v != "?"}
ok = True
for nodes, name in schnamed.items():
    if len(nodes) == 1 and list(nodes)[0] not in {n for s in pcbsets for n in s}: continue   # unconnected pins
    if nodes not in pcbsets: ok = False; print("schematic net not on PCB:", name, sorted(nodes))
for nodes, name in pcbsets.items():
    if nodes not in schnamed: ok = False; print("PCB net not in schematic:", name, sorted(nodes))
print("MATCH" if ok else "MISMATCH", len(pcbsets), "nets")
