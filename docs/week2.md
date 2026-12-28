# Week 2 — RTL-to-GDS Flow & Layout Analysis

**Project:** 8-bit PWM Generator (`tt_um_sudarsanamr_pwm`)  
**PDK / Flow:** Sky130 (`sky130_fd_sc_hd`) via Tiny Tapeout / LibreLane (OpenROAD, Yosys, Magic, Netgen, KLayout)

---

## 1. CI & Manufacturability Status

| Check / Workflow | Status | Notes |
| --- | --- | --- |
| Verilator Linter | Passed | Clean lint run (`0` errors, `0` warnings) |
| `gds` Action | Passed | `error.log` empty (`0` bytes); GDSII generated |
| Antenna Check | Passed | Reported clean in `manufacturability.rpt` |
| DRC (Magic) | Passed | Zero Magic DRC violations |
| LVS (Netgen) | Passed | Extracted layout netlist matches gate-level netlist |
| `precheck` Action | Passed | KLayout FEOL/BEOL/off-grid DRC and Tiny Tapeout submission checks clean |

---

## 2. Routing Stats & Cell Usage

### Routing Summary

| Metric | Value |
| --- | --- |
| Core Utilisation | `4.082 %` |
| Total Wire Length | `1143 µm` |
| Active Logic Cells (excl. fill & tap) | `90` |
| Physical Support Cells (fill, decap & tap) | `4475` |
| Total Placed Cell Instances | `4565` |

### Cell Usage by Category

| Category | Standard Cells Used | Count | Role in `tt_um_sudarsanamr_pwm` |
| --- | --- | ---: | --- |
| **Misc** | `dlygate4sd3`, `conb` | 28 | Tie-off cells (`conb`) driving the 23 constant-`0` outputs (`uo_out[7:1]`, `uio_out`, `uio_oe`) and delay cells (`dlygate4sd3`) added for hold-time fixing |
| **Combo Logic** | `a211o`, `o22a`, `a22o`, `a21o`, `and2b`, `a21oi`, `o2111a`, `a221o`, `o21ai`, `a31o`, `and3b`, `o21a` | 23 | Compound AOI/OAI gates implementing the 8-bit incrementer (`counter + 1`), synchronous reset mux, and comparator (`counter < ui_in`) |
| **Clock** | `clkdlybuf4s25` | 9 | Delay buffers inserted during CTS / post-CTS timing repair to prevent hold violations on short paths |
| **Flip Flops** | `dfxtp` | 8 | Exact 1-to-1 mapping for the 8-bit `reg [7:0] counter` register |
| **AND** | `and4`, `a21boi`, `and3` | 7 | Multi-input AND/compound logic for counter carry chain and PWM comparison |
| **Inverter** | `inv` | 6 | Signal inversions and buffering |
| **NAND** | `nand2`, `nand2b`, `nand3` | 5 | Basic combinational NAND gates |
| **Buffer** | `clkbuf` | 4 | Clock-tree buffers distributing `clk` evenly to all 8 flip-flops |
| *Subtotal (Active Logic)* | | **90** | |
| **Tap** | `tapvpwrvgnd` | 225 | Regular substrate/well-tap grid tying N-well/P-sub to `VPWR`/`VGND` to prevent latch-up |
| **Fill** | `decap`, `fill` | 4250 | Decoupling capacitors (stabilizing power rails) and filler cells (metal/well continuity & density rules) |
| **Total Placed Instances** | | **4565** | |

**Key takeaways:**
- The 8-bit PWM generator is compact (`90` active cells, `4.082%` core utilisation), so ~95.9% of the fixed Tiny Tapeout tile is populated with `decap` and `fill` cells to keep `VPWR`/`VGND` rails continuous and meet foundry density requirements.
- Even on a small design, `dlygate4sd3` and `clkdlybuf4s25` delay cells are expected: short register-to-register paths in the 8-bit counter can arrive too fast relative to clock skew, so OpenROAD's resizer adds delay cells to guarantee zero hold violations across corners.

---

## 3. Warnings Log & Explanations

Every warning recorded in `runs/wokwi/warning.log` (38 lines total, 0 errors in `error.log`):

| Flow Stage | Warning Message (Occurrences) | Explanation & Impact |
| --- | --- | --- |
| **Timing Constraints (`checksdcfiles`)** | `'PNR_SDC_FILE' is not defined. Using generic fallback SDC for OpenROAD PnR steps.` (1)<br>`'SIGNOFF_SDC_FILE' is not defined. Using generic fallback SDC for OpenROAD PnR steps.` (1) | No custom `.sdc` timing constraint file was specified in `src/config.json`, so the flow automatically generated a standard single-clock SDC from the default clock period. **Benign.** |
| **DEF / Pin Setup (`applydeftemplate`)** | `Bterm VPWR is declared as a 'POWER' pin. It will be ignored.` (1)<br>`Bterm VGND is declared as a 'GROUND' pin. It will be ignored.` (1) | Signal-pin template/timing scripts skip the `VPWR` and `VGND` block terminals (`Bterm`) because they are power/ground rails handled separately by the PDN generator. **Benign.** |
| **Static Timing Analysis (`openroad-sta*`)** | `[STA-1140] ... library sky130_fd_sc_hd__<tt/ff/ss> already exists.` (18) | OpenSTA loads multi-corner Liberty (`.lib`) files (`tt_025C_1v80`, `ff_n40C_1v95`, `ss_100C_1v60`) across repeated pre-, mid-, and post-PnR timing stages; re-reading an already loaded library triggers this duplicate-load notice. **Benign.** |
| **Design Repair (`repairdesignpostgpl`)** | `[RSZ-0020] found 2 floating nets.` (1) | OpenROAD's resizer flagged two nets lacking an active driver-to-sink signal path (commonly created by unused input/constant expressions such as `_unused` or tie-off scaffolding). Disconnected-pin checking (`49-checker-disconnectedpins`) and LVS both passed cleanly. **Benign.** |
| **Detailed Routing (`detailedrouting`)** | `[DRT-0349] LEF58_ENCLOSURE with no CUTCLASS is not supported. Skipping for layer mcon / via / via2 / via3 / via4` (10) | Known Sky130 tech-LEF compatibility message in TritonRoute: the PDK includes LEF 5.8 via-enclosure directives without explicit `CUTCLASS` definitions, so DRT falls back to standard via rules. Full via-enclosure compliance is still verified at signoff by Magic DRC and KLayout precheck. **Benign.** |
| **Wire Length Check (`checker-wirelength`)** | `Threshold for Threshold-surpassing long wires is not set. The checker will be skipped.` (1) | Tiny Tapeout's default config does not set a hard per-net wire-length cutoff, so the step reports total wire length (`1143 µm`) without enforcing a threshold failure. **Benign.** |
| **IR Drop Analysis (`irdropreport`)** | `'VSRC_LOC_FILES' was not given a value, which may make the results of IR drop analysis inaccurate...` (1) | No top-level package/pad voltage-source location file was provided. Because a Tiny Tapeout tile is a macro integrated onto a shared shuttle die rather than a standalone chip, the warning itself notes it can be safely ignored. **Benign.** |
| **Design Antenna Check (`checkdesignantennaproperties`)** | `Cell 'tt_um_sudarsanamr_pwm' has (9) input pin(s) without antenna gate information. They might not be connected to a gate.` (1) | Matches the exact **9 unused inputs** in `src/project.v`: `ena` (1) + `uio_in[7:0]` (8). Because `_unused = &{ena, uio_in, 1'b0}` simplifies to constant `0` during synthesis, those 9 pins do not drive any transistor gate. **Expected & benign.** |
| **Design Antenna Check (`checkdesignantennaproperties`)** | `Cell 'tt_um_sudarsanamr_pwm' has (23) output pin(s) without antenna diffusion information. They might not be driven.` (1) | Matches the exact **23 constant-0 outputs** in `src/project.v`: `uo_out[7:1]` (7) + `uio_out[7:0]` (8) + `uio_oe[7:0]` (8). Only `uo_out[0]` is actively driven by dynamic logic; the rest are tied to `0` through `conb` tie cells. **Expected & benign.** |
| **Manufacturability Report (`reportmanufacturability`)** | `klayout__drc_error__count not reported. KLayout.DRC may have been skipped.` (1) | The `gds` workflow runs Magic for DRC signoff (`62-magic-drc`, Passed) and delegates KLayout DRC (`drc_feol`, `drc_beol`, `drc_offgrid`, etc.) to the separate `precheck` workflow, which also passed green. **Expected & benign.** |

---

## 4. Layout & 3D Viewer Analysis

### Full-Tile 3D View
![Full Tile 3D Layout](layout_3d_full.png)

- **Power distribution network:** Four pairs of thick vertical dark-purple **`met4`** power straps (`VPWR`/`VGND`) span the height of the tile, supplying power down to the thin horizontal medium-blue **`met1`** rails running along the top and bottom of every cell row.
- **Standard-cell rows, taps & fill:** Horizontal standard-cell rows fill the entire core. Roughly 96% of the area shows the repeating tan/orange **`li1`** pattern of the 4,250 `decap`/`fill` cells interspersed with regular vertical columns of the 225 `tapvpwrvgnd` well-tap cells.
- **PWM logic cluster (top-right):** All 90 active cells of `tt_um_sudarsanamr_pwm` are tightly placed in the upper-right corner right beneath the active top-edge I/O pins (`clk`, `rst_n`, `ui_in[7:0]`, `uo_out[0]`) to minimize wire length (`1143 µm`).

### Zoomed 3D View — Active Logic, Standard Cells & Metal Routing
![Zoomed 3D Layout](layout_3d_zoom.png)

- **Standard cells:** Across the top ~6 rows of the upper-right cluster, the repeating fill pattern gives way to varied **`diff`/`poly`/`li1`** cell internals representing the 8 `dfxtp` flip-flops, 23 complex combo gates, `and`/`nand`/`inv` logic, `clkbuf` buffers, and delay/tie cells.
- **Power rails:** Thin horizontal blue **`met1`** power/ground rails border every standard-cell row and tie via stacked vias into the thick vertical **`met4`** power straps.
- **Design logic & routing:** Dense pale-blue (**`met2`**) and cyan (**`met3`**) tracks interconnect the counter flip-flops, incrementer, and `<` comparator, then route directly up to the top-edge I/O pins.

---

## 5. RTL-to-GDS Flow Explained

1. **Synthesis (`yosys`):** Translates the behavioral Verilog in `src/project.v` (`counter` register, `+ 1` adder, `< ui_in` comparator, and constant `0` assignments) into a structural gate-level netlist mapped to real `sky130_fd_sc_hd` standard cells while folding unused logic (`_unused`) away.
2. **Floorplan (`openroad`):** Defines the fixed Tiny Tapeout tile outline and core region, creates uniform standard-cell rows, locks the top-edge I/O pin positions, inserts the `tapvpwrvgnd` well-tap grid, and constructs the `VPWR`/`VGND` power distribution network (`met1` rails + `met4` straps).
3. **Placement (`openroad`):** Assigns physical `(x, y)` positions to all 90 active logic cells—globally pulling interconnected cells close to their top-edge I/O pins to minimize wire length, then legalizing every cell cleanly onto valid row sites with zero overlaps.
4. **Clock-Tree Synthesis (`openroad`):** Builds a balanced distribution tree from `clk` to all 8 `dfxtp` flip-flops using `clkbuf` buffers so every bit of `counter` receives the clock edge at virtually the same time (minimizing skew), followed by post-CTS timing repair inserting `clkdlybuf4s25` and `dlygate4sd3` delay cells to eliminate hold violations.
5. **Routing (`openroad`):** Connects every logical net with physical metal wires and vias across `met1`–`met4`. Global routing allocates tracks and checks antenna ratios; detailed routing draws the exact geometries (`1143 µm` total wire length) without shorts or DRC errors, after which `decap`/`fill` cells fill the remaining core area.
6. **DRC (Magic & KLayout):** Inspects every polygon in the final `tt_um_sudarsanamr_pwm.gds` against Sky130 foundry geometric rules (minimum metal widths and spacings, via enclosures, off-grid vertices, well spacing, and layer density).
7. **LVS (Netgen):** Extracts a SPICE circuit netlist back out of the physical GDSII polygons and compares it against the post-routing Verilog netlist to verify that the fabricated layout is electrically identical to the logical circuit with no opens, shorts, or missing connections.
