# APC UPS Bridge

Open hardware design for an isolated USB to RS-232 adapter for an APC Smart-UPS. A CH340C
USB-to-serial chip sits on the computer side, and an ADM3251E carries data and power across the
isolation barrier and drives the RS-232 lines on the UPS side. The UPS connects through an RJ45
socket, the computer through USB-B.

![Board render, top](renders/upsbridge_top.png)

## Status

| Revision | State |
|---|---|
| D | **Fabricated and assembled by JLCPCB, tested, and in service.** It is the adapter behind the live UPS figures at [status.optocloud.no/power](https://status.optocloud.no/power). Uses an FT231XS. |
| E | **Not fabricated, not tested.** This is the design in this repository: the FT231XS is replaced by a CH340C and the supply switch is removed. |

The files here are revision E. Its schematic and four-layer board are complete and pass KiCad's
electrical and design rule checks (`docs/erc.rpt`, `docs/drc.rpt`), but the changes from D to E
have only been simulated. `docs/REPORT.md` describes both revisions and what changed between
them.

Most of the design work, the report and the scripts were produced with an AI assistant (Claude)
under the owner's direction, with hand edits to the layout by the owner.

## Use at your own risk

Revision D working in service shows that the adapter functions. It is not a test of the
isolation barrier: the barrier follows the isolator's datasheet and the layout rules cited in the
report, and its withstand voltage has not been measured on a board. Do not rely on it for safety.
Revision E is unbuilt, so treat it as unverified.

One deliberate limitation of revision E: the board draws 120 to 155 mA at all times, also in USB
suspend, so it does not meet the USB suspend current limit.

This project is not affiliated with or endorsed by APC or Schneider Electric. Names are used
only to describe the equipment the adapter is designed for.

## Repository layout

| Path | Contents |
|---|---|
| `docs/REPORT.md` | The design report: circuit, part choices, simulations, layout, revision history |
| `docs/upsbridge-schematic.pdf`, `docs/upsbridge-assembly-top.pdf` | Schematic and assembly drawing |
| `docs/datasheets/` | Index of the datasheets cited (files not redistributed) |
| `upsbridge.kicad_sch`, `upsbridge.kicad_pcb`, `upsbridge.kicad_dru` | KiCad 10 schematic, board and custom rules |
| `lib/` | Project symbols and footprints |
| `scripts/` | Python generators for the schematic, board, routing and fabrication files |
| `sim/` | ngspice screening simulations with their result tables and plots |
| `reports/`, `research_notes/` | Background research on isolated UPS serial adapters |
| `renders/` | Renders of the current board |

Not published: fabrication outputs for revision E (`fab/`), which has not been ordered, scratch
output (`out/`), and `archive/`, the earlier revisions that the report mentions, revision D
included.

## Opening the project

Open `upsbridge.kicad_pro` in KiCad 10. The project library tables point at `lib/` through
`${KIPRJMOD}` and at KiCad's own libraries through `${KICAD10_SYMBOL_DIR}` and
`${KICAD10_FOOTPRINT_DIR}`.

## Running the scripts and simulations

The scripts use KiCad's bundled Python (for `pcbnew`) and NumPy, and the simulations load the
ngspice library that ships with KiCad.

## Licence

GNU General Public License, version 3. See `LICENSE`. Manufacturer datasheets are not included.
