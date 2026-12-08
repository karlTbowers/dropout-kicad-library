#!/usr/bin/env python3
"""3D model for the Samtec SNT-100-BK-G shunt (2 positions, .100"/2.54 mm centres, black, 10 µin
gold, open top, no handle).

Usage: ~/.cache/dropout/klt-venv/bin/python generators/custom/Samtec_SNT-100.py

The part has no footprint (docs/CONTRIBUTING.md "Parts not placed on the PCB"): a shunt is pushed
onto two posts of a header that is placed as its own part. The symbol is `on_board: false`; a
designer who wants the shunt in the board's 3D view adds this model to the header's footprint by
hand (see Frame).

Official model (checked 2026-12-08): Samtec offers a STEP on its product pages only after an
e-mail address is entered in a form, and states no licence for it. It was not downloaded; this
model is built from the print.

Source, archived in dropout-vendor-docs Samtec/SNT/: Samtec print SNT-100-XX-X-X rev. S, sheet 1,
Fig. 1 and section A-A. Dimensioned there: body .200 (5.08) REF long, .100 (2.54) REF wide,
.240 (6.10) REF high; the two contact positions .100 (2.54) REF apart. Catalog page F-226
(SNT/MNT): the same 5.08 x 2.54 x 6.10, insertion depth 4.32 min, accepts .025 (0.64) square posts.
ESTIMATES, scaled from Fig. 1 and section A-A (the print gives no figure for them, and says not to
scale from it, so they are for looks only): the cap 0.635 high, in three tabs 0.127 apart (the
breakoff vestiges of note 3 sit in those gaps); the neck under it 0.635 high and 0.32 in from every
face; the two top openings over the posts, 1.15 x 0.88, either side of a 1.27 wide centre block;
the slot in each long face 1.52 wide and 1.27 high under the neck (its depth, 0.33, from the top
view; drawn on both faces). The contact is one simplified gold strip seen through the openings;
the "S" logo and the inside of the cavity are not modelled.

Frame: origin midway between the two posts, x through both posts, z = 0 at the shunt's underside.
On a Samtec TSM-1xx-01-x-DV header the underside rests on the insulator, 3.81 mm above the board
(1.27 standoff + 2.54 body, print TSM-1XX-XX-XXX-XX-X-XXX-X rev. DR), so the shunt's top is at
9.91 mm, 0.26 mm above the 5.84 mm posts' tips (9.65 mm); Samtec gives no mated height, this is
the sum of the two prints' figures. In a TSM footprint add this model with offset z = 3.81 mm and
x, y at the midpoint of the two posts (model y is the footprint's -y; two posts of one row:
rotate z 90). The model is symmetric about the XZ and YZ planes.
"""
from fplib import write_model

LIB = "DropOut_Connector_Samtec"
GOLD = (0.86, 0.74, 0.32)
BODY_L, BODY_W, BODY_H, PITCH = 5.08, 2.54, 6.10, 2.54
# ESTIMATES (scaled from the print)
CAP_H, NECK_H, NECK_IN = 0.635, 0.635, 0.32
TAB_GAP, CENTRE_TAB = 0.127, 1.27
OPEN_L, OPEN_W, CENTRE_BLOCK = 1.15, 0.88, 1.27
SLOT_W, SLOT_H, SLOT_D = 1.52, 1.27, 0.33
COLORS = {"SNT-100-BK-G": (0.10, 0.10, 0.10)}      # BK = black


def model():
    import cadquery as cq
    box = lambda l, w, z0, z1, x=0.0, y=0.0: cq.Workplane("XY").box(l, w, z1 - z0).translate((x, y, (z0 + z1) / 2))
    z_neck, z_cap = BODY_H - CAP_H - NECK_H, BODY_H - CAP_H
    body = box(BODY_L, BODY_W, 0, z_neck) \
        .union(box(BODY_L - 2 * NECK_IN, BODY_W - 2 * NECK_IN, z_neck, z_cap)) \
        .union(box(BODY_L, BODY_W, z_cap, BODY_H))
    for side in (-1, 1):
        # gap between the centre tab and each outer tab of the cap
        body = body.cut(box(TAB_GAP, BODY_W, z_cap, BODY_H, x=side * (CENTRE_TAB / 2 + TAB_GAP / 2)))
        # opening over each post, down through the body
        body = body.cut(box(OPEN_L, OPEN_W, 0, BODY_H, x=side * (CENTRE_BLOCK / 2 + OPEN_L / 2)))
        # slot in each long face, under the neck
        body = body.cut(box(SLOT_W, SLOT_D, z_neck - SLOT_H, z_neck, y=side * (BODY_W / 2 - SLOT_D / 2)))
    t = 0.1                                         # ESTIMATE: contact strip thickness
    contact = box(2 * (CENTRE_BLOCK / 2 + OPEN_L), t, 0.6, BODY_H - 0.9, y=OPEN_W / 2 - t / 2) \
        .cut(box(CENTRE_BLOCK, BODY_W, 0, BODY_H))
    return [(body, None), (contact, GOLD)]


if __name__ == "__main__":
    for mpn, color in COLORS.items():
        parts = [(shape, c or color) for shape, c in model()]
        print("3D model  ", write_model(LIB, f"Samtec_{mpn}", parts))
