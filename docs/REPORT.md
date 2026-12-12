# APC UPS Bridge (UPSBridge) rev E: design report

Isolated USB to RS-232 adapter for an APC Smart-UPS. Built with KiCad 10.0.8 (kicad-cli and its bundled Python `pcbnew` API).

Update 2026-12-12 (owner): revision D has since been fabricated and assembled by JLCPCB, tested, and is in service (live figures at https://status.optocloud.no/power). Revision E, described first below, has not been fabricated or tested. Statements further down that nothing was ordered were written before that.

## Rev E (2026-11-27): CH340C, no supply switch. This section is the current design.

Where this section and the ones below disagree, this section is right. The complete rev D project (board,
schematic, scripts, simulations, fab files, renders) is in `archive/revD`.

### Why

The owner does not want USB suspend handling or a per-board serial number. Those were the two things the
FT231XS was there for, so it is replaced by a CH340C running from 5 V, and everything that existed only to
serve the FT231X goes.

### Circuit changes

| Change | Detail |
|---|---|
| U1 is now CH340C (SOP-16, C84681, JLCPCB Extended) | 5 V supply, built-in clock. V3 (pin 4) has 100 nF to ground (C6), VCC (pin 16) has 100 nF (C5). R232 (pin 15) is grounded. Pins 7 to 12 and 14 are left open, as the data sheet allows. |
| USB D+ / D- go straight from D1 to U1 | R1, R2 (27R) and C3, C4 (47 pF) removed. Data sheet: "Connect directly to the D+ / D- data line of the USB bus without a series resistor"; the pull-up is internal. |
| TXD and RXD go straight to U2 | U1 runs from the same 5 V as U2, so its levels fit: TXD high is at least VCC - 0.6 V against a U2 threshold of 0.7 x VCC, and the RXD threshold is 2.3 V against a 5 V CMOS output. Level buffer U5, its capacitor C17 and the divider R7, R11, R12 removed. |
| No supply switch | Q1, Q2, R8, R9, R10, C20 and JP1 removed. U2 is powered whenever the cable is in, also in USB suspend. |
| R6 (10k) now pulls TXD up to +5V | Holds the line to the UPS at mark while U1 is in reset (its TXD is only a 100 uA high then). |
| New R1 = 4k7 from DTR# (pin 13) to ground | The CH340C reads DTR# as a configuration input during enumeration; a 4.7k pull-down makes it "apply for larger supply current" in its descriptor (data sheet section 5.1). The board draws 120 to 155 mA. The data sheet does not give the two current values. |
| New R15 = 1R between 5V_F and the bulk capacitors C9, C16 | See "Plug-in" below. C7 and C8 stay directly at U2 pins 2 and 3. The LED (R5, D4) sits on the bulk side. |

Net result: 32 placed parts (was 45) and 17 BOM lines (was 21). Removed 15 parts, added one (R15).
New part numbers, both looked up on jlcpcb.com on 2026-11-27 and both Basic: 4k7 C23162 (0603WAF4701T5E),
1R C22936 (0603WAF100KT5E).

### Plug-in: why R15 exists

The switch of rev D also soft-started U2. Without it the two 4u7 capacitors are hot-plugged behind the
ferrite. Simulated with the same models as before (`sim/sim_power.py`, 15 cases):

| | 5.0 V port, 1 uH cable | 5.25 V port, 3 uH cable | 5.25 V port, 0.3 uH cable |
|---|---|---|---|
| 5V_F peak, bulk capacitors directly on 5V_F | 5.75 V | 6.16 V | 6.21 V |
| 5V_F peak with R15 = 1 ohm | 4.95 V | 5.30 V | 5.21 V |

The absolute maximum of U2 (and of the CH340C) is 6 V. With R15 the rail never rises more than 0.06 V above
the port voltage in any case, the converter in U2 starts once and never stops, and the U2 supply is 4.61 V
in the weakest case (4.75 V port, 0.6 ohm cable, 145 mA). 0.47 ohm gives 5.58 V in the worst case, 2.2 ohm
5.19 V. The plug-in current peak is 2.5 to 4.0 A for a few microseconds (rev D: 1.4 to 1.9 A).

Running current 120 mA (155 mA at the U2 maximum). In USB suspend it stays at 113 to 148 mA: the board
does not meet the 2.5 mA suspend limit, by the owner's decision.

### Signal simulation (`sim/sim_signal.py`, 12 cases)

All bytes are read correctly in both directions at 2400, 9600 and 115200 baud, including with the CH340C
clock 1.8 % fast or slow (its data sheet limit over -25 to 75 C; 1.2 % over -5 to 55 C). RS-232 levels are
unchanged from rev D. The two fault cases (foreign +/-12 V on the UPS RX pin) behave as before.

### Board

Only the USB half changed. Nothing on the UPS side of the barrier, the barrier itself, the mounting holes,
the outline or the bottom silkscreen was touched (except the text "rev D" -> "rev E", front and back).

- U1 lies flat in the lower strip, centre 22.3 mm from the left edge and 24.2 mm from the top edge, pin 1 at
  the top right. TXD and RXD leave pins 2 and 3 as two parallel top-layer tracks straight into U2 pins 9
  and 8 (about 6 mm).
- D1 now stands beside the socket pins, C19 directly below it. Socket pin 1, C19 and D1 pin 5 are joined on
  the top layer with no via, through the gap under the diode body. D1 outputs run straight down into U1
  pins 5 and 6 (about 6 mm, top layer, parallel, no parts in the lines).
- Socket to D1: on the top layer with no vias (owner's instruction, 2026-11-27). D+ passes above the D- pin
  (about 5.5 mm), D- drops straight to the lower diode input (about 4 mm). Both run for about 2 mm under the
  rear edge of the socket. A ground via sits at D1 pin 2 between them. The USB lines have no via anywhere,
  and the bottom layer carries no tracks on the USB side.
- C6 directly above pin 4 (V3), C5 beside pin 16 (VCC), R6 above C5 on the same +5V block. DTR# runs under
  the chip to R1 at its left end. R15 stands where Q1 was.
- Inner layer 2: the 3.3 V and switched-5 V islands are gone. The VBUS island lost its tail to the old D1
  position. The +5V island now runs down the left and along the bottom to a via between R6 and C5.
- Vias at pad edges (hole not under the pad) at C19, C6, C5, U1 pin 1 and D1 pin 2. Solid copper blocks
  join 5V_F (ferrite, R14, R15, C7), 5V_B (R15, C16, C9), +5V (U1 pin 16, C5, R6) and V3 (pin 4, C6).
- Nine stitching vias added at grid and fence positions that the removed parts had blocked. Seven ground
  vias that belonged to removed or moved parts were deleted.
- The edit was made by a script that removes named items and adds listed ones on a copy of the rev D board
  (`archive/revE_edit`, record only). `gen_pcb.py` and `route.py` were not run. Teardrops are still off.

### Results as run

| Check | Result |
|---|---|
| ERC | 0 errors, 0 warnings |
| DRC with schematic parity | 0 violations, 0 unconnected items, 0 parity issues, no exclusions |
| Fab files | `fab/` regenerated: gerbers, drill, BOM (17 lines, every line has an LCSC number), placement (32 rows) |

### Host side

The udev rule must match the CH340 instead of 0403:6015 and cannot use a serial number. The usual ID is
1a86:7523 (from memory, not from the data sheet: check with `lsusb`); the Linux driver is `ch341`. With
more than one CH340 adapter on the host, match on the USB port path. The autosuspend setting no longer
matters to the board.

### Could not verify (rev E)

- Nothing was built or measured.
- CH340C values are from WCH data sheet CH340DS1 V3D. Its operating range is -20 to 70 C (the FT231X was
  rated to 85 C).
- The supply current the CH340C declares with and without the DTR# pull-down is not in the data sheet.
- The U2 supply ripple with the bulk capacitors behind 1 ohm was not simulated (the converter model is a
  steady current). C7 and C8 are directly at the pins.
- JLCPCB stock of the CH340C was not checked. Its placement rotation follows the same SOIC rule as U2 and
  must be checked in the placement preview.
- The top-layer VBUS, D+ and D- tracks run for about 2 mm under the rear edge of the USB socket.

## Rev D (2026-11-23): ADM3251E on four layers. Superseded by rev E above where they differ.

Everything below this section describes rev A to C (FT231XS, ADuM1201, MAX3232, B0505S-1WR3, MCP1702 on two layers) and is kept as history. The rev C project is archived in `archive/revC`. Where the two disagree, this section is right.

### Why

The owner asked for the SIP-4 DC-DC module to go. Its package puts the primary and secondary pins 2.54 mm apart (about 1 mm of copper spacing on the board), the Mornsun part was removed from the JLCPCB assembly library, and the replacement clone had an unconfirmed pin-row position. The owner chose the ADM3251E and a 4-layer board.

### Circuit

USB-B, USBLC6-2SC6, FT231XS as before. Then:

| Part | Job |
|---|---|
| U2 ADM3251EARWZ (SOIC-20 wide) | Isolation of data and power plus the RS-232 driver and receiver, 2.5 kV rms for 1 minute (UL 1577), 7.6 mm package creepage. Replaces U2 ADuM1201, U3 MAX3232, PS1 and U4 of rev C. |
| U5 SN74AHCT1G125 (SOT-23-5) | Level buffer FT231X TXD (3.3 V) to U2 TIN. U2 runs from 5 V and its input high threshold is 0.7 x VCC = 3.5 V (data sheet rev G, table 1), which a 3.3 V output does not reach. The AHCT input threshold is 2.0 V and its input may be driven while its supply is off. |
| R7, R11, R12 (3 x 10k) | Divider from the 5 V ROUT output to the 3.3 V FT231X RXD input (3.1 V high level). |
| R6 10k to +3V3 | Holds TXD at mark while the FT231X is in reset. |
| C7 100n, C8 10n | U2 VCC decoupling at pins 3 and 4. C9, C16 (2 x 4u7) bulk on the switched rail. |
| C10 100n, C15 10n | VISO decoupling. C11 = V+ to VISO, C12 = C1, C13 = C2, C14 = V- to ISO_GND (all 100n 50 V), as in data sheet figure 14. |
| Q1, Q2, R8, R9, R10, C20, JP1 | Supply switch for U2 (and U5), on only while the FT231X is configured and not suspended. U2 draws up to 110 mA with no load and 145 mA with a 3 kohm load, far above the 2.5 mA USB suspend limit. |
| D4, R5 | Power LED, now on the switched 5 V rail on the USB side (VISO must not power external parts). |
| D2, D3 | Both SMAJ15CA now. The U2 driver can swing to about 10 V unloaded, which the 7 V part of rev C would clip. TOUT is rated +/-15 V, RIN +/-30 V, and both pins have 15 kV ESD protection inside U2. R3, R4 (100R) unchanged. |

Two changes came from the simulation, not from the data sheet:

1. The switch now takes its input from 5V_F (after the ferrite, before R14). In rev C it sat behind R14; 145 mA through 2.2 ohm would have cost 0.32 V and taken U2 below its 4.5 V minimum on a weak port.
2. The gate network is R8 = R9 = 10k with C20, and the Miller capacitor C21 is removed. With the rev C values the gate loop turned the start-up current step of U2 into a 1.5 V dip on its own supply, and the converter started and stopped 14 times before settling (6 times with the capacitor removed but 100k resistors). With the new values it starts once and stops once in every case simulated.

### Board

- 61.5 x 30 mm (was 74 x 30), four copper layers, 1.6 mm. Signals on top and bottom, a ground plane on each inner layer, split at the barrier like the outer pours. The inner layers carry no tracks on purpose: an unbroken plane under every signal and under U2 is what the extra layers are for.
- Layout: J1, U1, U2 and J2 sit in one line along the middle. Every other part is in the two 6 mm strips above and below that line, next to the pin it serves. The 30 mm height is set by the two connectors plus the corner holes.
- Barrier centre at x = 35 mm, under the body of U2. The keepout is 6.2 mm wide on all four layers (requirement: 4 mm). The two pad rows of U2 are 7.25 mm apart and no pad, track, via or pour is inside the keepout. The custom rule now demands 6 mm between any USB-side and UPS-side copper, with no exceptions for any part.
- The ground pins of U2 (4, 5, 6, 7, 10 and 11) join the pours solidly (no thermal relief) and have vias to the inner planes next to them: the chip sheds about 0.5 to 0.7 W through them. Junction rise is about 26 to 34 K at 47 K/W.
- Mounting holes (owner request): the 2 mm copper keepout is gone. The pour of each side runs to 0.4 mm from its two holes and each hole has a ring of 12 ground vias at 2.4 mm radius. The holes are still unplated with no exposed pad. H1 and H2 are in GND, H3 and H4 in ISO_GND, so metal screws into one metal chassis could bridge the two grounds if the solder mask under a screw head is damaged: use nylon screws or standoffs, or an insulating case.
- Stitching per side: 24 hole-ring vias, 21 edge vias, and 9 (USB side) or 5 (UPS side) grid vias. Pour minimum width is 0.6 mm.
- No via in pad. An earlier rev D layout had 8 vias in or touching surface-mount pads (C6, C8, C9, C17, R5, D4, D1 pin 5, U2 pin 11); the router allowed a via on a pad of the same net. Open via holes there wick solder and can tombstone 0603 parts. The router now keeps every via at least 0.35 mm (hole edge to pad edge) from every surface-mount pad, and a check of all vias against all pads finds none closer. D1 pin 5 gets a dedicated via beside the pad, and C6 and C5 hang directly under U1 pins 13/14 and 16.
- U2 ground pins 4 to 7 and 10 are joined by solid copper; the nearest plane vias are 0.8 to 2.4 mm from each pin. Pin 6 has no via of its own.
- No stitching capacitance across the barrier (overlapping inner planes, as Analog Devices application note AN-0971 suggests for radiated emissions) was added, because it would put copper of both domains inside the gap. The measures taken are the two inner ground planes, the via fence, and decoupling at the pins.

### Checked after the layout was finished (2026-11-24)

- U2 (C579198, ADM3251EARWZ, SOIC-20-300mil) and U5 (C7484, SN74AHCT1G125DBVR, SOT-23-5) both have a JLCPCB assembly-library page listing them as Extended parts with the right part number and package. The stock count is loaded dynamically and could not be read.
- FT231X data sheet (FTDI DS_FT231X, copy hosted by SparkFun): on the SSOP-20 package pin 19 is CBUS3 and "the default configuration is SLEEP#", described as "Goes low during USB suspend mode. Typically used to power down an external TTL to RS232 level converter". The I/O pins are 5 V tolerant, and the default maximum bus power descriptor is 90 mA. The data sheet says SLEEP# is low in suspend; it does not say it stays low before enumeration, so U2 may switch on at plug-in. That case equals the simulated "JP1 bridged" case, which is clean.
- SN74AHCT1G125 data sheet (ti.com): pin 1 OE, 2 A, 3 GND, 4 Y, 5 VCC, input high threshold 2 V. Matches the symbol and footprint.
- Placement rotations: the offsets used (SOT-23 family 180, SOIC and SSOP 270) match the current table of the Fabrication Toolkit KiCad plugin. An older table (JLCKicadTools) gives -90 for SOT-23. Only the JLCPCB placement preview can settle it.
- J2 pin 1: the HCTL data sheet could not be downloaded (access denied), so the pin 1 position is still taken from the Amphenol 54602 pattern the footprint is derived from.
- Routing: the VBUS filter (C18, FB1, R14, C1, C2) sits in the top strip next to the switch it feeds, and VBUS, SLEEP_N and UART_RXD cross the board as straight runs on the bottom layer.

### Results as run

| Check | Result |
|---|---|
| ERC | 0 errors, 0 warnings |
| DRC with schematic parity | 0 violations, 0 unconnected items, 0 parity issues, no exclusions |
| Power simulation (`sim/power_results.md`, 18 cases) | +5V and 5V_SW never above VBUS; highest VBUS peak 5.50 V (no clamp, 5.25 V port). U2 supply 4.91 to 5.19 V on normal ports, 4.59 V at VBUS 4.75 V through a 0.6 ohm cable with 145 mA. Switch-on current peak 300 to 560 mA for about 0.1 ms. Running current 121 mA (156 mA at the U2 maximum), suspend 0.12 mA. Converter starts once, stops once. |
| Signal simulation (`sim/signal_results.md`, 9 cases) | All bytes correct both ways at 9600 and 115200 baud. Level at the UPS RX pin +/-5.8 V nominal, +/-4.85 V with the minimum driver swing into 3 kohm, +/-9.3 V if the driver gives 10 V. A foreign +/-12 V source on the UPS RX pin puts 9.2 V on the pin, inside the 15 V rating. |

The U2 model is behavioural and built from data sheet limits. The converter start and stop voltages are not specified exactly, and the driver source resistance is an assumption, so these results show margins, not measured behaviour.

### Parts

21 BOM lines, 46 placed parts. New numbers, both looked up on 2026-11-23:

| Ref | Part | Number | Status |
|---|---|---|---|
| U2 | ADM3251EARWZ, SOIC-20 wide | C579198 | JLCPCB assembly listing found (Extended). Stock not checked. |
| U5 | SN74AHCT1G125DBVR, SOT-23-5 | C7484 | LCSC listing found. JLCPCB assembly stock not confirmed; JLCPCB also lists the G4 variant as C7495013. |

Removed: PS1, U3 MAX3232, U4 MCP1702, the ADuM1201, C21, the 560R preload resistors, the 1u and 10u capacitors, the 100k resistors and SMAJ7.0CA. The only through-hole parts left are the two connectors.

### Could not verify (rev D)

- Nothing was built or measured.
- Data sheet source: analog.com refused automated downloads. The values above were read from a text copy of data sheet rev G on a distributor mirror. `docs/datasheets/ADM3251E.pdf` is only the 2008 preliminary revision (same pinout, blank limits) and should be replaced with the current PDF.
- Radiated emissions. The converter in U2 runs at about 300 MHz. The data sheet reports 48 and 53 dBuV/m at 300 and 600 MHz on a plain 2-layer board against a 46 dBuV/m class B limit. Four layers help, but this board was not measured.
- USB current. The adapter draws about 120 to 160 mA. The FT231X reports 90 mA in its default descriptor. Hosts rarely enforce this, but a bus-powered hub may. FT_PROG can raise the reported value.
- CBUS3 = SLEEP# is the FT231X factory default and is assumed. JP1 bridged forces the switch on; the adapter then draws about 113 mA in USB suspend.
- JLCPCB rotation offsets for the SOIC-20 wide and SOT-23-5 packages follow the same table as before and must be checked in the placement preview, together with J2 pin 1 and the LED polarity.

# History: rev A to rev C

## Results as run

| Check | Result |
|---|---|
| ERC (`kicad-cli sch erc --severity-all`) | 0 errors, 0 warnings (`docs/erc.rpt`) |
| DRC (`kicad-cli pcb drc --schematic-parity --severity-all --all-track-errors`) | 0 violations, 0 unconnected items, 0 schematic parity issues (`docs/drc.rpt`) |
| Exclusions / waivers | none |

The isolation rules were tested by planting violations in a throwaway copy (tracks and a via in the gap, a capacitor moved into the gap, copper next to a mounting hole). DRC flagged all of them, so the clean result is not due to rules that never fire.

## Board

- 74 x 30 mm, 2 layers, 1.6 mm. Grown from 60 x 25 mm: the two connectors alone take 34 mm of length, and four M3 holes do not fit beside a 15.3 mm wide RJ45 on a 25 mm board.
- All SMD parts on top. J1, J2, PS1 are the only through-hole parts.
- J1 and J2 sit with their front faces flush with the short edges. Neither drawing specifies a board-edge position.
- Tracks 0.25 mm (signals), 0.3 mm (ground stubs), 0.4 mm (power, jack-side RS-232). Vias 0.6/0.3 mm. 56 vias, 442 track segments (rev C).
- Ground pour on both layers per domain; the bottom layer is an almost unbroken plane on each side.

## Isolation

- Keepout rule area `ISO_GAP`, 4.2 mm wide, full board height, both layers: no tracks, vias or pours.
- Custom rules in `upsbridge.kicad_dru`: 4 mm minimum between any USB-side and UPS-side copper; no pads in the gap except U2 and PS1; 2 mm copper clearance around the mounting holes.
- Mounting holes are non-plated with no copper.
- **Limit set by the parts, not the layout:** PS1's pins 2 (+5V) and 3 (ISO_GND) are 2.54 mm apart, so their pads are 1.04 mm apart. U2's pad rows are 3.0 mm apart. These are the only places where the two domains are closer than 4.2 mm.

## Pin numbers

No pin number in your netlist needed correcting. Each was compared with the KiCad symbol and a datasheet:

| Part | Checked against | Note |
|---|---|---|
| FT231XS | FTDI DS_FT231X v1.2 (archive copy) | all match; factory unique serial number confirmed |
| ADuM1201 | ADI datasheet Rev. B (mirror) | all match; not the current revision |
| MAX3232 | TI SLLS410O | all match; the Maxim/ADI datasheet could not be opened |
| MCP1702 SOT-23A | Microchip DS22008E | 1 GND, 2 VOUT, 3 VIN |
| B0505S-1WR3 | Mornsun B_S-1WR3 datasheet (read directly) | 1 GND, 2 Vin, 3 0V, 4 +Vo, contiguous 2.54 mm |
| USBLC6-2SC6 | secondary sources only | ST's own datasheet could not be opened |
| APC RJ45 | apcupsd manual, pinouts.ru | 1 = UPS TX, 6 = GND, 7 = UPS RX in 8-pin plug numbering |

The UPS jack is 10-position; an 8-pin plug sits centred, so your numbers are correct for the patch cable. J2 pins 2, 3, 4, 5, 8 are left unconnected (pin 2 carries a 12 V status output on some models, pin 3 is frame ground).

## Footprints created (in `lib/upsbridge.pretty`)

1. `Converter_DCDC_Mornsun_B05xxS-1WR3_SIP4`: new, from the Mornsun drawing. Pads 2 and 3 are offset ovals so a track can leave each pad outside the keepout.
2. `RJ45_8P8C_THT_54602-908LF`: KiCad's Amphenol 54602 footprint with pin holes opened from 0.76 to 0.90 mm so the in-stock HCTL jack also fits; front silkscreen trimmed.
3. `USB_B_THT_Horizontal_USB-B10-BRW`: KiCad's OST USB-B footprint (identical land pattern to the XUNPU drawing) with front silkscreen trimmed.

Custom symbols (`lib/upsbridge.kicad_sym`): B0505S-1WR3, MCP1702T-3302E/CB, and power symbols ISO_GND, ISO_3V3, ISO_RAW.

## Parts

All LCSC numbers in the BOM were loaded on jlcpcb.com / lcsc.com with matching MPN and package.

- **Unresolved: PS1 (B0505S-1WR3).** LCSC field left empty. C131038 lists the exact MPN and SIP package with about 75,000 in stock, but its manufacturer field is blank, so Mornsun (and therefore the pin order) is not confirmed.
- **Substitution: J2.** Amphenol 54602-908LF (C2847314) has zero stock. The BOM uses HCTL HC-RJ45-058-1-6 (C3000197), same hole pattern. Its drawing does not print pin numbers; pin 1 position is inferred from the identical contact arrangement.
- J1 is XUNPU USB-B10-BRW (C720549).
- U4 MCP1702T-3302E/CB (C33844) has only 492 in stock. MCP1703T-3302E/CB (C53352) is the likely drop-in, pinout not checked.
- FT231XS-R is in stock, so no CP2102N substitution.
- Basic parts: 100 nF, 4.7 uF, 1 uF, 10 uF, 47 pF, 100 ohm, 1 kohm. D4 is now also basic (red KT-0603R, C2286; see the review below). Everything else is an extended part; there is no basic MAX3232 or suitable ferrite.
- C10 is 10 uF 25 V and C11 1 uF 50 V because they sit on the unregulated rail.

## Assembly files

- BOM and CPL use JLCPCB's column layout. The exact header text for the part-number column could not be read from their sample file; `JLCPCB Part #` is used.
- Rotations (rev B): 180 degrees added for SOT-23 and SOT-23-6, 270 degrees for SOIC and SSOP, from the Fabrication Toolkit table that JLCPCB's KiCad guide now points to. The older JLCKicadTools table says -90 for SOT-23, so U4, Q1, Q2 and D1 are the parts to look at first in the placement preview. Two-pin parts are uncorrected. **The LED (D4) polarity is not verified.** Check it and the ICs in JLCPCB's placement preview.
- J1, J2 and PS1 are in the CPL with their footprint origin (pin 1 for the connectors), not the body centre.
- JLCPCB adds tooling holes for economic assembly if none are present; none are placed here.

## Could not verify

- No-load output voltage of the B0505S-1WR3 (not specified). The datasheet shows +10 % maximum at 10 % load; this board draws far less than the 20 mA minimum. U4 tolerates 13.2 V.
- Current-revision ADuM1201 creepage figures, ST's USBLC6 datasheet, Maxim's MAX3232 datasheet.
- APC pinout against an APC document (it is proprietary); both sources trace back to apcupsd.
- Board-edge position for either connector.

## Choices made

- D1 is wired flow-through: connector pins go to D1 pins 1 and 3, the series resistors hang off pins 6 and 4.
- Signal nets carry a leading `/` (KiCad's convention for labels on the root sheet).
- 22 reference designators are on the fabrication layer only (rev B); there was no room on the silkscreen. `docs/upsbridge-assembly-top.pdf` shows all of them.
- The schematic and board are generated by the scripts in `scripts/` (`gen_sch.py`, `gen_fp.py`, `gen_pcb.py`, `route.py`, `make_fab.py`); the router is a simple grid router written for this board.
- USB D+/D- are not length-matched or impedance-controlled; the FT231X is full-speed only.
- The KiCad install has no 3D models for the USB-B and RJ45 connectors, so they are missing from the renders. PS1 uses Murata's near-identical SIP-4 model.
- KiCad 10 had no global library tables configured on this machine, so the project tables list the standard libraries it uses.
- FTDI's reference circuit also shows 10 nF from VBUS to GND at the connector; it is not in your netlist and was not added.

## Second-pass review of values and ratings

One change made: **D4 green to red.** The green KT-0603G (C12624) is an emerald-green part listed at 3.1 V forward voltage, which leaves about 0.2 V across R5 from a 3.3 V rail. D4 is now the red KT-0603R (C2286, basic part, 1.8 to 2.4 V), giving roughly 0.8 to 1.5 mA through 1 kohm. Schematic, board, BOM and CPL were regenerated; ERC and DRC are still clean.

Checked and left as they are:

| Item | Rating or requirement | In this design |
|---|---|---|
| C1, C9 4.7 uF | 16 V | 5 V rail (5.5 V max on USB) |
| C10 10 uF | 25 V | unregulated ISO_RAW; Mornsun recommends 10 uF / 16 V |
| C11, C12 1 uF | 50 V | MCP1702 needs at least 1 uF in and out |
| 100 nF caps | 50 V | at most about 5.5 V (MAX3232 pump) |
| C14 to C17 | 0.1 uF at 3.0 to 3.6 V supply (TI table) | 0.1 uF; V+ cap to ground is allowed |
| R1, R2 / C3, C4 | 27 ohm and 47 pF per FTDI | as specified |
| FB1 | 1 A, 0.2 ohm | about 30 to 40 mA estimated |
| FT231X 3V3OUT | 50 mA | VCCIO plus ADuM1201 side 1, about 1 to 2 mA |
| ADuM1201 A grade | 1 Mbps, 2.7 to 5.5 V | 2400 baud, 3.3 V both sides |
| U4 MCP1702 | 13.2 V in, 250 mA | about 5 mA load |
| D3 SMAJ7.0CA | 7 V standoff, 12 V clamp, 200 uA leakage at 7 V | MAX3232 output is about +/-5.5 V; its pin tolerates +/-13.2 V (from memory of the Maxim datasheet) |
| D2 SMAJ15CA | 15 V standoff, about 24 V clamp (standard SMAJ figures; this listing could not be re-read) | RS-232 from the UPS; receiver input tolerates +/-25 V |
| Idle state | | FT231X TXD idles high, so the line to the UPS idles at mark; the ADuM1201 outputs default high if the other side is unpowered |

Things to be aware of (no change made):

- **PS1 runs far below its 20 mA minimum load** (about 5 mA here). Its output will sit above the datasheet's 5.5 V figure by an amount Mornsun does not specify. U4 and the 25 V / 50 V capacitors have margin for this. A bleed resistor from ISO_RAW to ISO_GND (for example 330 ohm, about 17 mA, needs a 0805 or two 0603 parts for power) would put PS1 in its specified range. That adds a part, so it is your call.
- **Mornsun lists "Hot plug: unavailable"** and a 9 V, 1 s input surge limit. A USB device is hot-plugged by nature. My estimate is that the cable, the 0.2 ohm ferrite and D1 keep the plug-in overshoot well under 9 V, but that is reasoning, not a measurement or a Mornsun statement.
- **VBUS capacitance** is 4.7 + 4.7 + 0.2 uF nominal plus whatever is inside PS1, right at the USB limit of 10 uF. Under 5 V bias the 0603 parts lose a good part of that, so the real figure is lower.
- **USB suspend current** (2.5 mA limit) is exceeded: PS1 alone draws about 8 mA unloaded. Hosts do not normally enforce this.
- MCP1702T-3302E/CB stock is low (492 when checked).

## Rev B: changes after the research review

Source: `reports/Isolated UPS serial adapter review.md`. ERC and DRC were rerun after the changes: ERC 0 errors and 0 warnings; DRC 0 violations, 0 unconnected, 0 parity issues, no exclusions. Board size and the isolation gap are unchanged. Nothing was added that bridges or narrows the gap.

| Change | Parts | Why |
|---|---|---|
| Soft-start switch on the DC-DC input | Q1 AO3401A, Q2 2N7002, R8, R9 100k, R10 10k, C20 100n, C21 10n, JP1 | PS1 is no longer hot-plugged with the USB cable (Mornsun: "hot plug: unavailable", 9 V surge limit). It is switched on by the FT231X SLEEP# output (CBUS3) only once the device is configured, and off in USB suspend. C21 is a Miller capacitor, giving a ramp of about 2 ms; C20 keeps Q1 off during the plug-in edge. Capacitance seen by the host at plug-in drops to about 5 uF. |
| Idle pull-ups on the transmit path | R6 10k (FT231X TXD to +3V3), R7 10k (MAX3232 T1IN to ISO_3V3) | TXD floats while the FT231X is in reset, and the isolator output is undefined while its own side ramps. The pull-ups keep the line to the UPS at mark. |
| DC-DC preload | R11, R12 560R in parallel on ISO_RAW | About 18 mA plus the circuit load, above the 20 mA minimum load. About 50 mW per resistor (100 mW parts). |
| USB reference-circuit capacitors | C18 10n on VBUS at J1, C19 100n at D1 pin 5 | FTDI and ST reference circuits. |
| Shield link | R13 0R between the USB shield and GND | FTDI advises against a hard-wired shield; the link can be removed or replaced. |
| Silkscreen | "RS-232 TO UPS - NOT ETHERNET" on the bottom | Mis-plug warning. There was no room for it on the top side. |

Checked and already correct in rev A: FT231X RESET# tied to VCCIO, MAX3232 T2IN tied to ISO_GND, ADuM1201 symbol pin directions (2 and 6 outputs, 3 and 7 inputs), TVS diodes at the jack ahead of the series resistors, ST USBLC6-2SC6 (C7519), 47 pF parts are C0G.

New LCSC numbers, each opened on jlcpcb.com (all basic parts): C15127 AO3401A, C8545 2N7002 (Changjing), C25803 100k, C25804 10k, C23204 560R, C21189 0R, C57112 10n 50 V X7R.

Design notes and limits:

- **The switch depends on CBUS3 being SLEEP#.** That is the factory default in the FT231X EEPROM table, but one datasheet paragraph says PWREN#. If the isolated side does not power up on the first board, bridge JP1 (forces the switch on, still soft-started) and reprogram CBUS3 with FT_PROG or ftdi_eeprom.
- Q1 runs with a gate drive of half of VBUS (about 2.5 V). AO3401A is specified at 2.5 V (85 mohm maximum); its pinout (1 gate, 2 source, 3 drain) is taken from the KiCad symbol, the AOS datasheet text could not be read.
- The 2N7002 threshold is listed as up to 2.5 V against a 3.3 V drive; it only has to sink about 25 uA.
- The ramp time and the plug-in behaviour are calculated, not simulated or measured. Check 5V_SW with a scope on the first board.
- No load-switch IC was used: the only one I could confirm in JLCPCB's library (SY6280AAC, C55136) has a 6 V absolute maximum and no slew control, and TI's TPS22918 and TPS22919 could not be confirmed there (the parts search returned nothing, but it also returned nothing for parts that do exist). The discrete switch uses only basic-library parts and Q1 tolerates 30 V.
- Not done: tooling holes (JLCPCB adds them), a capacitor footprint across the barrier (it would bridge the two grounds, which you ruled out), an input inductor for the DC-DC.
- PS1 still has no confirmed LCSC number. C131038 is listed with the right part number and package but no manufacturer.

## Checklist pass (rev B)

Applied by hand: the azonenberg/pcb-checklist schematic and layout lists (https://github.com/azonenberg/pcb-checklist), JLCPCB's assembly help pages, and section 4 of TI's Digital Isolator Design Guide (SLLA284). No third-party tool was installed or run.

Items that pass: ERC and DRC clean with no exceptions; pin numbers checked against datasheets (see above); decoupling at every IC; ESD protection on every off-board data line; UART TX/RX pairing; enable polarity of the power switch; defined idle states (R6, R7, R10); thermal reliefs on plane connections; no vias in pads; silkscreen text within JLCPCB limits and clear of pads; revision marked on both sides; mounting holes isolated with 2 mm copper clearance; nothing under the isolator on either layer; courtyards do not overlap, which keeps parts further apart than JLCPCB's minimum SMD spacing table asks.

Items that do not pass, or are open:

- **No dedicated test points on the power rails.** 5V_SW and ISO_RAW can be probed on PS1's through-hole pins 2 and 4, ISO_3V3 only on a capacitor pad (C13). UPS_TX, UPS_RX and ISO_GND have test points.
- **No fuse or reverse-polarity protection at the power inlet.** The inlet is a keyed USB-B socket fed by a current-limited host port.
- **Ceramic capacitor derating.** C1 and C9 (4.7 uF, 16 V, 0603) lose capacitance at 5 V bias; the figure was not read from Samsung's curve. Mornsun asks for 4.7 uF at the converter input.
- **No fiducials or tooling holes.** JLCPCB's Economic assembly does not need fiducials and adds its own 1.152 mm tooling holes. The board is dense, so they may land in the ground pour.
- **Footprints not checked against physical parts** (1:1 print), and the USB-B and RJ45 connectors have no 3D model.
- **USB D+/D- are not a controlled-impedance pair** (full speed, about 15 mm).

## Rev C: simulation and the fix it led to

The analog parts of the board were simulated with ngspice (the engine shipped with KiCad), driven from `sim/sim_power.py` and `sim/sim_signal.py`. Result tables are in `sim/power_results.md` and `sim/signal_results.md`, graphs in `sim/*.png`.

**Problem found:** in rev B the ferrite bead (FB1) and C1 formed a lightly damped resonant circuit. At plug-in the +5V rail rang to 7.2 V (1 uH low-resistance cable) and 7.75 V (3 uH cable, VBUS 5.25 V) for a few microseconds. The USBLC6 clamp is on the connector side of the ferrite and does not limit this. The rail feeds the FT231X.

**Fix (rev C):** R14, 2.2 ohm 0603 (C22939, basic part, confirmed on jlcpcb.com), in series between FB1 and the +5V rail. C1 moved next to it. A sweep of 1, 1.5, 2.2 and 3.3 ohm over five cable cases showed 2.2 ohm is the smallest standard value with no overshoot in any case; 1 ohm left 0.36 to 0.65 V on long cables. Cost: about 90 mV of drop at the 41 mA running current.

Simulated results for rev C (ERC and DRC rerun after the change: 0 errors, 0 violations, 0 unconnected, 0 parity issues):

| Check | Result |
|---|---|
| +5V peak at plug-in, all cable cases | equal to VBUS or below (4.98 V at 5.0 V in, 5.23 V at 5.25 V in) |
| VBUS peak at the connector | 5.2 to 5.5 V |
| 5V_SW (PS1 input) during plug-in, switch off | 0.005 V |
| Soft-start ramp, 10 to 90 % | 1.3 to 1.7 ms, cable current peak 50 to 82 mA |
| ISO_RAW / ISO_3V3, nominal | 5.16 V / 3.29 V |
| ISO_3V3 with VBUS 4.4 V and the weakest Q1 | 3.29 V (ISO_RAW 4.53 V) |
| Running / suspend current | 41 mA / 0.13 mA |
| Level at the UPS RX pin, 9600 baud | +/-5.45 V nominal, +/-5.24 V into 3 kohm with 3 nF and a 25 m cable; all bytes read correctly both ways, also at 115200 baud |
| Foreign +/-12 V driver (300 ohm) on the UPS RX pin | pin held at 8.5 V, MAX3232 driver current 28 mA |

Limits of the simulation:

- The FT231X, ADuM1201, MAX3232, PS1 and U4 are behavioural models built from datasheet figures, not vendor models. USB enumeration, the MAX3232 charge-pump start-up and any isolator power-up glitch are not simulated.
- The PS1 model does not include the extra voltage rise below 10 % load, its 270 kHz ripple or its internal start-up.
- Q1 and Q2 are level-1 models fitted to datasheet threshold, on-resistance and capacitance.
- Assumed values: ferrite low-frequency inductance 1.5 uH, cable inductance 0.3 to 5 uH, TVS capacitance 1 to 3 nF, 1 uF inside PS1, C1 and C9 derated to 3 uF.
- The FT231X absolute maximum supply voltage (5.5 V from memory) was not re-read from the datasheet.

## Field evidence from the existing installation (reported by the agent on the NAS, 2026-11-23)

This replaces the earlier assumption that the UPS had only been used over USB.

- Since 2026-09-29 the SMT1000I has been running NUT apc_modbus over its RJ45 serial jack at 9600 8N1, slave 1, through a PL2303 USB to RS-232 cable and a home-made DB9 to RJ45 adapter with a straight patch cable.
- That adapter is wired, in 8-pin RJ45 numbering: pin 1 UPS TX, pin 6 ground, pin 7 UPS RX, with no handshake jumpers. This is the same assignment as J2 on this board, so the UPS-side pinout and the protocol settings are confirmed in practice on this unit. The source was still the community pinout, not an APC document.
- A PL2303 cable with ordinary RS-232 levels works, which supports the MAX3232 levels being sufficient.
- The PL2303 has been disabled by the USB hub three times (Nov 11, 14 and 22, logged as possible EMI). Those drops are the reason for this isolated board.
- The UPS's own USB-B cable stays in place: usbhid-ups over it is what cuts the UPS output at shutdown, because apc_modbus cannot.

Still not confirmed by this evidence: the pin 1 position of the substitute RJ45 jack on this board (HCTL HC-RJ45-058-1-6), the front-panel Modbus settings as displayed, and how the UPS reacts on battery when its RX line is undriven.

Host-side notes for bring-up: change the udev rule to match 0403:6015 and the board's serial number, keep the `ups-apc` symlink and `GROUP="nut"`, and add `ATTR{power/control}="on"` so the port is never autosuspended (the board switches its isolated side off in USB suspend).

## PS1 part number (decision of 2026-11-23)

At the owner's instruction PS1 now carries JLCPCB part number **C131038** in the schematic and BOM, so JLCPCB will place it. This overrides the earlier "unresolved" entries in this report.

What is confirmed about C131038 (jlcpcb.com listing): part number B0505S-1WR3, package "SIP,11.6x6mm", 5 V in, 5 V out, 1 W, 200 mA, extended library, wave soldering, economic and standard assembly. The listed figures (2400 uF capacitive load, 270 kHz, 30 mVp-p, 82 %, 8 mA no-load) are the same as Mornsun's datasheet.

What is not confirmed: the manufacturer (the field is blank, LCSC has no page for this number and no datasheet could be opened), and therefore the pin order. The footprint was checked against Mornsun's own drawing (datasheet 2026.09.07-A/7, page 6: pins 1 GND, 2 Vin, 3 0V, 4 +Vo on a 2.54 mm pitch, 1.00 mm holes, case 11.60 x 6.00 mm, pin 1 1.99 mm from the case end, pin row 0.90 mm from the long edge). If the delivered module is not marked MORNSUN, check its pin order before applying power: with the board unpowered, the module's pins 1 and 2 must be the input pair.

Update, same day: the owner read the pin order for C131038 as 1 = -Vin, 2 = +Vin, 3 = -Vout, 4 = +Vout. That is the same order as the footprint and symbol (1 GND, 2 Vin, 3 0V, 4 +Vo). The manufacturer is still not stated, and pin spacing and hole size for that listing were not checked by me.

## Final changes before ordering (2026-11-23)

- **Ground pour clean-up** (`scripts/stitch.py`, run by `route.py`). KiCad already removes pour copper that touches nothing. On top of that, every remaining top-layer pour region is now tied to the bottom plane by at least two vias (one stitching via added), and eight small fragments that hung on a single pad or via and had no room for a via were removed with no-fill rule areas (0.2 to 5.2 mm2 each; seven on the top layer, one on the bottom between the J1 pins). Remaining pour regions: 5 GND and 4 ISO_GND on top, one solid plane per domain on the bottom.
- **Bottom silkscreen artwork** added at the owner's request ("sLoPpEd bY cLaUdE / hope my ups / doesnt explode", a drawing of a UPS, "bOoM?"). Silkscreen only, no copper.
- **PS1:** C131038 has been removed from JLCPCB's assembly library. The owner is selecting C512048 (maker "rlt") in the order form. Its datasheet text gives the same pin order (1 -Vin, 2 +Vin, 3 0V, 4 +Vo), a 2.54 mm grid and 1.00 mm holes, a 20 mA minimum load, 1000 VDC isolation, 100 kHz, 75 mVp-p ripple. The position of the pin row in the case is only in its drawing and was not checked by me. The BOM file still carries C131038 until the choice is confirmed.

ERC and DRC after these changes: 0 errors, 0 violations, 0 unconnected, 0 parity issues, no exclusions.

- **Ground stitching** added afterwards: 74 vias on a staggered 3.5 mm grid tie the top pour to the bottom plane in both domains (130 vias in total on the board). They avoid pads, other holes and silkscreen text, so coverage is thinner under the text along the bottom edge. One 15 mm2 ground region under U1 still has a single via because no second one fits. ERC and DRC rerun: 0 errors, 0 violations, 0 unconnected, 0 parity issues.

- **Stitching redone and pours tidied (supersedes the two bullets above on stitching and fragments).** The staggered grid was replaced by a regular pattern: a via fence along the edges of each ground domain at about 2 mm pitch (following an arc around each mounting hole, and running along both sides of the isolation gap), plus a grid at about 4 mm pitch inside, aligned with the fence. 91 edge vias and 22 grid vias; positions blocked by a part, hole or track are left out, never moved. The pour minimum width was raised from 0.25 to 0.5 mm (thermal spokes 0.5 mm), which removes thin slivers such as the tongue of ground between D1 and C3/C4. Eleven fragments that still hung on fewer than two vias were removed. ERC and DRC rerun: 0 errors, 0 violations, 0 unconnected, 0 parity issues.

## USB protection corner reworked (2026-11-25)

Based on a hand edit by the owner. C19 now sits directly above D1 and reaches VBUS pin 5 through the gap
under the diode body, so socket pin 1, C19 and D1 pin 5 are joined on the top layer with no via. C3 and C4
stand on end with their signal pads level with D1 pins 6 and 4. D1 moved to (13.3, 26.65).
Result: ERC 0, DRC 0 violations, 0 unconnected, no via closer than 0.35 mm to an SMD pad.
The hand-edited board is kept in archive/user_edit/.

## Power on inner layer 2, shield tied to ground (2026-11-25)

Owner's decisions. This supersedes the earlier statements that both inner layers are solid ground and that
R13 links the shield.

- Inner layer 1 stays solid ground. Inner layer 2 carries three power islands, ground elsewhere:
  VBUS (socket pin 1 to the filter input), +5V (filter output to the FT231X) and switched 5 V (U2 supply
  capacitors to the buffer U5). Each island is one unbroken piece and is entered through vias placed beside
  the pads, not in them. Decoupling capacitors are still joined to their pins by top copper.
- No power track is left on the bottom layer. Bottom carries SLEEP_N, UART_RXD, +3V3 (4 mm), the LED hop,
  USB D+ (10 mm) and the ISO_GND surge return.
- R13 (0R shield link) removed. The USB socket shell is tied directly to GND on all four layers.
  The option of fitting a ferrite or RC in that position is gone.
- Result: ERC 0 errors 0 warnings, DRC 0 violations, 0 unconnected, 0 parity issues, 45 placed parts,
  no via hole closer than 0.32 mm to an SMD pad.
- Not re-simulated: the ngspice runs do not model copper, so they are unchanged by this.

## Hand edits by the owner and ground-track clean-up (2026-11-25, evening)

From here the board file is the master; the generator scripts no longer reproduce it.

- Owner's edits: USB D+ and D- both routed on the bottom layer as a pair, with one via each beside D1;
  VBUS via moved to between C18 and FB1; LED link tidied; some ISO_GND tracks removed.
- The VBUS island on inner layer 2 was stretched (top part now down to y = 3.8 mm) so it reaches the moved via.
- 85 ground track segments that lay wholly inside same-net pour were deleted. 18 were kept because the pour
  does not cover them (FT231X ground pins 6 and 16, C5, four short ISO_GND links by U2, part of the surge return).
- Result: DRC 0 violations, 0 unconnected, 0 parity issues.
- Open: the D+ and D- vias touch the edges of D1 pads 1 and 3 (hole edge 0.00 and 0.02 mm from the pad),
  and the VBUS via hole is 0.17 mm from C18 pad 1. DRC allows this (same net); with tented, unfilled vias
  there is some risk of solder being drawn into the hole.

## Vias re-placed at the pad edge (2026-11-25, late)

Owner's rule, replacing the earlier "no via within 0.45 mm of a pad" rule: a via may sit against the edge of
a pad as long as the hole is not under it; on the large ICs a via may sit in the pad.

- 24 ground vias moved to the edge of their pad (hole edge 0.05 mm outside the pad), 2 spare ones removed,
  6 left where they were (FT231X pins 6 and 16, Q2, JP1, a test point: no legal spot at the pad edge).
- U2 (SOIC-20W): one via in the outer end of each ground pad (pins 4, 5, 6, 7, 10 and 11). The cluster of
  five ground vias beside the chip is gone.
- Power vias at R14, C5 and U5 slid along their stubs to the pad edge; the +5V and 5V_SW islands on inner
  layer 2 were reshaped to follow.
- 5V_SW now forks from C8 into U2 pins 2 and 3 instead of running along the pad ends.
- Mid-route signal vias (SLEEP_N, UART_RXD, +3V3, LED link) were not moved.
- Result: DRC 0 violations, 0 unconnected, 0 parity issues. Each power island is still one piece.
- Follow-up: the three ground vias under C16 / C9 / C8 had cut across the 5V_SW island. Replaced by one via
  shared by C16 and C9 in the slot between their ground pads, and a direct top track from C8's ground pad to
  U2 pin 4. The island is now at least 2.8 mm wide past the capacitor row. Its narrowest place is at the
  UART_RXD via further down (1.3 mm on one side, 1.1 mm on the other). DRC 0 / 0.
- Later the same evening, on the owner's instructions: 3.3 V via placed in the middle of FT231X pads 13/14
  with a solid copper block joining the two pads; ground pours now connect solidly to SMD pads (thermal
  spokes only on through-hole pins); 5V_F runs straight from FB1 to C20/R8, and the LED link D4 to R5 is a
  straight top track with no vias. DRC 0 violations, 0 unconnected.
- 26 solid copper blocks added on the top layer joining neighbouring pads of the same net (supply rails,
  the charge-pump capacitors at U2, the switch parts, U2 ground and supply pins). USB D+ / D- left as
  plain tracks so the pair stays matched. DRC 0 violations, 0 unconnected.
- Tweaks (2026-11-25, 22:16): RS-232 lines on the UPS side widened to 0.4 mm; UART_RXD via moved to the left
  edge of the 5V_SW island (island now at least 2.8 mm wide all the way); C17 moved to directly above U5
  pin 5 (rotated, in line with the pin and its via), UART_TXD rerouted down the left of U5; teardrops
  enabled on all pads and vias but NOT yet drawn (KiCad draws them on refill in the editor, the fab files
  of 22:16 do not contain them); small back-side labels moved off holes. DRC 0 violations, 0 unconnected.
- 22:3x: C11 moved beside U2 pins 20/19 (same column as C12/C13), C10 and C15 moved one slot down to sit
  straight above pin 20. Teardrops were removed by this edit and must be redrawn in KiCad (press B) before
  the next export. DRC 0 violations, 0 unconnected.
- 22:4x: nine ground pad vias removed where the top pour already joins the pad solidly to stitched ground
  (C1, C2, C3, C4, C19, C14, TP3, U5 pins 1 and 3). Kept: the isolator's in-pad vias and its supply
  capacitors' vias, the TVS diode vias, and nine others that failed the test. Teardrops (159, drawn by the
  owner in KiCad) are in the exported files. DRC 0 violations, 0 unconnected.

## Placement tidy-up (2026-11-26)

- R4 turned 180 degrees: the isolator's RS-232 line enters the pad nearest the chip, the UPS side leaves
  towards D2.
- RXD divider re-laid as one row pointing at FT231X pin 4 (ground, R12, R11, pin 4). The node reaches pin 4
  on the top layer; one via and about 4 mm of bottom track removed.
- VBUS filter re-laid: FB1 feeds straight on to the switch, R14 drops down from FB1's output, and the +5V
  bar under R14 has C2 and C1 on either side with the island via directly below. +5V island reshaped.
- R7 not moved: a horizontal position in line with U2 pin 8 does not fit between the U1 and U2 courtyards
  (2.0 mm free, 3.05 mm needed).
- DRC 0 violations, 0 unconnected. 38 teardrops on the touched nets were removed and need redrawing in KiCad.

## Variant in `variant_swap` (2026-11-26)

A separate board, the main board is untouched. On the USB half the protection group (D1, C19, C3, C4) is in
the upper strip and the VBUS filter (C18, FB1, R14, C1, C2) and the LED (R5, D4) are in the lower strip.
The power switch (Q1, Q2, R8, R9, R10, C20, JP1) stays at the top: it does not fit below.

- Socket D+ / D- reach D1 on the top layer with no vias (about 9 and 11 mm); D1 to R1 / R2 runs down a lane
  between the socket pins and the FT231X (about 15 mm).
- VBUS drops from the socket pin to the filter on the top layer. C19 / D1 pin 5 are fed on the bottom layer.
- Inner layer 2 islands: 5V_F from the filter up to the switch, +5V from the filter to the FT231X,
  switched 5 V extended down to the LED. The VBUS island is gone.
- DRC 0 violations, 0 unconnected, 0 parity issues. No teardrops yet. Not compared on the bench.
- Variant, second step (2026-11-26): FT231X stood upright (rotated 180 degrees from the library orientation),
  USB pins facing the socket. R1 / R2 sit directly under D1's capacitors and feed straight down into pins
  11 / 12; C6 and C5 beside the left pin column; divider (R12, R11) and R6 in the strip below the chip;
  RXD node on the top layer only. 5V_F island now runs up the left edge and over the socket's upper shield
  lug. The earlier variant state is `variant_swap/archive/upsbridge_swap_ftdi_horizontal.kicad_pcb`.
  DRC 0 violations, 0 unconnected, 0 parity issues.
- Main board, switch area (2026-11-26): C20, R8 and R9 moved 0.1 mm so FB1 and C20 share one row and 5V_F
  runs straight from the bead into the switch; their pad-to-pad blocks were redrawn. R10 turned 180 degrees
  with the SLEEP_N via against its pad (the track no longer wraps round its ground pad). The `variant_swap`
  folder was deleted by the owner; the notes about it above are history only.
  DRC 0 violations, 0 unconnected. 19 teardrops on the touched nets need redrawing in KiCad.

## Owner's re-ordering finished (2026-11-26, evening)

The owner moved the VBUS filter next to the switch, R10 to Q2's gate, and stood D1 on end under R1 / R2 with
C3 / C4 in line. Connections completed on that basis:
- Solid copper areas instead of branching tracks: 5V_F (FB1.2, R14.1, R8.1, C20.1, Q1 source), +5V (R14.2,
  C2.1, C1.1, island via), gate node (R8.2, C20.2, Q1 gate, link to R9).
- VBUS: new via above C18 into the island on inner layer 2, island reshaped with an arm out to it.
- USB: the back-side pair comes up through a via at each D1 input; D1 outputs run straight up through
  C3 / C4 into R1 / R2 on the top layer. Ground via added at D1 pin 2.
- Two of the owner's ground vias moved 0.2 mm left (they were 0.15 mm from the D+ track on the back).
- DRC 0 violations, 0 unconnected. All teardrops removed, to be redrawn in KiCad.

## 3.3 V island and owner's edit 14 (2026-11-26, 18:3x)

- Inner layer 2 now has a fourth island, 3.3 V, under the FT231X (20.2..24.3 x 14.9..22.2 mm). The via in the
  pin 13/14 block, a via at pin 3 and R6's via drop into it. No 3.3 V track is left on the bottom layer.
- RXD node (pin 4 to R7) runs on the top layer under the chip, as the owner drew it; two vias removed.
- SLEEP_N run on the back moved 0.15 mm right (x = 24.65) so the pin 3 via clears it and the RXD track.
- Solid areas for 5V_F, +5V and the gate node refitted to the parts the owner nudged.
- DRC 0 violations, 0 unconnected, 0 parity issues. Teardrops are switched off.
