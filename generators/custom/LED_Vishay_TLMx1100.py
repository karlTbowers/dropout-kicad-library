#!/usr/bin/env python3
"""Vishay TLMx1100 standard 0603 SMD LED (TLMS110., TLMO1100, TLMY1100, TLMG1100, TLMP1100):
footprint with Vishay's recommended solder pad, and its 3D model. kicad-library-tools' chip
generator (SMD_2terminal_chip_molded) only computes IPC-7351 lands from the body, and this
package solders on its underside only, so the vendor land is drawn here.

Usage: ~/.cache/dropout/klt-venv/bin/python generators/custom/LED_Vishay_TLMx1100.py

Source (archived in dropout-vendor-docs Vishay/TLMx1100/): data sheet doc 83173 rev. 3.7,
23-Jul-2026, p. 12 "Package dimensions" (drawing 6.541-5056.01-4, issue prelim. 4, 10.05.2023):
- body 1.6 +/-0.1 x 0.8 +/-0.1 x 0.6 +/-0.05 high;
- two terminals on the underside, each 0.3 long at one end of the body and 0.5 wide, marked A
  and C with the diode symbol beside them; the A terminal has a semicircular tab on its inner
  edge, the C terminal is plain (the drawing's "package identification" leader is on the side
  view, at the A end). The bare copper on the end and side faces is "no solder joint area, not
  intended for soldering" (note: joints form on the bottom only, no fillet shows on the sides);
- "Recommended solder pad": two pads 0.8 wide x 0.6 long, 0.85 apart (2.05 over both). Used here.
  The "alternative solder pad, compatible to other 0603 ChipLEDs" (0.8 x 0.8, 0.7 apart) is not.
Pad 1 is the cathode (C) and pad 2 the anode (A), as KiCad's stock LED footprints and the symbol
style `led` (pin 1 = K, pin 2 = A). The cathode end has the closed silk end and the fab chamfer.
The pads have KiCad's usual 25 % rounded corners (0.15 mm), as our other chip footprints.
Official model (checked 2026-12-08): Vishay's product page offers ECAD models only through Ultra
Librarian (an aggregator, not used) and no STEP of its own; this model is built from the drawing.
ESTIMATES in the 3D model, scaled from the drawing's views (Vishay gives no figure for them): the
lead frame 0.2 thick (side view); each terminal spreading to the body's full width over the last
0.12 at the end face (bottom view); the A terminal's tab radius 0.1; the two bare copper tie-bar
ends on a side face, 0.1 square, 0.35 and 0.87 from the A end (side view; drawn on both side
faces); the die seen in the top view, 0.41 x 0.30 and 0.10 toward the C end, as a flush mark.
"""
from fplib import (CRT_CLR, CRT_W, FAB_W, METAL, SILK_PAD, SILK_W, chamfered_rect, fab_ref, footprint_text,
                   line, model_ref, rect, smd_pad, text, up, write_footprint, write_model)

LIB = "DropOut_LED_SMD"
NAME = "LED_Vishay_TLMx1100_0603_1608Metric"
BODY_L, BODY_W, BODY_H = 1.6, 0.8, 0.6
TERM_L, TERM_W = 0.3, 0.5
PAD_L, PAD_W, GAP = 0.6, 0.8, 0.85
LENS = (0.93, 0.93, 0.88)
DIE = (0.55, 0.55, 0.50)

DESCR = ("LED SMD 0603 (1608 Metric), Vishay TLMS110x TLMO1100 TLMY1100 TLMG1100 TLMP1100, 1.6x0.8x0.6mm, "
         "bottom terminals only, Vishay recommended solder pad 0.6x0.8mm, 0.85mm gap (data sheet doc 83173 "
         "rev. 3.7 p. 12), pad 1 cathode, https://www.vishay.com/docs/83173/tlmx1100.pdf")
TAGS = "LED 0603 1608 Vishay TLMS1100 TLMS1101 TLMO1100 TLMY1100 TLMG1100 TLMP1100"


def footprint():
    cx = (GAP + PAD_L) / 2                      # pad centre 0.725
    xo = GAP / 2 + PAD_L                        # pad outer edge 1.025
    crt_x = up(max(xo, BODY_L / 2) + CRT_CLR, 0.01)
    crt_y = up(max(PAD_W, BODY_W) / 2 + CRT_CLR, 0.01)
    # Silk as KiCad's stock chip LEDs: a line above and below, joined round the cathode (pad 1) end
    sy = max(PAD_W, BODY_W) / 2 + SILK_PAD + SILK_W / 2
    sx0 = -(xo + SILK_PAD + SILK_W / 2)
    return [
        text("Reference", "REF**", -crt_y - 0.7, "F.SilkS"),
        text("Value", NAME, crt_y + 0.7, "F.Fab"),
        line(BODY_L / 2, -sy, sx0, -sy, "F.SilkS", SILK_W), line(sx0, -sy, sx0, sy, "F.SilkS", SILK_W),
        line(sx0, sy, BODY_L / 2, sy, "F.SilkS", SILK_W),
        rect(-crt_x, -crt_y, crt_x, crt_y, "F.CrtYd", CRT_W),
        chamfered_rect(-BODY_L / 2, -BODY_W / 2, BODY_L / 2, BODY_W / 2, 0.3, "F.Fab", FAB_W),
        fab_ref(0.5),
        smd_pad(1, -cx, 0, PAD_L, PAD_W),
        smd_pad(2, cx, 0, PAD_L, PAD_W),
        model_ref(LIB, NAME),
    ]


def model():
    """Cathode (pad 1) at -x, anode at +x. Symmetric about the XZ plane, so KiCad's mirrored
    model Y needs no correction."""
    import cadquery as cq
    box = lambda x0, x1, w, z0, z1, y=0.0: cq.Workplane("XY").box(x1 - x0, w, z1 - z0) \
        .translate(((x0 + x1) / 2, y, (z0 + z1) / 2))
    t, end, hl = 0.2, 0.12, BODY_L / 2                   # ESTIMATES: lead frame thickness, full-width end strip
    cathode = box(-hl, -hl + TERM_L, TERM_W, 0, t).union(box(-hl, -hl + end, BODY_W, 0, t))
    tab = cq.Workplane("XY").circle(0.1).extrude(t).translate((hl - TERM_L, 0, 0))            # ESTIMATE: radius
    anode = box(hl - TERM_L, hl, TERM_W, 0, t).union(box(hl - end, hl, BODY_W, 0, t)).union(tab)
    metal = cathode.union(anode)
    for x in (hl - 0.35, hl - 0.87):                     # ESTIMATE: tie-bar ends, from the A end
        for side in (-1, 1):
            metal = metal.union(box(x - 0.05, x + 0.05, 0.1, 0, 0.1, y=side * (BODY_W / 2 - 0.05)))
    die = box(-0.10 - 0.15, -0.10 + 0.15, 0.41, BODY_H - 0.02, BODY_H)                        # ESTIMATE
    body = box(-hl, hl, BODY_W, 0, BODY_H).cut(metal).cut(die)
    return [(body, LENS), (metal, METAL), (die, DIE)]


if __name__ == "__main__":
    print("footprint ", write_footprint(LIB, NAME, footprint_text(NAME, DESCR, TAGS, footprint())))
    print("3D model  ", write_model(LIB, NAME, model()))
