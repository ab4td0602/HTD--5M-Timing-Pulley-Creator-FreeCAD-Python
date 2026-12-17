# HTD-5M-Timing-Pulley-Creator-FreeCAD-Python

Parametric FreeCAD Python script (`v1.0`) for generating **HTD 5M** timing pulleys (`5.0 mm` pitch) and matching single printable side flanges for shop prototyping, CNC/motion experiments, and hardware mockups.

> **Status: `v1.0` — Shop Prototype / Empirically Unverified on All Combinations.** Verify shaft fit, belt tracking, torque capacity, and printed layer/fastener strength on your hardware before putting parts into service.

---

## Features

- **HTD 5M Tooth Profile (`5.0 mm` Pitch):** `PLD = 1.143 mm` (`OD = PD - 1.143 mm`), `TOOTH_DEPTH = 2.06 mm`, `TOOTH_GROOVE_W = 3.25 mm`, and curvilinear tooth-pocket cutters over `12T–92T`.
- **Interactive Selection Prompts:** Supports Qt modal dialogs in FreeCAD GUI mode and numbered console selection when GUI dialogs are unavailable or `INTERACTIVE_DIALOGS = False`.
- **Round & D-Shaft Bores:** Supports bore diameters of `5.0`, `6.0`, `6.35`, `8.0`, `9.525`, `10.0`, `12.0`, `12.7`, and `14.0 mm`, with optional D-flat chord cutting (`D_SHAFT_FLAT_DIST` and `D_SHAFT_FLAT_SIDE` in `+x`, `-x`, `+y`, `-y`).
- **M4 Hub Set Screws:**
  - **D-shaft bores:** Single **M4** (`3.45 mm` pilot hole at `60%` thread engagement for `M4×0.70`) centered directly on the D-flat.
  - **Round bores:** Two **M4** pilot holes spaced `90°` apart on the hub barrel.
- **Bore-Scaled Flange & Boss + Midpoint 3× M2 Bolt Circle:** Scales flange ID and boss OD (`0.10 mm` slip clearance) by bore size, computes a midpoint 3× **M2** (`1.69 mm` pilot / `2.20 mm` clearance / `4.0 mm` flat-head countersink) bolt circle when radial span allows, and falls back to glue-mount boss mode when tight.
- **Bed-Ready Orientation:** `PRINT_ORIENTATION = True` flips the pulley and flange onto `Z = 0` for straightforward 3D printing.

---

## How to Use in FreeCAD

1. Open **FreeCAD** and create or activate a document (the script creates `HTD5M_Timing_Pulley_And_Flanges` automatically if no active document exists).
2. Open the **Macro** or **Python Console** (`View` → `Panels` → `Python console`, or `Macro` → `Macros...`).
3. Paste or load the script and run it.
4. Respond to the prompts (or adjust constants near the top of the script):
   - **Tooth count (`MIN_TEETH`–`MAX_TEETH`):** Default `12T–92T` (script default `20T`).
   - **Shaft bore (`BORE_OPTIONS`):** `5.0` to `14.0 mm` (script default `8.0 mm`).
   - **Bore style (`D_SHAFT_BORE`):** `False` (Round) or `True` (D-shaft).
   - **Belt width (`BELT_WIDTH_OPTIONS`):** `10.0`, `15.0`, `20.0`, or `25.0 mm` (script default `15.0 mm`), plus `BELT_SIDE_CLEARANCE` (`1.2 mm` per side).
5. Inspect the generated `Pulley_HTD5M` and `Flange_Printable` features, check the console readout for exact dimensions and mode (`Midpoint Bolted Mode` vs. `Glue-Mount Boss Mode`), and export `.step` or `.stl` as needed.

---

## Key Tunable Constants

| Constant | Default | Purpose |
| :--- | :--- | :--- |
| `MIN_TEETH` / `MAX_TEETH` | `12` / `92` | Allowed tooth count range in the selector |
| `DEFAULT_BORE` | `8.0` | Default shaft bore diameter (`mm`) |
| `D_SHAFT_FLAT_DIST` | `3.5` | Distance from bore center to D-flat (`mm`); must be less than `bore_dia / 2` |
| `D_SHAFT_FLAT_SIDE` | `"+x"` | Flat orientation: `"+x"`, `"-x"`, `"+y"`, or `"-y"` |
| `HUB_WALL_MIN` | `4.8` | Minimum radial wall around bore (`mm`) to protect M4 set-screw pilot |
| `MIN_SAFE_ROOT_TO_BORE_WALL_MM` | `1.2` | Minimum radial wall (`mm`) between tooth root circle and shaft bore |
| `MIN_BOLT_RADIAL_SPAN_MM` | `5.0` | Minimum radial span (`mm`) required to place 3× M2 holes instead of glue mode |
| `PRINT_ORIENTATION` | `True` | Seats parts flat on `Z = 0` for printing |

---

## Limitations & Gotchas

- **Not Yet Fully Field-Tested:** `v1.0` is an early release; test-print small batches and verify actual shaft slide/press fit, D-flat alignment, and belt seating before relying on parts in high-load or safety-critical axes.
- **Small Tooth Counts vs. Large Bores:** Deep `5M` tooth grooves (`2.06 mm` depth) and `MIN_SAFE_ROOT_TO_BORE_WALL_MM = 1.20 mm` restrict small pinions on larger shafts. The script aborts (console + GUI error dialog) if the root-to-bore wall is under `1.20 mm` or if `abs(D_SHAFT_FLAT_DIST)` is greater than or equal to `bore_dia / 2`.
- **Bolted Flange vs. Glue-Mount Fallback:** On narrow radial spans (`< 5.0 mm` between the bore-scaled flange ID and the tooth-root safety limit), `compute_flange_bolt_circle` disables axial M2 holes and extends the boss (`GLUE_LIP_EXTRA_HEIGHT`) for glue/adhesive retention instead.
- **Self-Forming Pilot Holes Depend on Polymer & Slicer:** `3.45 mm` (M4) and `1.69 mm` (M2) pilot diameters assume `60%` nominal thread engagement; actual thread bite and cracking resistance depend heavily on filament material (e.g., PETG vs. ASA/nylon), wall/infill settings, extrusion multiplier, and XY compensation/expansion.
- **Single Printable Flange Only:** Generates one bolt-on/boss-locating side flange per run rather than a full flanged-pulley assembly with bearings or captive nuts.
- **Fillet & Boolean Edge Cases:** `safe_fillet_edges` skips individual edges if OpenCASCADE rejects a fillet on a tight geometry, so inspect curved transitions closely before exporting for production.

---

## License

Released under the **MIT License** (`Copyright (c) 2026 ab4td0602`). See the license header in the script for full terms.
