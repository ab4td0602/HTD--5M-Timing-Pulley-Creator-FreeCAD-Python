 # ==============================================================================
# File:    HTD_5M_Timing_Pulley_with_hub_no_flange.py
# Version: v1.3
# License: MIT License
#
# Copyright (c) 2026 ab4td0602
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
# ==============================================================================

import math
import sys
import FreeCAD as App
import Part

DOC_NAME = "HTD_5M_Timing_Pulley_with_hub_no_flange"
doc = App.ActiveDocument
if doc is None:
    try:
        doc = App.getDocument(DOC_NAME)
    except Exception:
        doc = App.newDocument(DOC_NAME)

# ==============================================================================
# LIST OPTIONS & DEFAULTS
# ==============================================================================
BORE_OPTIONS = [
    4.7625, 5.0, 6.0, 6.35, 7.9375, 8.0, 9.525, 10.0, 12.0, 12.7, 14.0,
    15.0, 15.875, 16.0, 17.0, 18.0, 19.0, 19.05, 20.0, 22.0, 22.225, 24.0,
    25.0, 25.2, 25.4, 28.0, 28.575, 30.0,
]
BORE_STYLE_OPTIONS = ["round", "d_shaft", "keyed"]
TEETH_OPTIONS = list(range(12, 93))            # 12 through 92 teeth
BELT_WIDTH_NOMINAL_OPTIONS = [9.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0]

DEFAULT_BORE = 14.0
DEFAULT_BORE_STYLE = "keyed"
DEFAULT_TEETH = 22
DEFAULT_BELT_WIDTH_NOMINAL = 15.0

IMPERIAL_LABELS_MM = {
    4.7625: '3/16"',
    6.35:   '1/4"',
    7.9375: '5/16"',
    9.525:  '3/8"',
    12.7:   '1/2"',
    15.875: '5/8"',
    19.05:  '3/4"',
    22.225: '7/8"',
    25.4:   '1"',
    28.575: '1-1/8"',
}

BORE_APPLICATION_LABELS_MM = {
    8.0:   "SFU1204 / BK10",
    10.0:  "SFU1605 / BK12",
    12.0:  "SFU2005 / BK15",
    15.0:  "BK17",
    17.0:  "SFU2505 / BK20",
    19.0:  "NEMA 42 Metric",
    19.05: "NEMA 42 Imperial",
    20.0:  "SFU3205 / BK25",
    25.0:  "SFU4005 / BK30",
}

# D-shaft flat offsets (mm from bore center); every entry must be < bore_dia / 2
D_SHAFT_FLAT_DIST_BY_BORE = {
    4.7625: 2.1,
    5.0:    2.2,
    6.0:    2.7,
    6.35:   2.85,
    7.9375: 3.45,
    8.0:    3.5,
    9.525:  4.1,
    10.0:   4.3,
    12.0:   5.2,
    12.7:   5.5,
    14.0:   6.1,
    15.0:   6.5,
    15.875: 6.9,
    16.0:   7.0,
    17.0:   7.4,
    18.0:   7.9,
    19.0:   8.3,
    19.05:  8.35,
    20.0:   8.8,
    22.0:   9.6,
    22.225: 9.75,
    24.0:   10.5,
    25.0:   11.0,
    25.2:   11.05,
    25.4:   11.15,
    28.0:   12.3,
    28.575: 12.55,
    30.0:   13.2,
}
D_SHAFT_FLAT_DIST_FALLBACK = 3.5
D_SHAFT_FLAT_SIDE = "+x"           # "+x", "-x", "+y", or "-y"

# Keyway specs (DIN 6885 / ANSI B17.1-style): (key_width_mm, hub_depth_t2_mm)
KEYWAY_SPECS_BY_BORE = {
    10.0:   (3.0,    1.4),   # 3x3 mm DIN 6885 key (SFU1605 / BK12)
    12.0:   (4.0,    1.8),   # 4x4 mm DIN 6885 key (SFU2005 / BK15)
    12.7:   (3.175,  1.6),   # 1/8" key
    14.0:   (5.0,    2.3),
    15.0:   (5.0,    2.3),
    15.875: (4.7625, 2.4),   # 3/16" key (5/8" shaft)
    16.0:   (5.0,    2.3),
    17.0:   (5.0,    2.3),   # 5x5 mm DIN 6885 key (SFU2505 / BK20)
    18.0:   (6.0,    3.5),
    19.0:   (6.0,    2.8),   # 6x6 mm DIN 6885 key (NEMA 42 metric shaft)
    19.05:  (4.7625, 2.4),   # 3/16" ANSI B17.1 key (NEMA 42 3/4" shaft)
    20.0:   (6.0,    2.8),   # 6x6 mm DIN 6885 key (SFU3205 / BK25)
    22.0:   (6.0,    2.8),
    22.225: (4.7625, 2.4),   # 3/16" ANSI B17.1 key (7/8" shaft)
    24.0:   (8.0,    3.3),
    25.0:   (8.0,    3.3),   # 8x7 mm DIN 6885 key (SFU4005 / BK30)
    25.2:   (8.0,    3.3),   # 8x7 mm DIN 6885 key (25.2 mm shaft)
    25.4:   (6.35,   3.3),   # 1/4" ANSI B17.1 key (1" shaft)
    28.0:   (8.0,    3.3),
    28.575: (6.35,   3.3),   # 1/4" ANSI B17.1 key (1-1/8" shaft)
    30.0:   (8.0,    3.3),
}
KEYWAY_SIDE = "+x"                       # "+x", "-x", "+y", or "-y"
KEYWAY_WIDTH_CLEARANCE_MM = 0.03         # Snug zero-backlash side fit (~0.0012" total)
KEYWAY_TOP_CLEARANCE_MM = 0.25           # Radial clearance over key top to prevent wedging/runout
KEYWAY_CORNER_RELIEF_RADIUS_MM = 0.45    # Tangent corner relief radius (0.0 to disable)

# Hub geometry (flangeless, stacked directly on top of the belt track)
HUB_HEIGHT = 15.0                  # Axial height of hub boss above Z_TEETH_END (mm)
HUB_WALL_TARGET_MM = 8.0           # Target radial wall thickness (mm)
HUB_ROOT_MARGIN_MM = 0.0           # Keep hub radius <= r_root + margin when possible
HUB_ALLOW_EXPAND_FOR_SCREW = True  # Expand hub OD past r_root (with 45-deg lip) for Allen depth

# Belt axial clearance tolerance built into every pulley tooth-rim height
BELT_WIDTH_TOLERANCE_MM = 0.8      # +0.8 mm axial clearance above nominal 5M belt width

# Set-screw tiers by bore diameter:
#   < 10.0 mm  -> M3 (pilot 2.50 mm)
#   10.0-13.99 -> M4 (pilot 3.30 mm)
#   14.0-19.99 -> M5 (pilot 4.20 mm)
#   >= 20.0 mm -> M6 (pilot 5.00 mm)
# (max_bore_exclusive, label, major_mm, pilot_mm, min_wall_mm, outer_clearance_mm, edge_margin_mm)
SET_SCREW_TIERS = (
    (10.0,  "M3", 3.0, 2.50, 2.4, 1.2, 3.0),
    (14.0,  "M4", 4.0, 3.30, 3.0, 1.3, 3.5),
    (20.0,  "M5", 5.0, 4.20, 4.0, 1.5, 3.8),
    (999.0, "M6", 6.0, 5.00, 5.0, 1.8, 4.5),
)
SET_SCREW_MODE = "auto"            # "auto", "on_key_or_flat", "opposed_180", "dual_90", "quad_90"
SET_SCREW_ANGLES_DEG = (0.0, 90.0)
SET_SCREW_OVER_KEY_MIN_WALL_MM = 999.0  # Keep auto set-screw opposite key unless overridden
SET_SCREW_DEPTH_MM = 6.0                # Target radial depth past inner datum (bore/flat/key)


def get_set_screw_spec(bore_dia):
    for max_bore, label, major_mm, pilot_mm, min_wall, outer_clr, edge_margin in SET_SCREW_TIERS:
        if bore_dia < max_bore:
            return {
                "label": label,
                "major_mm": major_mm,
                "pilot_mm": pilot_mm,
                "min_wall_mm": min_wall,
                "outer_clearance_mm": outer_clr,
                "edge_margin_mm": edge_margin,
            }
    return {
        "label": "M6",
        "major_mm": 6.0,
        "pilot_mm": 5.00,
        "min_wall_mm": 5.0,
        "outer_clearance_mm": 1.8,
        "edge_margin_mm": 4.5,
    }


ACTIVE_SET_SCREW = get_set_screw_spec(DEFAULT_BORE)


def format_bore_label(bore_dia):
    frac = IMPERIAL_LABELS_MM.get(bore_dia)
    app_note = BORE_APPLICATION_LABELS_MM.get(bore_dia)
    ss_lbl = get_set_screw_spec(bore_dia)["label"]
    base = f"{bore_dia:g} mm ({frac})" if frac else f"{bore_dia:g} mm"
    if app_note:
        return f"{base} [{app_note} | {ss_lbl}]"
    return f"{base} [{ss_lbl}]"


def get_d_shaft_flat_dist(bore_dia):
    if bore_dia in D_SHAFT_FLAT_DIST_BY_BORE:
        return D_SHAFT_FLAT_DIST_BY_BORE[bore_dia]
    return min(D_SHAFT_FLAT_DIST_FALLBACK, bore_dia * 0.5 - 0.3)


def get_keyway_spec(bore_dia):
    if bore_dia in KEYWAY_SPECS_BY_BORE:
        return KEYWAY_SPECS_BY_BORE[bore_dia]
    if bore_dia < 10.0:
        return None
    w = max(2.5, round(bore_dia * 0.28, 2))
    t2 = max(1.2, round(w * 0.42, 2))
    return (w, t2)


def get_side_angle_deg(side_str):
    side = (side_str or "+x").strip().lower()
    return {
        "+x": 0.0,
        "+y": 90.0,
        "-x": 180.0,
        "-y": 270.0,
    }.get(side, 0.0)


def select_from_list(title, prompt, options, default_value, format_item=str):
    """Prompt user to pick one item from a list (Qt dialog in GUI, numbered list in CLI)."""
    labels = [format_item(opt) for opt in options]
    default_idx = options.index(default_value) if default_value in options else 0

    if App.GuiUp:
        qt = None
        for mod_name in ("PySide", "PySide2", "PySide6"):
            try:
                m = __import__(mod_name, fromlist=["QtWidgets"])
                qt = getattr(m, "QtWidgets", None)
                if qt is not None:
                    break
            except ImportError:
                continue

        if qt is not None:
            parent = None
            try:
                import FreeCADGui as Gui
                parent = Gui.getMainWindow()
            except Exception:
                parent = None

            chosen_label, ok = qt.QInputDialog.getItem(
                parent,
                title,
                prompt,
                labels,
                default_idx,
                False,
            )
            if ok and chosen_label in labels:
                return options[labels.index(chosen_label)]
            return options[default_idx]

    print(f"\n{title} — {prompt}")
    for idx, lbl in enumerate(labels, start=1):
        marker = " (default)" if idx - 1 == default_idx else ""
        print(f"  {idx}. {lbl}{marker}")

    try:
        raw = input(f"Enter choice [1-{len(labels)}] (default {default_idx + 1}): ").strip()
    except EOFError:
        return options[default_idx]

    if not raw:
        return options[default_idx]
    if raw.isdigit():
        num = int(raw)
        if 1 <= num <= len(labels):
            return options[num - 1]
    print(f"  [invalid choice '{raw}', using {labels[default_idx]}]")
    return options[default_idx]


BORE_DIA = select_from_list(
    title="HTD 5M Hubbed Pulley (No Flange) — Bore Selection",
    prompt="Select bore diameter (SFUxx, NEMA 42, metric, or imperial up to 30 mm):",
    options=BORE_OPTIONS,
    default_value=DEFAULT_BORE,
    format_item=format_bore_label,
)

ACTIVE_SET_SCREW = get_set_screw_spec(BORE_DIA)
ACTIVE_FLAT_DIST = get_d_shaft_flat_dist(BORE_DIA)
ACTIVE_KEYWAY = get_keyway_spec(BORE_DIA)

BORE_STYLE = select_from_list(
    title="HTD 5M Hubbed Pulley (No Flange) — Bore Style",
    prompt="Select round bore, D-shaft bore, or keyed shaft bore:",
    options=BORE_STYLE_OPTIONS,
    default_value=DEFAULT_BORE_STYLE if ACTIVE_KEYWAY else "d_shaft",
    format_item=lambda s: {
        "round": "Round Bore",
        "d_shaft": f"D-Shaft (flat dist = {ACTIVE_FLAT_DIST:g} mm, side = {D_SHAFT_FLAT_SIDE})",
        "keyed": (
            f"Keyed Shaft (w={ACTIVE_KEYWAY[0]:g} mm, t2={ACTIVE_KEYWAY[1]:g} mm, side={KEYWAY_SIDE})"
            if ACTIVE_KEYWAY else "Keyed Shaft (N/A < 10mm, fallback round)"
        ),
    }[s],
)

TEETH = select_from_list(
    title="HTD 5M Hubbed Pulley (No Flange) — Tooth Count",
    prompt="Select number of teeth (12 to 92):",
    options=TEETH_OPTIONS,
    default_value=DEFAULT_TEETH,
    format_item=lambda z: f"{z} teeth",
)

BELT_WIDTH_NOMINAL = select_from_list(
    title="HTD 5M Hubbed Pulley (No Flange) — Belt Width",
    prompt=f"Select nominal HTD 5M belt width (+{BELT_WIDTH_TOLERANCE_MM:g} mm clearance applied):",
    options=BELT_WIDTH_NOMINAL_OPTIONS,
    default_value=DEFAULT_BELT_WIDTH_NOMINAL,
    format_item=lambda w: f"{w:g} mm nominal ({w + BELT_WIDTH_TOLERANCE_MM:g} mm actual)",
)

# ==============================================================================
# HTD 5M HUBBED (NO FLANGE) GEOMETRY — FLAT ON Z = 0 BUILD PLATE
# ==============================================================================
HTD_PITCH_MM = 5.0                 # 5M pitch = 5.00 mm
HTD_OD_OFFSET = 1.143              # Standard 5M OD reduction from pitch diameter
HTD_TOOTH_DEPTH = 1.93             # Radial tooth depth inside OD

PITCH_DIA = TEETH * HTD_PITCH_MM / math.pi
OUTER_DIA = PITCH_DIA - HTD_OD_OFFSET
ROOT_DIA = OUTER_DIA - 2.0 * HTD_TOOTH_DEPTH

Z_TEETH_START = 0.0
BELT_WIDTH = BELT_WIDTH_NOMINAL + BELT_WIDTH_TOLERANCE_MM
Z_TEETH_END = BELT_WIDTH
Z_HUB_START = Z_TEETH_END
TOTAL_HEIGHT = Z_TEETH_END + HUB_HEIGHT

SET_SCREW_DIA = ACTIVE_SET_SCREW["pilot_mm"]
SET_SCREW_Z = max(
    Z_HUB_START + ACTIVE_SET_SCREW["edge_margin_mm"],
    min(TOTAL_HEIGHT - ACTIVE_SET_SCREW["edge_margin_mm"], Z_HUB_START + HUB_HEIGHT * 0.5),
)


def get_screw_datum_radius(bore_dia, bore_style, angle_deg):
    """Return inner radius from shaft center to the actual mating surface at angle_deg."""
    r_bore = bore_dia * 0.5
    ang_norm = angle_deg % 360.0

    if bore_style == "keyed":
        spec = get_keyway_spec(bore_dia)
        key_ang = get_side_angle_deg(KEYWAY_SIDE) % 360.0
        if spec is not None and abs(((ang_norm - key_ang + 180.0) % 360.0) - 180.0) < 1e-6:
            _, key_t2 = spec
            return r_bore + key_t2 + KEYWAY_TOP_CLEARANCE_MM
        return r_bore

    if bore_style == "d_shaft":
        flat_ang = get_side_angle_deg(D_SHAFT_FLAT_SIDE) % 360.0
        if abs(((ang_norm - flat_ang + 180.0) % 360.0) - 180.0) < 1e-6:
            flat_dist = get_d_shaft_flat_dist(bore_dia)
            return max(-r_bore + 0.15, min(r_bore - 0.15, flat_dist))
        return r_bore

    return r_bore


def required_screw_wall_mm(ss_spec):
    """Radial wall required from inner datum, capped at SET_SCREW_DEPTH_MM."""
    req = max(
        ss_spec["min_wall_mm"],
        ss_spec["pilot_mm"] + ss_spec["outer_clearance_mm"],
    )
    return min(req, SET_SCREW_DEPTH_MM)


def compute_set_screw_angles(bore_style, r_bore, r_hub):
    """Apply Allen set-screw positioning rules based on bore style and hub wall margin."""
    wall_hub = r_hub - r_bore
    mode = (SET_SCREW_MODE or "auto").strip().lower()
    if bore_style == "keyed":
        key_ang = get_side_angle_deg(KEYWAY_SIDE)
        opp_ang = (key_ang + 180.0) % 360.0
        if mode == "on_key_or_flat":
            return [key_ang]
        if mode == "dual_90":
            return [opp_ang, (opp_ang + 90.0) % 360.0]
        if mode == "quad_90":
            return [(opp_ang + 90.0 * i) % 360.0 for i in range(4)]
        if mode == "auto":
            if wall_hub >= SET_SCREW_OVER_KEY_MIN_WALL_MM:
                return [key_ang]
            return [opp_ang]
        return [opp_ang]

    if bore_style == "d_shaft":
        flat_ang = get_side_angle_deg(D_SHAFT_FLAT_SIDE)
        if mode == "opposed_180":
            return [flat_ang, (flat_ang + 180.0) % 360.0]
        if mode == "quad_90":
            return [(flat_ang + 90.0 * i) % 360.0 for i in range(4)]
        return [flat_ang]

    if mode == "opposed_180":
        return [0.0, 180.0]
    if mode == "quad_90":
        return [0.0, 90.0, 180.0, 270.0]
    return list(SET_SCREW_ANGLES_DEG)


def compute_hub_radius(bore_dia, bore_style, r_root, ss_spec=ACTIVE_SET_SCREW):
    """Compute hub OD: 8 mm wall target, capped at r_root unless set screw needs depth."""
    r_bore = bore_dia * 0.5
    spec = get_keyway_spec(bore_dia) if bore_style == "keyed" else None
    key_t2_clr = (spec[1] + KEYWAY_TOP_CLEARANCE_MM) if spec is not None else 0.0

    r_target = r_bore + key_t2_clr + HUB_WALL_TARGET_MM
    r_root_cap = r_root + HUB_ROOT_MARGIN_MM
    r_hub = min(r_target, r_root_cap) if r_root_cap > r_bore else r_target

    if not HUB_ALLOW_EXPAND_FOR_SCREW:
        return round(r_hub, 6)

    req_wall = required_screw_wall_mm(ss_spec)

    # Pass 1: initial angles against baseline hub
    set_angles = compute_set_screw_angles(bore_style, r_bore, r_hub)
    for ang in set_angles:
        r_needed = get_screw_datum_radius(bore_dia, bore_style, ang) + req_wall
        if r_needed > r_hub:
            r_hub = r_needed

    # Pass 2: re-evaluate angles after expansion
    set_angles_final = compute_set_screw_angles(bore_style, r_bore, r_hub)
    for ang in set_angles_final:
        r_needed = get_screw_datum_radius(bore_dia, bore_style, ang) + req_wall
        if r_needed > r_hub:
            r_hub = r_needed

    return round(r_hub, 6)


def validate_hub_and_set_screw_margins(bore_dia, bore_style, teeth, r_bore, r_hub, set_angles, ss_spec):
    """Validate hub wall thickness from the actual bore/key/D-flat datum and axial margins."""
    req_wall = required_screw_wall_mm(ss_spec)

    for ang in set_angles:
        ang_norm = ang % 360.0
        r_inner = get_screw_datum_radius(bore_dia, bore_style, ang_norm)
        wall_in_hub = r_hub - r_inner
        if wall_in_hub < (req_wall - 1e-6):
            raise ValueError(
                f"Insufficient hub wall at {ang_norm:g} deg for {teeth}T / {format_bore_label(bore_dia)} "
                f"({bore_style}, {ss_spec['label']}): {wall_in_hub:.2f} mm < required {req_wall:.2f} mm "
                f"(datum r={r_inner:.2f} mm, hub r={r_hub:.2f} mm)."
            )

    if HUB_HEIGHT < (2.0 * ss_spec["edge_margin_mm"]):
        raise ValueError(
            f"HUB_HEIGHT ({HUB_HEIGHT:.2f} mm) is too short for {ss_spec['label']} axial margin "
            f"(required >= {2.0 * ss_spec['edge_margin_mm']:.2f} mm)."
        )


def upsert_feature(doc_obj, name, shape, label):
    obj = doc_obj.getObject(name)
    if obj is None:
        obj = doc_obj.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label = label
    if hasattr(obj, "ViewObject") and obj.ViewObject is not None:
        obj.ViewObject.Visibility = True
    return obj


def apply_cuts(base_shape, tools):
    cur = base_shape
    for t in tools:
        if t is None or t.isNull():
            continue
        try:
            nxt = cur.cut(t)
            if nxt and not nxt.isNull():
                cur = nxt
        except Exception as e:
            print(f"  [skip cut] {e}")
    return cur


def make_bore_cutter(bore_dia, z_min, z_max, bore_style="round", flat_dist=None, flat_side="+x", key_side="+x"):
    """Build a round, D-shaft, or keyed-shaft bore cutter with corner-relieved keyway."""
    r = bore_dia * 0.5
    h = z_max - z_min
    cyl = Part.makeCylinder(r, h, App.Vector(0.0, 0.0, z_min))

    if bore_style == "round":
        return cyl

    if bore_style == "d_shaft":
        raw_dist = get_d_shaft_flat_dist(bore_dia) if flat_dist is None else float(flat_dist)
        d_dist = max(-r + 0.15, min(r - 0.15, raw_dist))
        side = (flat_side or "+x").strip().lower()
        span = r * 4.0 + 4.0
        if side == "-x":
            cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(d_dist - span, -span * 0.5, z_min - 1.0))
        elif side == "+y":
            cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(-span * 0.5, d_dist, z_min - 1.0))
        elif side == "-y":
            cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(-span * 0.5, d_dist - span, z_min - 1.0))
        else:
            cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(d_dist, -span * 0.5, z_min - 1.0))
        return cyl.cut(cutter_box)

    if bore_style == "keyed":
        spec = get_keyway_spec(bore_dia)
        if spec is None:
            return cyl
        key_w, key_t2 = spec
        w_cut = key_w + KEYWAY_WIDTH_CLEARANCE_MM
        depth_cut = key_t2 + KEYWAY_TOP_CLEARANCE_MM
        x_roof = r + depth_cut
        y_half = w_cut * 0.5

        key_cutter = Part.makeBox(
            depth_cut + 0.5,
            w_cut,
            h + 2.0,
            App.Vector(r - 0.5, -y_half, z_min - 1.0),
        )

        r_rel = min(KEYWAY_CORNER_RELIEF_RADIUS_MM, y_half * 0.45, depth_cut * 0.45)
        if r_rel > 0.05:
            # Tangent relief cylinders at both outer corners (eliminates 90-deg stress risers)
            cx = x_roof - r_rel
            cy = y_half - r_rel
            for sy in (-1.0, 1.0):
                rel_cyl = Part.makeCylinder(
                    r_rel,
                    h + 2.0,
                    App.Vector(cx, sy * cy, z_min - 1.0),
                )
                key_cutter = key_cutter.fuse(rel_cyl)

        key_cutter.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), get_side_angle_deg(key_side))
        return cyl.fuse(key_cutter)

    return cyl


def make_htd_groove_cutter(step_angle_deg, z_min, z_max, r_outer, r_root):
    """Build a true U-shaped HTD 5M tooth-valley cutter in XY and extrude along +Z."""
    ang_valley = math.radians(step_angle_deg * 0.5)
    r_valley = 0.5 * (r_outer + r_root)

    pitch_arc = 2.0 * math.pi * r_valley / TEETH
    r_u = min(1.60, max(0.85, 0.36 * pitch_arc))

    r_arc_center = r_root + r_u * 0.65
    r_out = r_outer + 0.5

    ang_span_out = min(0.45 * math.radians(step_angle_deg), (1.35 * r_u) / max(r_valley, 1.0))
    ang_span_in = min(0.35 * math.radians(step_angle_deg), r_u / max(r_arc_center, 1.0))

    a_out_l = ang_valley - ang_span_out
    a_out_r = ang_valley + ang_span_out
    a_in_l = ang_valley - ang_span_in
    a_in_r = ang_valley + ang_span_in

    p_out_l = App.Vector(r_out * math.cos(a_out_l), r_out * math.sin(a_out_l), 0.0)
    p_out_r = App.Vector(r_out * math.cos(a_out_r), r_out * math.sin(a_out_r), 0.0)
    p_in_l = App.Vector(r_arc_center * math.cos(a_in_l), r_arc_center * math.sin(a_in_l), 0.0)
    p_in_r = App.Vector(r_arc_center * math.cos(a_in_r), r_arc_center * math.sin(a_in_r), 0.0)

    r_u_deep = max(0.9, r_arc_center - r_u * 0.65)
    p_u_bot = App.Vector(r_u_deep * math.cos(ang_valley), r_u_deep * math.sin(ang_valley), 0.0)

    p_flank_l = App.Vector(
        0.5 * (r_out + r_arc_center) * math.cos(0.5 * (a_out_l + a_in_l)),
        0.5 * (r_out + r_arc_center) * math.sin(0.5 * (a_out_l + a_in_l)),
        0.0,
    )
    p_flank_r = App.Vector(
        0.5 * (r_out + r_arc_center) * math.cos(0.5 * (a_out_r + a_in_r)),
        0.5 * (r_out + r_arc_center) * math.sin(0.5 * (a_out_r + a_in_r)),
        0.0,
    )

    flank_l = Part.Arc(p_out_l, p_flank_l, p_in_l).toShape()
    u_bottom = Part.Arc(p_in_l, p_u_bot, p_in_r).toShape()
    flank_r = Part.Arc(p_in_r, p_flank_r, p_out_r).toShape()
    top_cap = Part.makeLine(p_out_r, p_out_l)

    wire = Part.Wire([flank_l, u_bottom, flank_r, top_cap])
    prism = Part.Face(wire).extrude(App.Vector(0.0, 0.0, (z_max - z_min) + 1.0))
    prism.translate(App.Vector(0.0, 0.0, z_min - 0.5))
    return prism


def make_hub_solid(r_hub, r_od, z_start, hub_height):
    """
    Build hub boss stacked on top of the belt track.
    - Normal case (r_hub <= r_od): plain straight cylinder.
    - Oversized hub (r_hub > r_od): 45-degree printable transition cone from r_od to r_hub,
      then straight cylinder of length hub_height.
    """
    if r_hub > r_od + 1e-4:
        ramp_h = r_hub - r_od  # 1:1 radial:axial = exact 45-degree slope
        ramp = Part.makeCone(r_od, r_hub, ramp_h, App.Vector(0.0, 0.0, z_start))
        boss = Part.makeCylinder(r_hub, hub_height, App.Vector(0.0, 0.0, z_start + ramp_h))
        return ramp.fuse(boss), ramp_h

    boss = Part.makeCylinder(r_hub, hub_height, App.Vector(0.0, 0.0, z_start))
    return boss, 0.0


def build_htd_5m_hub_no_flange_pulley():
    if BORE_STYLE == "d_shaft" and abs(ACTIVE_FLAT_DIST) >= (BORE_DIA * 0.5):
        raise ValueError(
            f"Invalid D-shaft flat offset ({ACTIVE_FLAT_DIST:g} mm) for {BORE_DIA:g} mm bore "
            f"(must be < {BORE_DIA * 0.5:g} mm)."
        )

    r_od = OUTER_DIA * 0.5
    r_root = ROOT_DIA * 0.5
    r_bore = BORE_DIA * 0.5
    r_hub = compute_hub_radius(BORE_DIA, BORE_STYLE, r_root, ACTIVE_SET_SCREW)

    set_angles = compute_set_screw_angles(BORE_STYLE, r_bore, r_hub)
    validate_hub_and_set_screw_margins(
        bore_dia=BORE_DIA,
        bore_style=BORE_STYLE,
        teeth=TEETH,
        r_bore=r_bore,
        r_hub=r_hub,
        set_angles=set_angles,
        ss_spec=ACTIVE_SET_SCREW,
    )

    tooth_rim = Part.makeCylinder(r_od, BELT_WIDTH, App.Vector(0.0, 0.0, Z_TEETH_START))
    hub_boss, ramp_h = make_hub_solid(
        r_hub=r_hub,
        r_od=r_od,
        z_start=Z_HUB_START,
        hub_height=HUB_HEIGHT,
    )
    body = tooth_rim.fuse(hub_boss)

    if ramp_h > 0.0:
        print(
            f"  [hub note] Hub OD ({2.0 * r_hub:.2f} mm) > Pulley OD ({2.0 * r_od:.2f} mm): "
            f"added 45-deg printable ramp (h={ramp_h:.2f} mm)."
        )

    z_hub_cyl_start = Z_HUB_START + ramp_h
    total_h = z_hub_cyl_start + HUB_HEIGHT
    set_screw_z = max(
        z_hub_cyl_start + ACTIVE_SET_SCREW["edge_margin_mm"],
        min(total_h - ACTIVE_SET_SCREW["edge_margin_mm"], z_hub_cyl_start + HUB_HEIGHT * 0.5),
    )

    cuts = []
    step_deg = 360.0 / TEETH

    for i in range(TEETH):
        cutter = make_htd_groove_cutter(
            step_angle_deg=step_deg,
            z_min=Z_TEETH_START,
            z_max=Z_TEETH_END,
            r_outer=r_od,
            r_root=r_root,
        )
        cutter.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), i * step_deg)
        cuts.append(cutter)

    cuts.append(
        make_bore_cutter(
            bore_dia=BORE_DIA,
            z_min=-1.0,
            z_max=total_h + 1.0,
            bore_style=BORE_STYLE,
            flat_dist=ACTIVE_FLAT_DIST,
            flat_side=D_SHAFT_FLAT_SIDE,
            key_side=KEYWAY_SIDE,
        )
    )

    r_inner_start = max(0.0, (ACTIVE_FLAT_DIST - 1.0) if BORE_STYLE == "d_shaft" else (r_bore - 1.0))
    radial_len = max(2.0, (r_hub + 1.0) - r_inner_start)

    for ang_deg in set_angles:
        ss = Part.makeCylinder(SET_SCREW_DIA * 0.5, radial_len)
        ss.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 1.0, 0.0), 90.0)
        ss.translate(App.Vector(r_inner_start, 0.0, set_screw_z))
        ss.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), ang_deg)
        cuts.append(ss)

    shape = apply_cuts(body, cuts)
    style_tag = {"round": "mm", "d_shaft": "mmD", "keyed": "mmK"}[BORE_STYLE]
    bore_tag = f"{BORE_DIA:g}{style_tag}"
    width_tag = f"W{BELT_WIDTH_NOMINAL:g}p{BELT_WIDTH_TOLERANCE_MM:g}"
    name = f"Pulley_HTD5M_{TEETH}T_HubNoFlange_{width_tag}_{bore_tag}"
    obj = upsert_feature(doc, name, shape, name)
    obj.addProperty("App::PropertyFloat", "HubRadiusMM", "Pulley", "Computed hub outer radius").HubRadiusMM = r_hub
    obj.addProperty("App::PropertyFloat", "HubRampHeightMM", "Pulley", "45-deg hub transition height").HubRampHeightMM = ramp_h
    obj.addProperty("App::PropertyFloat", "SetScrewZMM", "Pulley", "Set-screw Z axis height").SetScrewZMM = set_screw_z
    return obj


try:
    pulley_obj = build_htd_5m_hub_no_flange_pulley()
    bb = pulley_obj.Shape.BoundBox
    r_hub_used = pulley_obj.HubRadiusMM
    ramp_h_used = pulley_obj.HubRampHeightMM
    set_screw_z_used = pulley_obj.SetScrewZMM
    set_angles_used = compute_set_screw_angles(BORE_STYLE, BORE_DIA * 0.5, r_hub_used)
    print(
        f"[OK] {pulley_obj.Label}: X=[{bb.XMin:.2f},{bb.XMax:.2f}] "
        f"Y=[{bb.YMin:.2f},{bb.YMax:.2f}] Z=[{bb.ZMin:.2f},{bb.ZMax:.2f}] "
        f"Belt={BELT_WIDTH_NOMINAL:g}+{BELT_WIDTH_TOLERANCE_MM:g}={BELT_WIDTH:g}mm "
        f"HubDia={2.0 * r_hub_used:.2f}mm RampH={ramp_h_used:.2f}mm HubH={HUB_HEIGHT:.1f}mm "
        f"Style={BORE_STYLE} Angles={set_angles_used} "
        f"SetScrew={ACTIVE_SET_SCREW['label']} (pilot={SET_SCREW_DIA:.2f}mm) Z={set_screw_z_used:.2f}"
    )
    doc.recompute()
    print("[DONE] Script finished.")
except Exception as e:
    print(f"[ERROR] {DOC_NAME}: {e}", file=sys.stderr)
    raise
