 # ==============================================================================
# MIT License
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
# The above copyright notice shall be included in all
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
# Project : HTD-5M-Pulley-Creator-FreeCAD-Python
# Version : v1.2.14
# ==============================================================================

import math
import FreeCAD as App
import Part

DOC_NAME = "Pulley_HTD_5M_BoltedFlanges"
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
HUB_OPTIONS = [True, False]         # True = With Hub, False = Hubless
FLANGE_OPTIONS = [True, False]      # True = Generate flanges, False = Pulley only
TEETH_OPTIONS = list(range(14, 61))   # Small/thin-hub/thin-key-crown counts auto-switch to glue-on
BELT_WIDTH_OPTIONS = [9.0, 10.0, 15.0, 20.0, 25.0, 30.0]

DEFAULT_BORE = 14.0
DEFAULT_BORE_STYLE = "d_shaft"
DEFAULT_USE_HUB = True
DEFAULT_USE_FLANGES = True
DEFAULT_TEETH = 44
DEFAULT_BELT_WIDTH = 15.0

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

# Keyway lookup strictly split by standard (no cross-standard fallback):
#   Imperial bores -> ANSI B17.1 keys only
#   Metric bores >= 6 mm -> DIN 6885-1 metric keys only
#   < 6 mm (e.g. 4.7625, 5.0) -> None (not keyed; emits warning and falls back to round bore)
KEYWAY_BY_BORE = {
    4.7625: None,
    5.0:    None,
    6.0:    ("DIN",  2.00,   1.00),
    6.35:   ("ANSI", 2.381,  1.22),   # 1/4" bore, 3/32" key
    7.9375: ("ANSI", 2.381,  1.22),   # 5/16" bore, 3/32" key
    8.0:    ("DIN",  2.00,   1.00),   # SFU1204 / BK10
    9.525:  ("ANSI", 2.381,  1.22),   # 3/8" bore, 3/32" key
    10.0:   ("DIN",  3.00,   1.40),   # SFU1605 / BK12
    12.0:   ("DIN",  4.00,   1.80),   # SFU2005 / BK15
    12.7:   ("ANSI", 3.175,  1.63),   # 1/2" bore, 1/8" key
    14.0:   ("DIN",  5.00,   2.76),   # 4.99 mm CAD width, 2.76 mm depth
    15.0:   ("DIN",  5.00,   2.30),   # BK17
    15.875: ("ANSI", 4.7625, 2.40),   # 5/8" bore, 3/16" key
    16.0:   ("DIN",  5.00,   2.30),
    17.0:   ("DIN",  5.00,   2.30),   # SFU2505 / BK20
    18.0:   ("DIN",  6.00,   3.50),
    19.0:   ("DIN",  6.00,   2.80),   # NEMA 42 metric shaft (6x6 mm)
    19.05:  ("ANSI", 4.7625, 2.40),   # NEMA 42 imperial shaft (3/4", 3/16" key)
    20.0:   ("DIN",  6.00,   2.80),   # SFU3205 / BK25
    22.0:   ("DIN",  6.00,   2.80),
    22.225: ("ANSI", 4.7625, 2.40),   # 7/8" bore, 3/16" key
    24.0:   ("DIN",  8.00,   3.30),
    25.0:   ("DIN",  8.00,   3.30),   # SFU4005 / BK30
    25.2:   ("DIN",  8.00,   3.30),   # 25.2 mm shaft
    25.4:   ("ANSI", 6.35,   3.30),   # 1" bore, 1/4" key
    28.0:   ("DIN",  8.00,   3.30),
    28.575: ("ANSI", 6.35,   3.30),   # 1-1/8" bore, 1/4" key
    30.0:   ("DIN",  8.00,   3.30),
}
KEYWAY_ANGLE_DEG = 0.0                # Aligns with +X datum by default
KEYWAY_FIT_INTERFERENCE_MM = 0.01     # Target 0.00 to -0.02 mm interference in CAD
KEYWAY_HUB_RELIEF_DEPTH_MM = 0.0      # 0.0 = no extra pocket depth behind keyseat
KEYWAY_RELIEF_FILLET_MM = 0.0         # 0.0 = clean flat walls for CAD/boolean checks
KEYWAY_ROOT_MARGIN_MM = 3.5           # Minimum PETG wall from keyway floor to tooth root
KEYWAY_SET_SCREW_MIN_THREAD_MM = 5.0  # Min radial span below tooth root for over-key set screw
KEYWAY_SET_SCREW_FALLBACK_OPP = False # True to allow 180-deg opposite fallback when < 5.0 mm

FACE_CLEARANCE_MM = 2.0            # Extra axial rim width beyond belt width (mm)
BELT_WIDTH_ADD_MM = 1.2            # Belt-width allowance added to face width (mm)
HUB_LEN = 8.0                      # Hub height along +Z above toothed face (mm)
HUB_DIA = 28.0                     # Nominal hub outer diameter when un-flanged (mm)

# Flange policy: 2.0 mm root margin; auto-switch to glue-on if bore-to-bolt, hub wall,
# keyway-to-root PETG margin, or set-screw holding radius is insufficient
FLANGE_THICKNESS = 1.8             # Thick enough to seat M2 flathead countersink cleanly
FLANGE_OVERHANG_RAD = 2.2          # Extra radius past pulley OD (mm)
FLANGE_LAYOUT_GAP_MM = 8.0         # Spacing between rendered pulley and side-by-side flanges
BOSS_HEIGHT_MM = 1.2               # Registration shoulder height on each end (mm)
PRESS_FIT_DELTA_MM = 0.025         # Diametral press-fit target: Boss/Hub OD = Flange ID + delta
BOLT_ROTATION_OFFSET_DEG = 15.0    # Rotate 1.69 pilot & flange patterns away from set screws
BOLT_ANGLES_BOT_DEG = tuple((a + BOLT_ROTATION_OFFSET_DEG) % 360.0 for a in (60.0, 180.0, 300.0))
BOLT_ANGLES_TOP_DEG = tuple((a + BOLT_ROTATION_OFFSET_DEG) % 360.0 for a in (0.0, 120.0, 240.0))
BOLT_ROOT_MARGIN_MM = 2.0          # Keep bolt circle >= 2.0 mm inside tooth root
M2_PILOT_DIA = 1.69                # Self-forming M2 pilot (blind, on main rim only)
M2_CLEARANCE_DIA = 2.0             # 2 mm flange bolt holes
M2_FLATHEAD_HEAD_DIA = 3.8         # M2 countersunk head major diameter (mm)
M2_FLATHEAD_DEPTH = 1.1            # Single-face countersink depth on each flange (mm)
M2_SCREW_LEN = 8.0                 # M2x8 fasteners (mm)
MIN_BORE_TO_BOLT_RAD_MM = 3.4      # Min radial distance from bore wall to bolt circle center (mm)
MIN_BOSS_RAD_WALL_MM = 1.2         # Min radial wall thickness for registration boss outside bore (mm)
MIN_HUB_RAD_WALL_MM = 3.2          # Min radial hub wall outside bore for PETG strength (mm)
MIN_SET_SCREW_HOLD_RAD_MM = 5.5    # Min radial hub wall behind set-screw/key datum
MIN_WEB_MM = 1.5                   # Minimum solid web left at bottom of blind holes (mm)
MIN_SET_SCREW_CLEAR_DEG = 10.0     # Minimum angular guard vs any active set-screw axis

# 4-tier Allen set-screw sizing rules by bore diameter (cut-tap pilot diameters):
#   < 10.0 mm  -> M3 (pilot 2.50 mm)
#   10.0-13.99 -> M4 (pilot 3.30 mm)
#   14.0-19.99 -> M5 (pilot 4.20 mm)
#   >= 20.0 mm -> M6 (pilot 5.00 mm)
# (max_bore_exclusive, label, major_mm, pilot_mm)
SET_SCREW_TIERS = (
    (10.0,  "M3", 3.0, 2.50),
    (14.0,  "M4", 4.0, 3.30),
    (20.0,  "M5", 5.0, 4.20),
    (999.0, "M6", 6.0, 5.00),
)
SET_SCREW_ANGLES_DEG = (0.0, 90.0)


def get_set_screw_spec(bore_dia):
    for max_bore, label, major_mm, pilot_mm in SET_SCREW_TIERS:
        if bore_dia < max_bore:
            return {"label": label, "major_mm": major_mm, "pilot_mm": pilot_mm}
    return {"label": "M6", "major_mm": 6.0, "pilot_mm": 5.00}


ACTIVE_SET_SCREW = get_set_screw_spec(DEFAULT_BORE)
SET_SCREW_DIA = ACTIVE_SET_SCREW["pilot_mm"]

HTD_PITCH_MM = 5.0
HTD_OD_OFFSET = 1.143
HTD_TOOTH_DEPTH = 2.06


def emit_warning(msg):
    print(msg)
    if hasattr(App, "Console") and hasattr(App.Console, "PrintWarning"):
        App.Console.PrintWarning(msg + "\n")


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
    return KEYWAY_BY_BORE.get(bore_dia)


def get_key_pocket_radius(bore_dia, bore_style):
    r_b = bore_dia * 0.5
    if bore_style != "keyed":
        return r_b
    spec = get_keyway_spec(bore_dia)
    if spec is None:
        return r_b
    _, _, t2 = spec
    return r_b + t2 + KEYWAY_HUB_RELIEF_DEPTH_MM


def get_d_flat_angle_deg(flat_side):
    side = (flat_side or "+x").strip().lower()
    return {
        "+x": 0.0,
        "+y": 90.0,
        "-x": 180.0,
        "-y": 270.0,
    }.get(side, 0.0)


def ang_diff_deg(a, b):
    d = abs((a - b) % 360.0)
    return min(d, 360.0 - d)


def verify_bolt_set_screw_clearance(bot_angles, top_angles, set_angles, min_deg):
    for label, angles in (("Bottom", bot_angles), ("Top", top_angles)):
        for ba in angles:
            for sa in set_angles:
                sep = ang_diff_deg(ba, sa)
                if sep < min_deg:
                    raise ValueError(
                        f"{label} bolt angle {ba:.1f} deg is only {sep:.1f} deg from "
                        f"set-screw angle {sa:.1f} deg (min {min_deg:.1f} deg)."
                    )


def get_active_set_screw_angles(bore_style, bore_dia, ss_spec, root_to_key_thread_mm=None):
    if bore_style == "d_shaft":
        return (get_d_flat_angle_deg(D_SHAFT_FLAT_SIDE),)
    if bore_style == "keyed":
        if root_to_key_thread_mm is not None and root_to_key_thread_mm >= KEYWAY_SET_SCREW_MIN_THREAD_MM:
            return (KEYWAY_ANGLE_DEG % 360.0,)
        emit_warning(
            f"[WARNING] Over-key {ss_spec['label']} set screw omitted for {bore_dia:g}mm keyed bore: "
            f"radial span below tooth root is {0.0 if root_to_key_thread_mm is None else root_to_key_thread_mm:.2f} mm "
            f"(< {KEYWAY_SET_SCREW_MIN_THREAD_MM:.1f} mm required)."
        )
        if KEYWAY_SET_SCREW_FALLBACK_OPP:
            return ((KEYWAY_ANGLE_DEG + 180.0) % 360.0,)
        return ()
    return SET_SCREW_ANGLES_DEG


def get_datum_radius(bore_dia, bore_style):
    r_b = bore_dia * 0.5
    if bore_style == "d_shaft":
        return get_d_shaft_flat_dist(bore_dia)
    if bore_style == "keyed":
        return get_key_pocket_radius(bore_dia, bore_style)
    return r_b


def min_bolted_teeth_for_bore(bore_dia, use_hub=False, bore_style="round"):
    """Smallest HTD 5M tooth count where bolt circle, hub/key holding, and keyway crown fit."""
    r_b = bore_dia * 0.5
    if use_hub:
        datum_r = get_datum_radius(bore_dia, bore_style)
        req_outer_r = max(r_b + MIN_HUB_RAD_WALL_MM, datum_r + MIN_SET_SCREW_HOLD_RAD_MM)
        wall_req = req_outer_r - r_b
    else:
        wall_req = MIN_BOSS_RAD_WALL_MM

    min_bolt_r_req = max(
        r_b + MIN_BORE_TO_BOLT_RAD_MM,
        r_b + wall_req + (M2_FLATHEAD_HEAD_DIA * 0.5) + 0.5,
    )
    effective_root_margin = (
        max(BOLT_ROOT_MARGIN_MM, KEYWAY_ROOT_MARGIN_MM)
        if bore_style == "keyed"
        else BOLT_ROOT_MARGIN_MM
    )
    min_root_r_req = min_bolt_r_req + effective_root_margin

    if bore_style == "keyed" and get_keyway_spec(bore_dia) is not None:
        key_crown_min_root_r = get_key_pocket_radius(bore_dia, "keyed") + KEYWAY_ROOT_MARGIN_MM
        min_root_r_req = max(min_root_r_req, key_crown_min_root_r)

    min_pitch_r_req = min_root_r_req + (HTD_OD_OFFSET * 0.5) + HTD_TOOTH_DEPTH
    return int(math.ceil((2.0 * math.pi * min_pitch_r_req) / HTD_PITCH_MM))


def select_from_list(title, prompt, options, default_value, format_item=str):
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
                parent, title, prompt, labels, default_idx, False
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
    return options[default_idx]


BORE_DIA = select_from_list(
    "HTD 5M Pulley — Bore",
    "Select bore diameter (SFUxx, NEMA 42, metric, or imperial):",
    BORE_OPTIONS,
    DEFAULT_BORE,
    format_bore_label,
)
ACTIVE_SET_SCREW = get_set_screw_spec(BORE_DIA)
SET_SCREW_DIA = ACTIVE_SET_SCREW["pilot_mm"]
ACTIVE_FLAT_DIST = get_d_shaft_flat_dist(BORE_DIA)
ACTIVE_KEYWAY = get_keyway_spec(BORE_DIA)


def format_bore_style(style):
    if style == "d_shaft":
        return f"D-Shaft ({ACTIVE_FLAT_DIST:g} mm, {D_SHAFT_FLAT_SIDE})"
    if style == "keyed":
        if ACTIVE_KEYWAY is None:
            return f"Keyed (N/A for {BORE_DIA:g} mm — warns & falls back to round)"
        std, w, t2 = ACTIVE_KEYWAY
        return f"Keyed ({std}: w={w:g} mm, t2={t2:g} mm)"
    return "Round Bore"


BORE_STYLE_RAW = select_from_list(
    "HTD 5M Pulley — Bore Style",
    "Select bore style:",
    BORE_STYLE_OPTIONS,
    DEFAULT_BORE_STYLE,
    format_bore_style,
)

if BORE_STYLE_RAW == "keyed" and ACTIVE_KEYWAY is None:
    emit_warning(
        f"[WARNING] No standard keyway chart entry for {BORE_DIA:g} mm bore; "
        "falling back to round bore (no keyway cut)."
    )
    BORE_STYLE = "round"
else:
    BORE_STYLE = BORE_STYLE_RAW

USE_HUB = select_from_list(
    "HTD 5M Pulley — Hub",
    "Select hub configuration:",
    HUB_OPTIONS,
    DEFAULT_USE_HUB,
    lambda h: f"With Hub ({HUB_LEN:g} mm)" if h else "Hubless",
)
MIN_BOLTED_TEETH_ACTIVE = min_bolted_teeth_for_bore(
    BORE_DIA, use_hub=USE_HUB, bore_style=BORE_STYLE
)
USE_FLANGES = select_from_list(
    "HTD 5M Pulley — Flanges",
    f"Generate flanges? (Bolted >= {MIN_BOLTED_TEETH_ACTIVE}T for {BORE_DIA:g}mm bore; glue-on below)",
    FLANGE_OPTIONS,
    DEFAULT_USE_FLANGES,
    lambda f: "Yes (2x 1-Piece Flanges)" if f else "No (Pulley Only)",
)
TEETH = select_from_list(
    "HTD 5M Pulley — Teeth",
    f"Select teeth (< {MIN_BOLTED_TEETH_ACTIVE}T uses glue-on flanges):",
    TEETH_OPTIONS,
    DEFAULT_TEETH,
    lambda z: f"{z} teeth" + (" [glue-on flange]" if z < MIN_BOLTED_TEETH_ACTIVE else ""),
)
BELT_WIDTH_SELECTED = select_from_list(
    "HTD 5M Pulley — Belt Width",
    "Select belt width (mm):",
    BELT_WIDTH_OPTIONS,
    DEFAULT_BELT_WIDTH,
    lambda w: f"{w:g} mm belt",
)

# ==============================================================================
# GEOMETRY CALCULATIONS
# ==============================================================================
BELT_WIDTH = BELT_WIDTH_SELECTED + BELT_WIDTH_ADD_MM
FACE_WIDTH = BELT_WIDTH + FACE_CLEARANCE_MM
PITCH_DIA = TEETH * HTD_PITCH_MM / math.pi
OUTER_DIA = PITCH_DIA - HTD_OD_OFFSET
ROOT_DIA = OUTER_DIA - 2.0 * HTD_TOOTH_DEPTH

r_od = OUTER_DIA * 0.5
r_root = ROOT_DIA * 0.5
r_bore = BORE_DIA * 0.5
datum_r = get_datum_radius(BORE_DIA, BORE_STYLE)

key_pocket_r = get_key_pocket_radius(BORE_DIA, BORE_STYLE)
key_to_root_mm = r_root - key_pocket_r
keyway_root_ok = (BORE_STYLE != "keyed") or (key_to_root_mm >= KEYWAY_ROOT_MARGIN_MM)

r_flange_od = r_od + FLANGE_OVERHANG_RAD
target_bolt_r = r_root - BOLT_ROOT_MARGIN_MM
min_flange_id_r = r_bore + MIN_BOSS_RAD_WALL_MM
csk_clear_r = (M2_FLATHEAD_HEAD_DIA * 0.5) + 0.5

hub_wall_bolted = None
set_screw_hold_bolted = None

if not USE_FLANGES:
    r_hub_outer = max(r_bore + 1.5, min(HUB_DIA * 0.5, r_root - 0.5)) if USE_HUB else r_od
    r_boss = r_hub_outer
    r_flange_id = r_boss
    bolt_circle_r = target_bolt_r
    bolted_hub_wall_ok = True
    BOLT_FITS_BORE = False
    BOLTED_FLANGES_ALLOWED = False
    GLUE_ON_FLANGES = False
else:
    if USE_HUB:
        max_hub_r_for_bolts = target_bolt_r - csk_clear_r
        r_hub_bolted = min(HUB_DIA * 0.5, max_hub_r_for_bolts, r_root - 0.5)
        hub_wall_bolted = r_hub_bolted - r_bore
        set_screw_hold_bolted = r_hub_bolted - datum_r
        bolted_hub_wall_ok = (
            (hub_wall_bolted >= MIN_HUB_RAD_WALL_MM)
            and (set_screw_hold_bolted >= MIN_SET_SCREW_HOLD_RAD_MM)
        )

        if bolted_hub_wall_ok and keyway_root_ok:
            r_hub_outer = max(min_flange_id_r, r_hub_bolted)
            r_boss = r_hub_outer
            r_flange_id = max(r_bore + 0.5, r_boss - (PRESS_FIT_DELTA_MM * 0.5))
            min_bolt_r_from_inside = r_hub_outer + csk_clear_r
            bolt_circle_r = min(
                target_bolt_r,
                max(min_bolt_r_from_inside, 0.5 * (r_flange_id + r_flange_od)),
            )
        else:
            min_glue_hub_r = max(
                r_bore + MIN_HUB_RAD_WALL_MM,
                datum_r + MIN_SET_SCREW_HOLD_RAD_MM,
            )
            r_hub_outer = max(min_glue_hub_r, min(HUB_DIA * 0.5, r_root - 0.5))
            r_boss = r_hub_outer
            r_flange_id = max(r_bore + 0.5, r_root - 1.2)
            bolt_circle_r = min(target_bolt_r, 0.5 * (r_flange_id + r_od))
    else:
        bolted_hub_wall_ok = True
        desired_flange_id_r = 2.0 * target_bolt_r - r_flange_od
        if desired_flange_id_r < min_flange_id_r:
            r_flange_id = min_flange_id_r
            bolt_circle_r = min(target_bolt_r, 0.5 * (r_flange_id + r_flange_od))
        else:
            r_flange_id = desired_flange_id_r
            bolt_circle_r = 0.5 * (r_flange_id + r_flange_od)

        r_boss_cap = bolt_circle_r - csk_clear_r
        r_boss = min(r_flange_id + (PRESS_FIT_DELTA_MM * 0.5), r_boss_cap, r_root - 0.25)
        r_hub_outer = r_boss

    BOLT_FITS_BORE = (
        (TEETH >= MIN_BOLTED_TEETH_ACTIVE)
        and bolted_hub_wall_ok
        and keyway_root_ok
        and ((bolt_circle_r - r_bore) >= MIN_BORE_TO_BOLT_RAD_MM)
        and ((r_boss - r_bore) >= MIN_BOSS_RAD_WALL_MM)
        and ((bolt_circle_r - r_boss) >= (M2_FLATHEAD_HEAD_DIA * 0.5))
    )
    BOLTED_FLANGES_ALLOWED = BOLT_FITS_BORE
    GLUE_ON_FLANGES = not BOLT_FITS_BORE

BOSS_DIA = r_boss * 2.0

nominal_engage = max(2.0, M2_SCREW_LEN - FLANGE_THICKNESS)
max_single_side_rim = max(1.5, (FACE_WIDTH - MIN_WEB_MM) * 0.5)
rim_pilot_depth = min(nominal_engage, max_single_side_rim)

SET_SCREW_Z = (FACE_WIDTH + HUB_LEN * 0.5) if USE_HUB else (FACE_WIDTH * 0.5)
ACTIVE_SET_ANGLES = get_active_set_screw_angles(
    BORE_STYLE, BORE_DIA, ACTIVE_SET_SCREW, root_to_key_thread_mm=key_to_root_mm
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


def apply_cuts(base_shape, tools, tag="cut"):
    cur = base_shape
    applied = 0
    for idx, t in enumerate(tools):
        if t is None or t.isNull():
            continue
        try:
            nxt = cur.cut(t)
            if nxt and not nxt.isNull():
                cur = nxt
                applied += 1
            else:
                print(f"  [warn {tag} #{idx}] cut returned null shape")
        except Exception as e:
            print(f"  [skip {tag} #{idx}] {e}")
    return cur, applied


def make_keyway_cutter(bore_dia, z_min, z_max, spec, angle_deg=0.0):
    _, width_mm, t2_mm = spec
    r_bore_c = bore_dia * 0.5
    h = z_max - z_min

    # Tight CAD interference fit: 0.00 to -0.02 mm (clamped >= 0.5 mm safety floor)
    slot_w = max(0.5, width_mm - KEYWAY_FIT_INTERFERENCE_MM)
    slot_r_out = r_bore_c + t2_mm + KEYWAY_HUB_RELIEF_DEPTH_MM
    x_start = r_bore_c - 0.5
    x_len = max(0.5, slot_r_out - x_start)

    box = Part.makeBox(x_len, slot_w, h, App.Vector(x_start, -slot_w * 0.5, z_min))

    cutter = box
    if KEYWAY_RELIEF_FILLET_MM > 0.0:
        r_fil = KEYWAY_RELIEF_FILLET_MM
        for y_sign in (-1.0, 1.0):
            rc = Part.makeCylinder(
                r_fil, h, App.Vector(r_bore_c + t2_mm, y_sign * (width_mm * 0.5), z_min)
            )
            cutter = cutter.fuse(rc)

    cutter.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), angle_deg)
    return cutter


def make_bore_cutter(bore_dia, z_min, z_max, bore_style="round", flat_dist=None, flat_side="+x"):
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

        if side == "+x":
            box = Part.makeBox(span, span, h + 2.0, App.Vector(d_dist, -span * 0.5, z_min - 1.0))
        elif side == "-x":
            box = Part.makeBox(span, span, h + 2.0, App.Vector(d_dist - span, -span * 0.5, z_min - 1.0))
        elif side == "+y":
            box = Part.makeBox(span, span, h + 2.0, App.Vector(-span * 0.5, d_dist, z_min - 1.0))
        else:
            box = Part.makeBox(span, span, h + 2.0, App.Vector(-span * 0.5, d_dist - span, z_min - 1.0))
        return cyl.cut(box)

    if bore_style == "keyed":
        spec = get_keyway_spec(bore_dia)
        if spec is None:
            raise ValueError(f"No standard keyway defined for {bore_dia:g} mm bore.")
        key_cutter = make_keyway_cutter(bore_dia, z_min, z_max, spec, angle_deg=KEYWAY_ANGLE_DEG)
        return cyl.fuse(key_cutter)

    return cyl


def make_htd_groove_cutter(step_angle_deg, z_start, length_z, r_outer_c, r_root_c):
    ang_valley = math.radians(step_angle_deg * 0.5)
    r_valley = 0.5 * (r_outer_c + r_root_c)
    pitch_arc = 2.0 * math.pi * r_valley / TEETH
    r_u = min(1.55, max(0.75, 0.36 * pitch_arc))
    r_arc_center = r_root_c + r_u * 0.65
    r_out = r_outer_c + 0.6

    ang_span_out = min(0.45 * math.radians(step_angle_deg), (1.35 * r_u) / max(r_valley, 1.0))
    ang_span_in = min(0.35 * math.radians(step_angle_deg), r_u / max(r_arc_center, 1.0))

    a_out_l, a_out_r = ang_valley - ang_span_out, ang_valley + ang_span_out
    a_in_l, a_in_r = ang_valley - ang_span_in, ang_valley + ang_span_in

    p_out_l = App.Vector(r_out * math.cos(a_out_l), r_out * math.sin(a_out_l), 0.0)
    p_out_r = App.Vector(r_out * math.cos(a_out_r), r_out * math.sin(a_out_r), 0.0)
    p_in_l = App.Vector(r_arc_center * math.cos(a_in_l), r_arc_center * math.sin(a_in_l), 0.0)
    p_in_r = App.Vector(r_arc_center * math.cos(a_in_r), r_arc_center * math.sin(a_in_r), 0.0)
    r_u_deep = max(1.0, r_arc_center - r_u * 0.65)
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

    wire = Part.Wire([
        Part.Arc(p_out_l, p_flank_l, p_in_l).toShape(),
        Part.Arc(p_in_l, p_u_bot, p_in_r).toShape(),
        Part.Arc(p_in_r, p_flank_r, p_out_r).toShape(),
        Part.makeLine(p_out_r, p_out_l),
    ])
    prism = Part.Face(wire).extrude(App.Vector(0.0, 0.0, length_z))
    prism.translate(App.Vector(0.0, 0.0, z_start))
    return prism


def build_pulley_and_flanges():
    if BORE_STYLE == "keyed" and ACTIVE_KEYWAY is None:
        raise ValueError(f"Keyed bore is not supported for {BORE_DIA:g} mm bore.")
    if BORE_STYLE == "d_shaft" and abs(ACTIVE_FLAT_DIST) >= r_bore:
        raise ValueError("Invalid D-shaft flat offset relative to bore.")
    if r_root <= (r_bore + 1.2):
        raise ValueError(
            f"Tooth count {TEETH} (root dia {ROOT_DIA:.2f}mm) is too small for {BORE_DIA:g}mm bore."
        )
    if BORE_STYLE == "keyed" and not keyway_root_ok:
        emit_warning(
            f"[WARNING] {TEETH}T with {BORE_DIA:g}mm keyed bore has {key_to_root_mm:.2f} mm "
            f"from keyway floor to tooth root (< {KEYWAY_ROOT_MARGIN_MM:.1f} mm PETG min)."
        )
    if BOLTED_FLANGES_ALLOWED and ACTIVE_SET_ANGLES:
        verify_bolt_set_screw_clearance(
            BOLT_ANGLES_BOT_DEG,
            BOLT_ANGLES_TOP_DEG,
            ACTIVE_SET_ANGLES,
            MIN_SET_SCREW_CLEAR_DEG,
        )

    rim = Part.makeCylinder(r_od, FACE_WIDTH, App.Vector(0.0, 0.0, 0.0))
    body = rim
    if BOLTED_FLANGES_ALLOWED:
        bot_boss = Part.makeCylinder(r_boss, BOSS_HEIGHT_MM, App.Vector(0.0, 0.0, -BOSS_HEIGHT_MM))
        body = body.fuse(bot_boss)

    if USE_HUB:
        hub = Part.makeCylinder(r_hub_outer, HUB_LEN, App.Vector(0.0, 0.0, FACE_WIDTH))
        body = body.fuse(hub)
        r_outer_cut = r_hub_outer
        z_top_max = FACE_WIDTH + HUB_LEN
    else:
        if BOLTED_FLANGES_ALLOWED:
            top_boss = Part.makeCylinder(r_boss, BOSS_HEIGHT_MM, App.Vector(0.0, 0.0, FACE_WIDTH))
            body = body.fuse(top_boss)
            z_top_max = FACE_WIDTH + BOSS_HEIGHT_MM
        else:
            z_top_max = FACE_WIDTH
        r_outer_cut = r_od

    cuts = []
    step_deg = 360.0 / TEETH
    for i in range(TEETH):
        cutter = make_htd_groove_cutter(step_deg, -0.5, FACE_WIDTH + 1.0, r_od, r_root)
        cutter.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), i * step_deg)
        cuts.append(cutter)

    z_bot_min = -BOSS_HEIGHT_MM if BOLTED_FLANGES_ALLOWED else 0.0
    cuts.append(
        make_bore_cutter(
            BORE_DIA, z_bot_min - 1.0, z_top_max + 1.0,
            bore_style=BORE_STYLE, flat_dist=ACTIVE_FLAT_DIST, flat_side=D_SHAFT_FLAT_SIDE
        )
    )

    r_inner_start = max(
        0.0,
        (ACTIVE_FLAT_DIST - 1.0) if BORE_STYLE == "d_shaft" else (r_bore - 1.0),
    )
    radial_len = max(2.0, (r_outer_cut + 1.0) - r_inner_start)
    for ang_deg in ACTIVE_SET_ANGLES:
        ss = Part.makeCylinder(SET_SCREW_DIA * 0.5, radial_len)
        ss.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 90.0)
        ss.translate(App.Vector(r_inner_start, 0.0, SET_SCREW_Z))
        ss.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), ang_deg)
        cuts.append(ss)

    pulley_shape, _ = apply_cuts(body, cuts, tag="pulley_base")

    pilot_cuts = []
    pilot_applied = 0
    if BOLTED_FLANGES_ALLOWED:
        for ang_deg in BOLT_ANGLES_BOT_DEG:
            rad = math.radians(ang_deg)
            x = bolt_circle_r * math.cos(rad)
            y = bolt_circle_r * math.sin(rad)
            pilot_cuts.append(
                Part.makeCylinder(M2_PILOT_DIA * 0.5, rim_pilot_depth + 0.05, App.Vector(x, y, -0.05))
            )
        for ang_deg in BOLT_ANGLES_TOP_DEG:
            rad = math.radians(ang_deg)
            x = bolt_circle_r * math.cos(rad)
            y = bolt_circle_r * math.sin(rad)
            pilot_cuts.append(
                Part.makeCylinder(
                    M2_PILOT_DIA * 0.5,
                    rim_pilot_depth + 0.05,
                    App.Vector(x, y, FACE_WIDTH - rim_pilot_depth),
                )
            )
        pulley_shape, pilot_applied = apply_cuts(pulley_shape, pilot_cuts, tag="pulley_169_pilots")
        pulley_shape.translate(App.Vector(0.0, 0.0, BOSS_HEIGHT_MM))

    hub_tag = f"Hub{HUB_LEN:g}mm" if USE_HUB else "NoHub"
    if BORE_STYLE == "d_shaft":
        bore_tag = f"{BORE_DIA:g}mmD"
    elif BORE_STYLE == "keyed":
        bore_tag = f"{BORE_DIA:g}mmK"
    else:
        bore_tag = f"{BORE_DIA:g}mm"

    pulley_name = f"Pulley_HTD5M_{TEETH}T_W{BELT_WIDTH:g}_{bore_tag}_{hub_tag}"
    pulley_obj = upsert_feature(doc, pulley_name, pulley_shape, pulley_name)

    if BOLTED_FLANGES_ALLOWED:
        flange_od = r_flange_od * 2.0
        flange_id = r_flange_id * 2.0
        x_step = flange_od + FLANGE_LAYOUT_GAP_MM

        def make_bolted_flange(angles_deg, label, x_offset):
            disc = Part.makeCylinder(r_flange_od, FLANGE_THICKNESS, App.Vector(0, 0, 0))
            through_cuts = [Part.makeCylinder(r_flange_id, FLANGE_THICKNESS + 2.0, App.Vector(0, 0, -1.0))]
            cs_depth = min(M2_FLATHEAD_DEPTH, FLANGE_THICKNESS - 0.35)
            csk_cuts = []
            for ang_deg in angles_deg:
                rad = math.radians(ang_deg)
                x = bolt_circle_r * math.cos(rad)
                y = bolt_circle_r * math.sin(rad)
                through_cuts.append(
                    Part.makeCylinder(M2_CLEARANCE_DIA * 0.5, FLANGE_THICKNESS + 2.0, App.Vector(x, y, -1.0))
                )
                cone = Part.makeCone(
                    M2_CLEARANCE_DIA * 0.5,
                    M2_FLATHEAD_HEAD_DIA * 0.5,
                    cs_depth + 0.05,
                    App.Vector(x, y, FLANGE_THICKNESS - cs_depth),
                )
                csk_cuts.append(cone)

            shape, _ = apply_cuts(disc, through_cuts, tag=f"{label}_holes")
            shape, _ = apply_cuts(shape, csk_cuts, tag=f"{label}_csk")
            shape.translate(App.Vector(x_offset, 0.0, 0.0))
            return upsert_feature(doc, label, shape, label)

        make_bolted_flange(BOLT_ANGLES_BOT_DEG, f"{pulley_name}_FlangeBot_CSK_1pc", x_step)
        make_bolted_flange(BOLT_ANGLES_TOP_DEG, f"{pulley_name}_FlangeTop_CSK_1pc", x_step * 2.0)

        mode_label = "Hubbed (inside-out)" if USE_HUB else "Hubless"
        hold_info = (
            f" HoldRad={set_screw_hold_bolted:.2f}mm" if (USE_HUB and set_screw_hold_bolted is not None) else ""
        )
        print(
            f"[OK] {mode_label} bolted flanges: Hub/BossOD={BOSS_DIA:.3f}mm "
            f"FlangeID={flange_id:.3f}mm BoltDia={bolt_circle_r * 2.0:.2f}mm{hold_info} "
            f"SetScrew={ACTIVE_SET_SCREW['label']} (pilot={SET_SCREW_DIA:.2f}mm) "
            f"PilotsApplied={pilot_applied}/{len(pilot_cuts)}"
        )
    elif GLUE_ON_FLANGES:
        reasons = []
        if TEETH < MIN_BOLTED_TEETH_ACTIVE:
            reasons.append(f"below {MIN_BOLTED_TEETH_ACTIVE}T bolted minimum")
        if BORE_STYLE == "keyed" and not keyway_root_ok:
            reasons.append(
                f"keyway-to-root margin {key_to_root_mm:.2f} mm < {KEYWAY_ROOT_MARGIN_MM:.1f} mm PETG min"
            )
        if USE_HUB and hub_wall_bolted is not None:
            if set_screw_hold_bolted is not None and set_screw_hold_bolted < MIN_SET_SCREW_HOLD_RAD_MM:
                reasons.append(
                    f"set-screw holding radius {set_screw_hold_bolted:.2f} mm < {MIN_SET_SCREW_HOLD_RAD_MM:.1f} mm"
                )
            elif hub_wall_bolted < MIN_HUB_RAD_WALL_MM:
                reasons.append(f"hub wall {hub_wall_bolted:.2f} mm < {MIN_HUB_RAD_WALL_MM:.1f} mm")
        if not reasons:
            reasons.append("2.0 mm root-margin / bolt-envelope constraint")

        emit_warning(
            f"[WARNING] {TEETH}T with {BORE_DIA:g}mm bore ({'; '.join(reasons)}). "
            "Switched to GLUE-ON flanges only — no M2 bolt holes, countersinks, bosses, or 1.69mm pilots."
        )

        glue_id_r = max(r_bore + 0.5, r_root - 1.2)
        flange_od = r_flange_od * 2.0
        x_step = flange_od + FLANGE_LAYOUT_GAP_MM

        def make_glue_flange(label, x_offset):
            disc = Part.makeCylinder(r_flange_od, FLANGE_THICKNESS, App.Vector(0, 0, 0))
            hole = Part.makeCylinder(glue_id_r, FLANGE_THICKNESS + 2.0, App.Vector(0, 0, -1.0))
            shape, _ = apply_cuts(disc, [hole], tag=f"{label}_glue_bore")
            shape.translate(App.Vector(x_offset, 0.0, 0.0))
            return upsert_feature(doc, label, shape, label)

        make_glue_flange(f"{pulley_name}_FlangeBot_GLUE_1pc", x_step)
        make_glue_flange(f"{pulley_name}_FlangeTop_GLUE_1pc", x_step * 2.0)
    else:
        print(f"[OK] Pulley only (no flanges): {pulley_name} (HubOD={r_hub_outer * 2.0:.2f}mm)")

    return pulley_obj


try:
    build_pulley_and_flanges()
except Exception as e:
    print(f"[FAIL] {e}")

doc.recompute()
print("[DONE] Script finished.")
