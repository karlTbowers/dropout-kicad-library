#!/usr/bin/env python3
"""Mounting holes: a non-plated hole with a copper keep-out on the outer layers, for a screw head (and
washer) on one side and a post or standoff on the other, and for stencil locating pins. A PCB feature
with nothing to buy or place (docs/CONTRIBUTING.md "Parts with nothing to buy").

Usage: ~/.cache/dropout/klt-venv/bin/python generators/custom/MountingHole.py

As KiCad's stock MountingHole_3.2mm_M3 (kicad-footprint-generator mountinghole.py: np_thru_hole pad
the size of the drill on *.Cu and *.Mask, courtyard 0.25 outside the head circle, no silk), plus:
- a rule area on F.Cu and B.Cu that keeps tracks, vias and pours out of the keep-out circle, so no
  copper lies under the screw head, the washer or the post (the hole stays off every net);
- a 0.5 mm local clearance on the pad, so the inner-layer planes keep 0.5 mm from the drilled wall;
- the keep-out circle on F.Fab (the head or washer), as stock draws the head on Cmts.User.
Keep-out diameters (node60-hw, user 2026-12-11): 6.4 mm, stock's head circle for M3 (ISO 7045 and
ISO 14583 pan heads are 6.0 mm at most), and 7.4 mm for an M3 washer (ISO 7089: 7.0 mm) or a Ø7 post.
Origin at the hole's centre.
"""
import math

from fplib import CRT_CLR, CRT_W, FAB_W, fab_ref, r, text, up, write_footprint

LIB = "DropOut_MountingHole"
PAD_CLR = 0.5                      # pad clearance: inner-layer copper from the drilled wall
SEG = 72                           # keep-out polygon segments

PARTS = {                          # name: (drill, screw, keep-out diameter, what the keep-out is for)
    "MountingHole_3.2mm_M3_KeepOut_D6.4mm": (3.2, "M3", 6.4, "M3 pan or socket head"),
    "MountingHole_3.2mm_M3_KeepOut_D7.4mm": (3.2, "M3", 7.4, "M3 washer (ISO 7089, 7.0 mm) or a 7 mm post"),
}


def circle(rad, layer, w):
    return (f'\t(fp_circle (center 0 0) (end {r(rad)} 0) (stroke (width {w}) (type solid)) (fill no)'
            f' (layer "{layer}"))')


def keepout(name, rad):
    rr = rad / math.cos(math.pi / SEG)          # polygon outside the circle: the keep-out is never smaller
    pts = " ".join(f"(xy {r(rr * math.cos(2 * math.pi * i / SEG))} {r(rr * math.sin(2 * math.pi * i / SEG))})"
                   for i in range(SEG))
    return ('\t(zone (net 0) (net_name "") (layers "F.Cu" "B.Cu") (name "' + name + '_KeepOut")'
            ' (hatch edge 0.5)\n'
            '\t\t(connect_pads (clearance 0)) (min_thickness 0.25)\n'
            '\t\t(keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed)'
            ' (footprints allowed))\n'
            '\t\t(fill (thermal_gap 0.5) (thermal_bridge_width 0.5))\n'
            f'\t\t(polygon (pts {pts})))')


def hole(name, drill, keep):
    crt = up(keep / 2 + CRT_CLR, 0.01)
    pad = (f'\t(pad "" np_thru_hole circle (at 0 0) (size {r(drill)} {r(drill)}) (drill {r(drill)})\n'
           f'\t\t(layers "*.Cu" "*.Mask") (clearance {r(PAD_CLR)}))')
    return [text("Reference", "REF**", -crt - 0.7, "F.SilkS"), text("Value", name, crt + 0.7, "F.Fab"),
            circle(keep / 2, "F.Fab", FAB_W), circle(crt, "F.CrtYd", CRT_W), fab_ref(), pad, keepout(name, keep / 2)]


if __name__ == "__main__":
    from fplib import footprint_text
    for name, (drill, screw, keep, what) in PARTS.items():
        descr = (f"Mounting Hole {drill:g}mm, {screw}, non-plated, no annular, copper keep-out "
                 f"{keep:g}mm on the outer layers for an {what}; nothing to buy or place, "
                 "https://github.com/karlTbowers/dropout-kicad-library/blob/main/generators/custom/MountingHole.py")
        print("footprint ", write_footprint(LIB, name, footprint_text(
            name, descr, f"mountinghole {screw} keepout", hole(name, drill, keep),
            attr="exclude_from_pos_files exclude_from_bom")))
