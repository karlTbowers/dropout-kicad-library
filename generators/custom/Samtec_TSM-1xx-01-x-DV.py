#!/usr/bin/env python3
"""3D models for the Samtec TSM-1xx-01-x-DV footprints (made by the kicad-library-tools
pin_header_socket generator from generators/connector/pin_header_socket/DropOut_Samtec.yaml,
which has no model generator): Samtec_TSM-1NN-01-x-DV_2xNN_P2.54mm_Vertical_SMD.

Run with the tools Python: ~/.cache/dropout/klt-venv/bin/python generators/custom/Samtec_TSM-1xx-01-x-DV.py

Official model (checked 2026-12-08): Samtec offers a STEP per part number on its product pages, but
only after an e-mail address is entered in a form, and states no licence for it ("informational in
nature", samtec.com/support/3dmodels). It was not downloaded; this model is built from the print.

Source, archived in dropout-vendor-docs Samtec/TSM/: series print TSM-1XX-XX-XXX-XX-X-XXX-X rev. DR,
sheet 1, Fig. 1 and Table 1 (-01 lead style, -DV mount style). Dimensioned there:
- body (RTSM-50-DVU) .200 (5.08) wide, No. of positions x .100 (2.54) long (+.000/-.015),
  .100 (2.54) high REF;
- body underside .050 +/-.010 (1.27 +/-0.25) above the board (datum -Z- to the tail's bend), so the
  body top is 3.81 above the board (catalog page F-226 dimensions the same .150);
- posts .025 (0.64) square REF, "B" .230 (5.84) above the body: tips 9.65 mm above the board;
- gull-wing tails "C" .303 (7.70) MAX tip to tip (drawn at the maximum).
ESTIMATES, scaled from Fig. 1's 2:1 views (the print gives no figure for them, and says not to
scale from it, so they are for looks only): each position's body segment 2.19 long with 0.38 x 0.92
corner chamfers, joined to the next by a 1.52 wide web that stops 0.37 short of the top and bottom;
the square lead-in round each post 1.64 across (its depth, 0.4, is not shown in any view); the post
tips' 0.56 taper to 0.28 square; the tail's bend (outer radius 1.27, the whole standoff) and its
0.57 tip taper to 0.28 x 0.37. The small moulding details on the centre line between the rows are
not modelled.
"""
from fplib import BODY, write_model

LIB = "DropOut_Connector_Samtec"
GOLD = (0.86, 0.74, 0.32)
POSITIONS = (4, 6)                 # pins per row of the footprints in DropOut_Samtec.yaml
PITCH = 2.54
BODY_W, BODY_H, STANDOFF = 5.08, 2.54, 1.27
POST, POST_H = 0.64, 5.84
TAIL_X = 7.70 / 2                  # "C" MAX
# ESTIMATES (scaled from Fig. 1)
SEG_L, CH_Y, CH_X = 2.19, 0.38, 0.92
WEB_W, WEB_INSET = 1.52, 0.37
LEAD_IN, LEAD_IN_DEPTH = 1.64, 0.4
TIP_H, TIP_W = 0.56, 0.28
BEND_R = 1.27
FOOT_TIP_L, FOOT_TIP_W, FOOT_TIP_T = 0.57, 0.28, 0.37


def name(pos):
    return f"Samtec_TSM-1{pos:02}-01-x-DV_2x{pos:02}_P2.54mm_Vertical_SMD"


def frustum(plane, origin, a, b, height):
    """Loft from an a[0] x a[1] rectangle at `origin` to b[0] x b[1], `height` along the plane normal."""
    import cadquery as cq
    return cq.Workplane(plane, origin=origin).rect(*a).workplane(offset=height).rect(*b).loft(combine=True)


def segment(y, first, last):
    """One position's body segment, plan view: 5.08 across the rows, chamfered corners; the strip's
    two end faces are square, half a pitch beyond the last post."""
    import cadquery as cq
    hw, hl = BODY_W / 2, SEG_L / 2
    y0, y1 = (-PITCH / 2 if first else -hl), (PITCH / 2 if last else hl)
    pts = []
    pts += [(-hw, y0), (hw, y0)] if first else [(-hw + CH_X, y0), (hw - CH_X, y0), (hw, y0 + CH_Y)]
    pts += [(hw, y1), (-hw, y1)] if last else [(hw, y1 - CH_Y), (hw - CH_X, y1), (-hw + CH_X, y1), (-hw, y1 - CH_Y)]
    if not first:
        pts.append((-hw, y0 + CH_Y))
    return cq.Workplane("XY", origin=(0, y, STANDOFF)).polyline(pts).close().extrude(BODY_H)


def terminal(y):
    """Post and gull-wing tail of the +x row; the other row is its mirror image."""
    import cadquery as cq
    x, h, top = PITCH / 2, POST / 2, STANDOFF + BODY_H + POST_H
    post = cq.Workplane("XY").box(POST, POST, top - TIP_H - STANDOFF) \
        .translate((x, y, (top - TIP_H + STANDOFF) / 2)) \
        .union(frustum("XY", (x, y, top - TIP_H), (POST, POST), (TIP_W, TIP_W), TIP_H))
    x_in, x_out, k = x - h, x + h, 0.70710678
    xc = x_in + BEND_R                              # bend centre, at the body's underside
    r_in = BEND_R - POST
    x_tip = TAIL_X - FOOT_TIP_L
    bend = cq.Workplane("XZ", origin=(0, y, 0)).moveTo(x_in, STANDOFF) \
        .threePointArc((xc - BEND_R * k, STANDOFF - BEND_R * k), (xc, 0)).lineTo(x_tip, 0).lineTo(x_tip, POST) \
        .lineTo(xc, POST).threePointArc((xc - r_in * k, STANDOFF - r_in * k), (x_out, STANDOFF)).close() \
        .extrude(h, both=True)
    tip = frustum("YZ", (x_tip, y, h), (POST, POST), (FOOT_TIP_W, FOOT_TIP_T), FOOT_TIP_L)
    return post.union(bend).union(tip)


def model(pos):
    import cadquery as cq
    ys = [(i - (pos - 1) / 2) * PITCH for i in range(pos)]
    body = None
    for i, y in enumerate(ys):
        seg = segment(y, i == 0, i == pos - 1)
        body = seg if body is None else body.union(seg)
        if i:
            body = body.union(cq.Workplane("XY").box(WEB_W, PITCH - SEG_L + 0.2, BODY_H - 2 * WEB_INSET)
                              .translate((0, y - PITCH / 2, STANDOFF + BODY_H / 2)))
    metal = None
    for y in ys:
        for side in (-1, 1):
            body = body.cut(frustum("XY", (side * PITCH / 2, y, STANDOFF + BODY_H - LEAD_IN_DEPTH),
                                    (POST, POST), (LEAD_IN, LEAD_IN), LEAD_IN_DEPTH))
        t = terminal(y)
        t = t.union(t.mirror("YZ"))
        metal = t if metal is None else metal.union(t)
    return [(body, BODY), (metal, GOLD)]


if __name__ == "__main__":
    for pos in POSITIONS:
        print("3D model  ", write_model(LIB, name(pos), model(pos)))
