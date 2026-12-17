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
# Project : HTD-5M-Timing-Pulley-Creator-FreeCAD-Python
# Version : v1.0
# ==============================================================================
# DISCLAIMER & DESIGN LIMITATIONS:
# - Provided as-is for shop prototyping, CNC/motion experiments, and reference.
#   Verify all fits, clearances, torque loads, and safety guardrails empirically
#   before putting parts into service.
# - Small tooth count guard: Practical HTD 5M range is 12T-92T, and the script
#   aborts with an error message whenever the radial wall between the tooth
#   root circle and shaft bore is under MIN_SAFE_ROOT_TO_BORE_WALL_MM
#   (1.20 mm). Minimum teeth for >= 1.20 mm root-to-bore wall:
#     * 5.0 mm bore       -> 8T+    | 10.0 mm bore      -> 12T+
#     * 6.0–6.35 mm bore  -> 9T+    | 12.0–12.7 mm    -> 13T+
#     * 8.0 mm bore       -> 10T+   | 14.0 mm bore      -> 14T+
#     * 9.525 mm bore     -> 11T+
# - D-shaft bore option: Set D_SHAFT_BORE = True (or choose D-Shaft in the
#   prompt) to cut a flat chord at D_SHAFT_FLAT_DIST from the shaft axis on
#   D_SHAFT_FLAT_SIDE ("+x", "-x", "+y", "-y"). D_SHAFT_FLAT_DIST must be
#   strictly less than bore_dia / 2.
# - Hub Allen set screws: Single M4 Allen pilot hole (3.45 mm, 60% thread
#   engagement for M4x0.70) centered on the D-flat when using a D-shaft bore;
#   dual M4 Allen pilot holes (90 deg apart) when using a round bore.
# - Bore-scaled outside-flange boss & flange ID (0.10 mm slip clearance):
#     * <= 6.35 mm bore : 11.0 mm flange ID / 10.90 mm boss OD
#     * 8.0 mm bore     : 12.5 mm flange ID / 12.40 mm boss OD
#     * 9.525-10.0 mm   : 14.5 mm flange ID / 14.40 mm boss OD
#     * 12.0 mm bore    : 16.5 mm flange ID / 16.40 mm boss OD
#     * 12.7 mm bore    : 17.5 mm flange ID / 17.40 mm boss OD
#     * 14.0 mm bore    : 19.0 mm flange ID / 18.90 mm boss OD
# - Midpoint 3x M2 bolt circle: Positioned at the midpoint between the flange
#   bore radius and the allowable tooth-root radius (inside MIN_ROOT_WALL_MM),
#   requiring at least MIN_BOLT_RADIAL_SPAN_MM (5.00 mm) so the 4.0 mm M2
#   flat-head countersinks clear both the bore/boss and tooth roots, and
#   falling back to glue-mount boss mode when radial span is too tight.
# ==============================================================================

import math
import FreeCAD as App
import Part

DOC_NAME = "HTD5M_Timing_Pulley_And_Flanges"
doc = App.ActiveDocument
if doc is None:
    try:
        doc = App.getDocument(DOC_NAME)
    except NameError:
        doc = App.newDocument(DOC_NAME)

# ==============================================================================
# HTD 5M PULLEY & SINGLE PRINTABLE FLANGE PARAMETERS (mm)
# ==============================================================================
PITCH = 5.0                        # HTD 5M pitch (mm)
PLD = 1.143                        # HTD 5M pitch line differential: OD = PD - 1.143 mm
TOOTH_DEPTH = 2.06                 # HTD 5M groove depth below OD (mm)
TOOTH_GROOVE_W = 3.25              # Nominal groove width at pitch line (mm)

BORE_OPTIONS = [5.0, 6.0, 6.35, 8.0, 9.525, 10.0, 12.0, 12.7, 14.0]
BELT_WIDTH_OPTIONS = [10.0, 15.0, 20.0, 25.0]
BORE_STYLE_OPTIONS = [False, True] # False = Round bore, True = D-shaft bore
MIN_TEETH = 12
MAX_TEETH = 92

INTERACTIVE_DIALOGS = True         # Prompt via Qt dialog (GUI) or numbered console prompt
PRINT_ORIENTATION = True           # Flip parts so print-bed faces sit flat on Z = 0

DEFAULT_TEETH = 20
MIN_SAFE_ROOT_TO_BORE_WALL_MM = 1.2  # Abort if radial wall between tooth root and bore < 1.2 mm
DEFAULT_BORE = 8.0
DEFAULT_BELT_WIDTH = 15.0
DEFAULT_D_SHAFT = True

# D-shaft parameters (active when d_shaft is True)
D_SHAFT_FLAT_DIST = 3.5            # Distance from bore center to D-flat (mm); must be < bore_dia / 2
D_SHAFT_FLAT_SIDE = "+x"           # "+x", "-x", "+y", or "-y"

BELT_SIDE_CLEARANCE = 1.2          # +1.2 mm clearance per side (+2.4 mm total face width for 5M)
HUB_HEIGHT = 10.0                  # Cylindrical hub barrel height above 45-deg transition (mm)
HUB_WALL_MIN = 4.8                 # Minimum radial wall around bore for M4 Allen set screws

# Built-in hub flange & bore-scaled outside-flange boss dimensions (mm)
FLANGE_THICK = 2.6                 # Base flange thickness for HTD 5M (mm)
FLANGE_ID_6MM_GROUP = 11.0         # Flange ID for bores <= 6.35 mm
FLANGE_ID_8MM = 12.5               # Flange ID for 8.0 mm bore
FLANGE_ID_10MM_GROUP = 14.5        # Flange ID for 9.525-10.0 mm bores
FLANGE_ID_12MM = 16.5              # Flange ID for 12.0 mm bore
FLANGE_ID_12_7MM = 17.5            # Flange ID for 12.7 mm (1/2 in) bore
FLANGE_ID_14MM = 19.0              # Flange ID for 14.0 mm bore
FLANGE_SLIP_CLEARANCE_DIA = 0.10   # Diametral slip clearance: boss_od = flange_id - 0.10 mm
FLANGE_LIP_OVERHANG = 2.6          # Radial overhang past pulley OD to retain 5M belt
EDGE_RADIUS = 0.75                 # Edge radius to break sharp edges on 5M parts (mm)

# Bolt circle safety margins
MIN_ROOT_WALL_MM = 1.2             # At least 1.2 mm radial wall from pulley root circle to pilot hole
MIN_BOLT_RADIAL_SPAN_MM = 5.0      # Ensures 4.0 mm M2 head clears both flange ID and root limit

# Extra extension height when bolt circle cannot fit inside tooth roots (glue mode)
GLUE_LIP_EXTRA_HEIGHT = 2.4        # Extra axial extension beyond flange_thick for glue joint (mm)

# M4 radial Allen set-screw(s) in hub (self-forming 60% thread pilot: 4.0 - 0.60 * 1.29904 * 0.70 = 3.45 mm)
M4_NOMINAL = 4.0
M4_PITCH = 0.70
THREAD_ENGAGEMENT = 0.60
SET_SCREW_PILOT_DIA = round(M4_NOMINAL - THREAD_ENGAGEMENT * (1.29904 * M4_PITCH), 2)  # 3.45 mm

# 3x M2 flange attachment holes (60% thread engagement: 2.0 - 0.60 * 1.29904 * 0.40 = 1.69 mm)
M2_NOMINAL = 2.0
M2_PITCH = 0.40
M2_PILOT_DIA = round(M2_NOMINAL - THREAD_ENGAGEMENT * (1.29904 * M2_PITCH), 2)  # 1.69 mm
M2_CLEARANCE_DIA = 2.20            # Clearance hole in printable flange
M2_FLATHEAD_HEAD_DIA = 4.0         # M2 flat-head screw head diameter (mm)
M2_FLATHEAD_DEPTH = 1.35           # Countersink depth for M2 flat-head screw in 2.6 mm flange (mm)


def get_flange_and_boss_dims(bore_dia):
    """Return (flange_id, boss_od) scaled to shaft bore so outside flange rides cleanly."""
    if bore_dia <= 6.35:
        flange_id = FLANGE_ID_6MM_GROUP
    elif bore_dia <= 8.0:
        flange_id = FLANGE_ID_8MM
    elif bore_dia <= 10.0:
        flange_id = FLANGE_ID_10MM_GROUP
    elif bore_dia <= 12.0:
        flange_id = FLANGE_ID_12MM
    elif bore_dia <= 12.7:
        flange_id = FLANGE_ID_12_7MM
    else:
        flange_id = FLANGE_ID_14MM
    boss_od = flange_id - FLANGE_SLIP_CLEARANCE_DIA
    return flange_id, boss_od


def get_d_flat_angle_deg(flat_side):
    """Return radial angle (deg in XY plane) pointing to the center of the D-flat."""
    side = (flat_side or "+x").strip().lower()
    mapping = {
        "+x": 0.0,
        "+y": 90.0,
        "-x": 180.0,
        "-y": 270.0,
    }
    return mapping.get(side, 0.0)


def compute_flange_bolt_circle(teeth, flange_id):
    """
    Compute 3x M2 bolt circle diameter at the midpoint between the flange bore radius
    and the allowable tooth-root radius. Returns (bcd_mm, has_axial_holes, r_inner_lim, r_outer_lim).
    """
    pd = (teeth * PITCH) / math.pi
    od = pd - PLD
    root_dia = od - 2.0 * TOOTH_DEPTH
    r_root = root_dia * 0.5

    r_inner_lim = flange_id * 0.5
    r_outer_lim = r_root - MIN_ROOT_WALL_MM - (M2_PILOT_DIA * 0.5)
    radial_span = r_outer_lim - r_inner_lim

    if radial_span < MIN_BOLT_RADIAL_SPAN_MM:
        return 0.0, False, r_inner_lim, r_outer_lim

    mid_r = 0.5 * (r_inner_lim + r_outer_lim)
    return 2.0 * mid_r, True, r_inner_lim, r_outer_lim


def abort_with_message(title, msg):
    """Print an abort error to console and show a modal error dialog in GUI mode."""
    print(f"  [ABORT] {title}: {msg}")
    if App.GuiUp:
        for mod_name in ("PySide", "PySide2", "PySide6"):
            try:
                m = __import__(mod_name, fromlist=["QtWidgets"])
                qt = getattr(m, "QtWidgets", None)
                if qt is not None:
                    qt.QMessageBox.critical(None, title, msg)
                    break
            except ImportError:
                continue
    return None


def select_from_list(title, prompt, options, default_value, formatter=str):
    default_idx = options.index(default_value) if default_value in options else 0
    if not INTERACTIVE_DIALOGS:
        return options[default_idx]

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

            labels = [formatter(x) for x in options]
            chosen, ok = qt.QInputDialog.getItem(
                parent, title, prompt, labels, default_idx, False
            )
            if ok and chosen in labels:
                return options[labels.index(chosen)]
            return options[default_idx]

    labels = [formatter(x) for x in options]
    print(f"\n{title} — {prompt}")
    for i, lbl in enumerate(labels, start=1):
        tag = " (default)" if (i - 1) == default_idx else ""
        print(f"  {i}) {lbl}{tag}")
    try:
        raw = input(f"Select 1-{len(options)} (Enter for default): ").strip()
    except EOFError:
        return options[default_idx]
    if raw.isdigit():
        idx = int(raw) - 1
        if 0 <= idx < len(options):
            return options[idx]
    return options[default_idx]


TEETH = select_from_list(
    "HTD 5M Tooth Count",
    f"Select number of teeth ({MIN_TEETH}–{MAX_TEETH}):",
    list(range(MIN_TEETH, MAX_TEETH + 1)),
    DEFAULT_TEETH,
    formatter=lambda t: f"{t}T  (PD = {t * PITCH / math.pi:.2f} mm, OD = {t * PITCH / math.pi - PLD:.2f} mm)",
)

BORE_DIA = select_from_list(
    "HTD 5M Shaft Bore",
    "Select shaft bore diameter:",
    BORE_OPTIONS,
    DEFAULT_BORE,
    formatter=lambda b: f"{b:g} mm",
)

D_SHAFT_BORE = select_from_list(
    "Shaft Bore Profile",
    "Select round bore or D-shaft bore:",
    BORE_STYLE_OPTIONS,
    DEFAULT_D_SHAFT,
    formatter=lambda d: (
        f"D-Shaft (flat dist = {D_SHAFT_FLAT_DIST:g} mm, side = {D_SHAFT_FLAT_SIDE})"
        if d else "Round Bore"
    ),
)

BELT_WIDTH = select_from_list(
    "HTD 5M Belt Width",
    "Select belt width:",
    BELT_WIDTH_OPTIONS,
    DEFAULT_BELT_WIDTH,
    formatter=lambda w: f"{w:g} mm belt  (toothed face = {w + 2.0 * BELT_SIDE_CLEARANCE:g} mm)",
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


def safe_fillet_edges(shape, edges, radius):
    """Apply `radius` fillet to `edges` one-by-one so any tight edge is safely skipped."""
    cur = shape
    for e in edges:
        try:
            nxt = cur.makeFillet(radius, [e])
            if nxt and not nxt.isNull():
                cur = nxt
        except Exception:
            continue
    return cur


def flip_z_to_bed(shape, z_min_current, z_max_current):
    """Flip shape upside-down around X (180 deg) so top moves to bottom, then seat on Z = 0."""
    flipped = shape.copy()
    flipped.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(1.0, 0.0, 0.0), 180.0)
    flipped.translate(App.Vector(0.0, 0.0, z_max_current))
    return flipped


def make_bore_cutter(bore_dia, z_min, z_max, use_d_shaft=False, flat_dist=3.5, flat_side="+x"):
    """Build a round shaft bore cutter or a D-shaft bore cutter."""
    r = bore_dia * 0.5
    h = z_max - z_min
    cyl = Part.makeCylinder(r, h, App.Vector(0.0, 0.0, z_min))
    if not use_d_shaft:
        return cyl

    d_dist = max(-r + 0.15, min(r - 0.15, float(flat_dist)))
    side = (flat_side or "+x").strip().lower()
    span = r * 4.0 + 4.0

    if side == "+x":
        cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(d_dist, -span * 0.5, z_min - 1.0))
    elif side == "-x":
        cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(d_dist - span, -span * 0.5, z_min - 1.0))
    elif side == "+y":
        cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(-span * 0.5, d_dist, z_min - 1.0))
    elif side == "-y":
        cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(-span * 0.5, d_dist - span, z_min - 1.0))
    else:
        cutter_box = Part.makeBox(span, span, h + 2.0, App.Vector(d_dist, -span * 0.5, z_min - 1.0))

    return cyl.cut(cutter_box)


def build_htd5m_tooth_cutter(od, face_width):
    """Create a single curvilinear HTD 5M tooth-space cutter along the +X axis."""
    r_outer = od * 0.5
    r_root = r_outer - TOOTH_DEPTH
    half_w = TOOTH_GROOVE_W * 0.5
    fillet_r = 0.55

    x_in = r_root
    x_out = r_outer + 0.5
    p1 = App.Vector(x_out, -(half_w + fillet_r), 0.0)
    p2 = App.Vector(x_in + half_w * 0.65, -half_w, 0.0)
    p3 = App.Vector(x_in, 0.0, 0.0)
    p4 = App.Vector(x_in + half_w * 0.65, half_w, 0.0)
    p5 = App.Vector(x_out, (half_w + fillet_r), 0.0)

    arc_bottom = Part.Arc(p2, p3, p4).toShape()
    seg_low = Part.makeLine(p1, p2)
    seg_high = Part.makeLine(p4, p5)
    seg_close = Part.makeLine(p5, p1)

    wire = Part.Wire([seg_low, arc_bottom, seg_high, seg_close])
    face = Part.Face(wire)
    cutter = face.extrude(App.Vector(0.0, 0.0, face_width + 2.0))
    cutter.translate(App.Vector(0.0, 0.0, -1.0))
    return cutter


def build_htd5m_pulley_and_flange(teeth, bore_dia, belt_width, use_d_shaft=False):
    pd = (teeth * PITCH) / math.pi
    od = pd - PLD
    root_dia = od - 2.0 * TOOTH_DEPTH
    r_root = root_dia * 0.5
    face_width = belt_width + 2.0 * BELT_SIDE_CLEARANCE

    # Abort early if tooth count is too small for safe radial wall under 5M tooth roots
    root_to_bore_wall = (root_dia - bore_dia) * 0.5
    if root_to_bore_wall < MIN_SAFE_ROOT_TO_BORE_WALL_MM:
        min_viable_t = math.ceil(
            math.pi * (bore_dia + 2.0 * MIN_SAFE_ROOT_TO_BORE_WALL_MM + PLD + 2.0 * TOOTH_DEPTH) / PITCH
        )
        return abort_with_message(
            "HTD 5M Tooth Count Too Small",
            f"Aborted {teeth}T HTD 5M pulley with {bore_dia:g} mm bore: root-to-bore radial wall is "
            f"{root_to_bore_wall:.2f} mm (root_dia={root_dia:.2f} mm), which is below the "
            f"{MIN_SAFE_ROOT_TO_BORE_WALL_MM:.2f} mm minimum. Select at least {min_viable_t}T for a "
            f"{bore_dia:g} mm bore or choose a smaller bore.",
        )

    if use_d_shaft and abs(D_SHAFT_FLAT_DIST) >= (bore_dia * 0.5):
        return abort_with_message(
            "Invalid D-Shaft Flat Offset",
            f"Aborted: D_SHAFT_FLAT_DIST ({D_SHAFT_FLAT_DIST:g} mm) must be strictly less than "
            f"bore radius ({bore_dia * 0.5:g} mm) for a {bore_dia:g} mm bore.",
        )

    # Hub OD sized so M4 Allen set screw(s) always have adequate wall around bore
    min_hub_for_setscrew = bore_dia + 2.0 * HUB_WALL_MIN
    hub_od = max(min_hub_for_setscrew, od - 1.2)
    built_in_flange_od = max(od + 2.0 * FLANGE_LIP_OVERHANG, hub_od + 4.5)

    # Flange ID & matching boss OD scaled by shaft bore
    flange_id, boss_od = get_flange_and_boss_dims(bore_dia)

    # Compute 3x M2 bolt circle at midpoint between flange bore ID and root limit
    bcd_mm, has_axial_holes, r_inner_lim, r_outer_lim = compute_flange_bolt_circle(teeth, flange_id)
    bolt_circle_r = bcd_mm * 0.5
    r_pilot_outer = bolt_circle_r + (M2_PILOT_DIA * 0.5)
    root_wall_actual = r_root - r_pilot_outer if has_axial_holes else (r_root - r_outer_lim)

    flange_thick = max(FLANGE_THICK, M2_FLATHEAD_DEPTH + 1.0) if has_axial_holes else FLANGE_THICK
    boss_height = flange_thick if has_axial_holes else (flange_thick + GLUE_LIP_EXTRA_HEIGHT)
    z_bot = -boss_height

    # Warn if boss wall over bore is thin
    boss_wall = (boss_od - bore_dia) * 0.5
    if boss_wall < 1.0:
        print(
            f"  [WARNING] Boss radial wall over bore is {boss_wall:.2f} mm "
            f"(boss_od={boss_od:.2f} mm, bore={bore_dia:g} mm)."
        )

    # 1) Toothed section (Z = 0 .. face_width)
    pulley = Part.makeCylinder(od * 0.5, face_width, App.Vector(0.0, 0.0, 0.0))
    base_cutter = build_htd5m_tooth_cutter(od, face_width)
    tooth_tools = []
    for i in range(teeth):
        ang = (360.0 / teeth) * i
        c = base_cutter.copy()
        c.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), ang)
        tooth_tools.append(c)
    pulley = pulley.cut(Part.makeCompound(tooth_tools))

    # 2) Built-in flange on hub side (Z = face_width .. face_width + FLANGE_THICK)
    builtin_flange = Part.makeCylinder(
        built_in_flange_od * 0.5,
        FLANGE_THICK,
        App.Vector(0.0, 0.0, face_width),
    )
    flange_rim_edges = [
        e for e in builtin_flange.Edges
        if abs(e.BoundBox.XMax - e.BoundBox.XMin - built_in_flange_od) < 0.2
        and abs(e.BoundBox.ZMax - (face_width + FLANGE_THICK)) < 0.05
    ]
    builtin_flange = safe_fillet_edges(builtin_flange, flange_rim_edges, EDGE_RADIUS)
    pulley = pulley.fuse(builtin_flange)

    # 3) 45-degree transition from built-in flange up to hub barrel
    r_flange = built_in_flange_od * 0.5
    r_hub = hub_od * 0.5
    ramp_z0 = face_width + FLANGE_THICK
    ramp_h = max(0.0, r_flange - r_hub)
    if ramp_h > 0.05 and r_flange > (r_hub + 0.05):
        ramp_cone = Part.makeCone(r_flange, r_hub, ramp_h, App.Vector(0.0, 0.0, ramp_z0))
        pulley = pulley.fuse(ramp_cone)
        hub_z0 = ramp_z0 + ramp_h
    else:
        hub_z0 = ramp_z0

    # 4) Hub barrel above 45-degree transition
    hub_barrel = Part.makeCylinder(r_hub, HUB_HEIGHT, App.Vector(0.0, 0.0, hub_z0))
    pulley = pulley.fuse(hub_barrel)

    # 5) Mounting boss sized to flange ID and thickness (boss_height)
    boss_solid = Part.makeCylinder(boss_od * 0.5, boss_height, App.Vector(0.0, 0.0, z_bot))
    pulley = pulley.fuse(boss_solid)

    # 6) Through shaft bore (round or D-shaft)
    z_top = hub_z0 + HUB_HEIGHT
    bore_cutter = make_bore_cutter(
        bore_dia=bore_dia,
        z_min=z_bot - 2.0,
        z_max=z_top + 2.0,
        use_d_shaft=use_d_shaft,
        flat_dist=D_SHAFT_FLAT_DIST,
        flat_side=D_SHAFT_FLAT_SIDE,
    )
    pulley = pulley.cut(bore_cutter)

    # 7) M4 radial Allen set-screw pilot hole(s) in hub (60% thread engagement = 3.45 mm)
    #    - D-shaft bore: single set screw centered directly on the D-flat
    #    - Round bore:   two set screws 90 deg apart
    set_z = hub_z0 + HUB_HEIGHT * 0.5
    if use_d_shaft:
        set_angles = [get_d_flat_angle_deg(D_SHAFT_FLAT_SIDE)]
    else:
        set_angles = [0.0, 90.0]

    for ang in set_angles:
        set_cyl = Part.makeCylinder(SET_SCREW_PILOT_DIA * 0.5, built_in_flange_od * 0.6)
        set_cyl.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 1.0, 0.0), 90.0)
        set_cyl.rotate(App.Vector(0.0, 0.0, 0.0), App.Vector(0.0, 0.0, 1.0), ang)
        set_cyl.translate(App.Vector(0.0, 0.0, set_z))
        pulley = pulley.cut(set_cyl)

    # 8) Three axial M2 through-holes (1.69 mm pilot = 60% thread engagement) on midpoint bolt circle
    hole_angles_deg = [0.0, 120.0, 240.0]
    if has_axial_holes:
        ax_tools = []
        for ang in hole_angles_deg:
            rad = math.radians(ang)
            hx = bolt_circle_r * math.cos(rad)
            hy = bolt_circle_r * math.sin(rad)
            ax_tools.append(
                Part.makeCylinder(M2_PILOT_DIA * 0.5, (face_width + abs(z_bot)) + 4.0, App.Vector(hx, hy, z_bot - 2.0))
            )
        pulley = pulley.cut(Part.makeCompound(ax_tools))

    # Orient pulley print-side down on Z = 0
    if PRINT_ORIENTATION:
        pulley = flip_z_to_bed(pulley, z_bot, z_top)
    else:
        pulley.translate(App.Vector(0.0, 0.0, -z_bot))

    # 9) Single printable flange: bore-matched ID, midpoint BCD, radius on belt-riding side
    flange_od = max(od + 2.0 * FLANGE_LIP_OVERHANG, bcd_mm + M2_FLATHEAD_HEAD_DIA + 3.5)

    flange = Part.makeCylinder(flange_od * 0.5, flange_thick, App.Vector(0.0, 0.0, 0.0))
    flange = flange.cut(Part.makeCylinder(flange_id * 0.5, flange_thick + 4.0, App.Vector(0.0, 0.0, -2.0)))

    # Fillet Z = 0 edges before flipping so that after Z flip they face +Z (belt-riding side)
    target_z = 0.0 if PRINT_ORIENTATION else flange_thick
    belt_side_edges = [
        e for e in flange.Edges
        if abs(e.BoundBox.ZMin - target_z) < 0.05 and abs(e.BoundBox.ZMax - target_z) < 0.05
    ]
    flange = safe_fillet_edges(flange, belt_side_edges, EDGE_RADIUS)

    if has_axial_holes:
        cs_depth = min(M2_FLATHEAD_DEPTH, flange_thick - 0.6)
        for ang in hole_angles_deg:
            rad = math.radians(ang)
            hx = bolt_circle_r * math.cos(rad)
            hy = bolt_circle_r * math.sin(rad)

            thru = Part.makeCylinder(
                M2_CLEARANCE_DIA * 0.5,
                flange_thick + 4.0,
                App.Vector(hx, hy, -2.0),
            )
            csk_z0 = 0.0 if PRINT_ORIENTATION else (flange_thick - cs_depth)
            csk_r1 = M2_FLATHEAD_HEAD_DIA * 0.5 if PRINT_ORIENTATION else (M2_CLEARANCE_DIA * 0.5)
            csk_r2 = M2_CLEARANCE_DIA * 0.5 if PRINT_ORIENTATION else (M2_FLATHEAD_HEAD_DIA * 0.5)
            csk = Part.makeCone(
                csk_r1,
                csk_r2,
                cs_depth + 0.05,
                App.Vector(hx, hy, csk_z0),
            )
            flange = flange.cut(thru).cut(csk)

    if PRINT_ORIENTATION:
        flange = flip_z_to_bed(flange, 0.0, flange_thick)

    flange.translate(App.Vector(flange_od + 16.0, 0.0, 0.0))

    bore_tag = f"B{bore_dia:g}D" if use_d_shaft else f"B{bore_dia:g}"
    base_label = f"HTD5M_{teeth}T_{bore_tag}_W{belt_width:g}"
    p_obj = upsert_feature(doc, "Pulley_HTD5M", pulley, f"{base_label}_Pulley")
    f_obj = upsert_feature(doc, "Flange_Printable", flange, f"{base_label}_Flange_Printable")

    print(f"\nBuilt {base_label} (PRINT_ORIENTATION={PRINT_ORIENTATION}, D_SHAFT={use_d_shaft}):")
    print(f"  PD = {pd:.2f} mm | OD = {od:.2f} mm | Min (Root) Dia = {root_dia:.2f} mm | Toothed Face = {face_width:.2f} mm")
    print(f"  Root-to-Bore Wall = {root_to_bore_wall:.2f} mm | Boss Wall Over Bore = {boss_wall:.2f} mm")
    if use_d_shaft:
        print(
            f"  D-Shaft Bore = {bore_dia:g} mm | Flat Dist From Center = {D_SHAFT_FLAT_DIST:g} mm | "
            f"Side = {D_SHAFT_FLAT_SIDE} | 1x M4 Allen on Flat ({set_angles[0]:g} deg, pilot = {SET_SCREW_PILOT_DIA:.2f} mm)"
        )
    else:
        print(f"  Round Bore Set Screws: 2x M4 Allen at 0/90 deg (pilot = {SET_SCREW_PILOT_DIA:.2f} mm, 60% thread engagement)")
    print(
        f"  Built-in Hub Flange OD = {built_in_flange_od:.2f} mm | 45-deg Ramp Height = {ramp_h:.2f} mm | "
        f"Hub OD = {hub_od:.2f} mm | Edge Radius = {EDGE_RADIUS:.2f} mm"
    )
    print(
        f"  Flange Boss: OD = {boss_od:.2f} mm (fits {flange_id:.2f} mm ID), Height = {boss_height:.2f} mm "
        f"| Flange Thick = {flange_thick:.2f} mm"
    )
    if has_axial_holes:
        print(
            f"  Midpoint Bolted Mode: BCD = {bcd_mm:.2f} mm (r_in={r_inner_lim:.2f} mm .. r_out={r_outer_lim:.2f} mm) "
            f"| Inner Head Edge = {bolt_circle_r - M2_FLATHEAD_HEAD_DIA * 0.5:.2f} mm (vs Flange ID R={r_inner_lim:.2f} mm) "
            f"| Root-to-Pilot Wall = {root_wall_actual:.2f} mm | 3x M2 Pilot = {M2_PILOT_DIA:.2f} mm (60% thread)"
        )
    else:
        print(
            f"  Glue-Mount Boss Mode: Radial span ({r_outer_lim - r_inner_lim:.2f} mm) < {MIN_BOLT_RADIAL_SPAN_MM:.2f} mm min "
            f"between Flange ID R={r_inner_lim:.2f} mm and Root Limit R={r_outer_lim:.2f} mm "
            f"| Boss OD = {boss_od:.2f} mm, Height = {boss_height:.2f} mm"
        )

    return p_obj, f_obj


res = build_htd5m_pulley_and_flange(TEETH, BORE_DIA, BELT_WIDTH, use_d_shaft=D_SHAFT_BORE)
if res is not None:
    doc.recompute()

if App.GuiUp:
    import FreeCADGui as Gui
    try:
        Gui.SendMsgToActiveView("ViewFit")
    except Exception:
        pass