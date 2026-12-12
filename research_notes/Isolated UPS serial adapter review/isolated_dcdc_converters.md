# Unregulated 1 W SIP-4 isolated DC-DC modules (B0505S class): correct application

Source-quality legend used below:
- **[DS]** = manufacturer datasheet / application note that I opened and read (text extracted from the PDF).
- **[SNIP]** = manufacturer document seen only as a search-result excerpt (not opened in full); treat wording as approximate.
- **[FORUM]** = forum post / hobbyist statement.

Primary documents read in full:
- Mornsun B05_S-1WR3 series datasheet, rev 2021.12.13-A/4 (covers B0505S-1WR3): https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf (mirror of the Mornsun PDF)
- Mornsun "Fixed Input Voltage DC/DC Converters Application Guide 2021" (25 pages): https://mornsun-power.com/index/support_category/download/vid/614.html
- Murata Power Solutions "DC-DC Converters Application Notes" DCAN-68 (DC-DC_AppNote.B02, 23 pages): https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us
- Recom RO series datasheet, REV 4/2020: https://recom-power.com/pdf/Econoline/RO.pdf
- Murata MEE1 series datasheet application-notes pages: https://www.omo-ic.com/pdf/481731/MEE1S0315SC/P4-P6.html

---

## 1. What happens below minimum load (no-load / light-load output voltage, reliability)

### Takeaway
Below about 10 % load the output of these open-loop converters simply rises; every manufacturer that addresses it says it does not damage the converter, only that datasheet specs are no longer guaranteed. For a genuine Mornsun B0505S-1WR3 the documented 10 %-load voltage is about 5.29 V, and for 5 V parts in this class the no-load figure ranges from roughly +6..+10 % (Mornsun-type, forum reading of the curve) to x1.25 (Murata MEE1) and, for older designs, up to x2 (Murata NMR, TI DCP) - all far below the 13.2 V limit of the MCP1702.

### Cited Findings
Mornsun B0505S-1WR3 (manufacturer):
- [DS] Output current "Max./Min." for B0505S-1WR3 is 200 / 20 mA (i.e. 10 % minimum load). - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Output voltage accuracy is not a number: "See output regulation curve (Fig. 1)" (the curve is an image and could not be read numerically). Load regulation 10 %-100 % load, 5 VDC output: 10 % typ, 15 % max. Line regulation ("other output", i.e. 5 V): 1.2 % per 1 % input change, max. - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Datasheet note 2: "If the product is not operated within the required load range, the product performance cannot be guaranteed to comply with all parameters in the datasheet." No statement of damage. - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] No-load input current, 5 V output: 5 mA typ, 10 mA max (full load 244 mA typ / 257 mA max). - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Mornsun worked example for load regulation, explicitly for B0505S-1WR3 (rated load 25 ohm): Vout at nominal input and 10 % load = 5.29 V; Vout at full load = 4.77 V; load regulation = (5.29-4.77)/4.77 = 10.9 %. - [Mornsun Fixed Input Application Guide 2021, sec. 2.2 c)](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Mornsun FAQ 4.2 "Can MORNSUN's DC/DC converters be used at no-load or light-load?": "The converters can be used at no-load or light-load applications. However, under this condition, the conversion efficiency of the converters is relatively low and some indicators may not meet the requirements of datasheet. From the view of reliability, it's better to avoid these applications and the minimum output current of the converters should be no less than 10% of rated one. It's suggested to use the converters at 30-80% load or to choose the converters with lower power." - [Mornsun Fixed Input Application Guide 2021, FAQ 4.2](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [SNIP] Another Mornsun 1 W datasheet (FB0505XT-1WR3 family note): "the minimum load should never be less than 10% of the rated output load. If the total required output power is less than 10%, a parallel bleeding resistor is required." - [Mornsun FB0505XT-1WR3 datasheet](https://www.mornsun-power.com/public/uploads/pdf/FB0505XT-1WR3.pdf)

Murata (manufacturer):
- [DS] "Unregulated low power isolated DC-DC converters may not have any active limiting of their output voltage and require a minimum load for the output voltage [to] remain within specification. The minimum load is typically 10% of full load... If the load is less than 10%, the output voltage will exceed the maximum in the specification, and this may be problematic for the application circuit." - [Murata DCAN-68, sec. 10 "No load output voltage"](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [SNIP] Murata terminology section: operation below minimum load "is normally not damaging to the converter but the output voltage may rise to an unacceptable level for the load". - [Murata DCAN-68](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Murata MEE1 series (1 W SIP, includes MEE1S0505SC): "The minimum load to meet datasheet specification is 10% of the full rated load... Lower than 10% minimum loading will result in an increase in output voltage, which may rise to typically 1.25 times the specified output voltage if the output load falls to less than 5%." (=> about 6.25 V for a 5 V part.) - [Murata MEE1 datasheet application notes](https://www.omo-ic.com/pdf/481731/MEE1S0315SC/P4-P6.html)
- [SNIP] Murata NMR series (older 1 W SIP): same sentence but "may rise to typically double the specified output voltage if the output load falls to less than 5%" (=> about 10 V for a 5 V part). - [Murata NMR datasheet pages](https://www.omo-ic.com/pdf/686752/NMR120C/P4-P6.html)

Recom (manufacturer):
- [DS] RO series (RO-0505S): "Minimum Load: 0%"; load regulation 10 % to 100 % load for 5 Vout: 15.0 % max; "Note5: Operation below 10% load will not harm the converter, but specifications may not be met". - [Recom RO datasheet](https://recom-power.com/pdf/Econoline/RO.pdf)
- [DS] RO tolerance envelope for RO-xx3.3S / RO-xx05S: envelope spans +10 % (upper bound at 10 % load) down to -5 % at 100 % load, with a "typical load line" inside it (labels +7 %, +5 %, -2 %, -5 %); envelope is only drawn from 10 % load. A separate "Deviation vs. Load" graph for RO-xx05S (curves 3.305, 0505, 1205) has a y-axis from -10 % to +25 % and an x-axis from 0 to 100 % load; the curve values could not be read from the extracted text. - [Recom RO datasheet](https://recom-power.com/pdf/Econoline/RO.pdf)

TI (manufacturer):
- [SNIP] TI DCP02 series datasheet (unregulated 2 W isolated): operation below 10 % load "can cause the output voltage to increase up to double the typical output voltage". - [TI DCP020503 datasheet](https://www.ti.com/document-viewer/DCP020503/datasheet/GUID-EAB042D1-61FC-4C4E-9E22-FF227BA8C4E7)

Forum statements (not manufacturer data):
- [FORUM] All About Circuits thread on an AliExpress ADuM3165 USB isolator with a Mornsun-type 2 W module (B0505S-2WR3 / A05_S-2WR3 datasheet): user measured 5.43 V (5.4-5.5 V) at the isolated output with a light load versus 5.09 V directly on the PC port; later 4.44 V at the isolator output with mouse + keyboard + external drive + USB stick attached. - [AAC forum thread](https://forum.allaboutcircuits.com/threads/usb-isolator-that-outputs-5-43-volts.207302/)
- [FORUM] In the same thread a poster reading the Mornsun 2 W tolerance curve reports: no load +6 % typical, 70 % load 0 %, 100 % load -2.5 % typical; with +/-5 % part tolerance a high-tolerance part is +9 % at 20 % load and a low part -6 % at 80 % load; another poster says a high part can start about 10 % high at no load. (This is their reading of a datasheet image for the 2 W part, not a measurement.) - [AAC forum thread](https://forum.allaboutcircuits.com/threads/usb-isolator-that-outputs-5-43-volts.207302/)

### Inferences
- For the genuine B0505S-1WR3 at 5.0 V in, the proposed 20 mA total load (10 %) should give about 5.29 V; at 5 mA (2.5 %) the output will be somewhat higher. Bounding cases from other vendors: about 5.3-5.5 V (Mornsun-style curve, +6..+10 %), 6.25 V (Murata MEE1 "x1.25 below 5 %"), 10 V (Murata NMR / TI DCP "up to double"). Even the worst documented class figure (10 V) is under the MCP1702 13.2 V maximum and the 25 V rating of the output capacitor, so the LDO post-regulator makes the light-load voltage rise harmless to the downstream circuit regardless of the preload.
- The harm from under-loading is specification-related (voltage rise, lower efficiency), not a documented wear-out mechanism: Recom and Murata say explicitly it does not harm the converter; Mornsun says the converter "can be used at no-load" but recommends at least 10 % "from the view of reliability" without naming a failure mechanism.
- With line regulation of about 1.2 %/% the module is essentially a fixed-ratio transformer: USB VBUS at 5.25 V raises the 10 %-load output to roughly 5.29 V x (1 + 1.2 x 5 %) = about 5.6 V.

### Gaps
- No measured no-load voltage for a genuine B0505S-1WR3 (1 W) was found in any forum or teardown; the Mornsun Fig. 1 "output regulation curve" is an image I could not read numerically. A bench measurement at 0 / 5 / 20 mA is the definitive check.
- The TI E2E thread "DCP010505B minimum load" could not be opened (HTTP 403).
- Whether the R3's "5 mA no-load input current" design (which implies some internal behaviour change at light load) limits no-load voltage better than older B0505S-1W parts is not documented.

---

## 2. Preload resistor, zener clamp, LDO post-regulator; dropout at low USB voltage

### Takeaway
A resistor across the output sized for about 10 % load is the standard, manufacturer-documented remedy (Murata calls it a "dummy load", Mornsun a "bleeding resistor"); a zener (with series resistor) is the documented alternative, and Mornsun itself builds its regulated IB/IE/IF modules as an unregulated stage plus linear regulator or zener. The planned 2 x 680 ohm preload plus MCP1702-3.3 is consistent with this guidance and has ample dropout margin at this load.

### Cited Findings
- [DS] Murata: "a dummy load should be fitted to the output to maintain at least 10% load, or a minimum load that maintains the output voltage within the tolerance of the application circuit. The simplest would be a resistor across the output, however, this then reduces the maximum current available as 10% is always utilised by the dummy load". - [Murata DCAN-68 sec. 10](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Murata zener alternative: "If the loss in a dummy load is unacceptable, a Zener diode can be fitted to clamp the voltage ... The Zener will require a current limiting resistor"; worked example for a 15 V output: 220 ohm + 15 V zener passes about 6.8 mA (about 10 % load) with a maximum excursion of 16.5 V; the zener stops conducting at about 60 % load. An improved zener + transistor "automatic pre-load circuit" switches off at 40-50 % load. - [Murata DCAN-68 sec. 10](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [SNIP] Mornsun: "If the total required output power is less than 10%, a parallel bleeding resistor is required." - [Mornsun FB0505XT-1WR3 datasheet](https://www.mornsun-power.com/public/uploads/pdf/FB0505XT-1WR3.pdf)
- [DS] Mornsun describes its regulated fixed-input series (IB, IE, IF) as "switching power supply, linear regulator or zener diode with regulated output", and recommends unregulated A/B/E/F/G/H series when the input is within +/-10 % and the load (e.g. "RS485 and CAN communication bus IC") tolerates poor accuracy. - [Mornsun Fixed Input Application Guide 2021, sec. 1.1](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Mornsun line-regulation example for a sister 1 W part (B0505LS-1WR3, full load 25 ohm): Vout = 5.32 V at Vin 5.5 V and 4.2 V at Vin 4.5 V (full load). - [Mornsun Fixed Input Application Guide 2021, sec. 2.2 b)](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] B0505S-1WR3 input range is 4.5-5.5 V; full-load output at nominal input is 4.77 V (Mornsun example). - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf); [Mornsun Application Guide](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [SNIP] MCP1702 (3.3 V <= VR < 5.0 V): dropout 525 mV typ, 725 mV max at IL = 250 mA; quiescent current 2.0 uA typ, 5 uA max. - [Microchip MCP1702 datasheet copy](https://www.pdp8online.com/mfm/board/datasheets/mcp1702.pdf)
- [DS] Mornsun advises 30-80 % load as the preferred operating region "or to choose the converters with lower power". - [Mornsun Application Guide FAQ 4.2](https://mornsun-power.com/index/support_category/download/vid/614.html)

### Inferences
- Preload arithmetic: 680 ohm || 680 ohm = 340 ohm. At the expected 5.29 V this draws 15.6 mA and dissipates 82 mW total (41 mW per resistor; at 5.6 V: 16.5 mA, 46 mW each), within a typical 0603 rating of 100 mW but at 40-46 % of it; with the 5 mA circuit load the total is about 20.6 mA, i.e. just at the 20 mA minimum of the B0505S-1WR3. Because the datasheet minimum is exactly 20 mA and the circuit load can be lower when the LED is off, slightly lower resistance (e.g. 2 x 560 ohm, about 19 mA from preload alone) would give margin; this is a refinement, not a necessity, since below-minimum operation only raises the voltage into an LDO that tolerates it.
- Dropout check at the worst case for this design (light load, so the module sits at the top of its load line): at VBUS = 4.4 V (12 % below nominal, and below the module's 4.5 V minimum), scaling 5.29 V by 1.2 %/% gives roughly 4.5 V at the LDO input; MCP1702 dropout at about 5 mA is a small fraction of the 525 mV/250 mA figure, so headroom is about 1 V. Even the Mornsun full-load, Vin = 4.5 V figure (4.2 V) leaves 0.9 V. Dropout is not a concern here; it would only become one near full load (200 mA) with low VBUS.
- A zener clamp buys nothing here: the LDO already tolerates the unclamped voltage, and a 5.6 V zener's soft knee would conduct poorly at 5.3-5.5 V.
- The alternative of putting the preload after the LDO (on the 3.3 V rail) would work electrically but moves dissipation into the LDO; placing it directly across the module output, as planned, is what the manufacturers describe.

### Gaps
- No manufacturer note was found that explicitly shows "unregulated SIP module + external LDO" as a recommended schematic, although Mornsun states its own regulated modules use a linear regulator internally. Recom's "DC/DC Book of Knowledge" was not retrieved.
- MCP1702 dropout at 5-20 mA load was not read from the datasheet curve; the number above is for 250 mA.

---

## 3. "Hot plug: unavailable" - meaning, failure modes, mitigations, USB bus-powered use

### Takeaway
Mornsun's "Hot plug: Unavailable" means the module must not be plugged into or pulled from a live supply because the resulting current and voltage spikes can be "several times" normal and may damage it; the datasheet absolute limit is 9 V for 1 s at the input. Plugging a USB cable is electrically a hot-plug event (cable inductance into ceramic capacitance can ring to nearly 2 x the step, i.e. up to about 10 V on 5 V), so input damping is the relevant mitigation; nevertheless B0505S-type modules are widely used on USB VBUS in commercial low-cost USB isolators.

### Cited Findings
- [DS] B0505S-1WR3: "Hot Plug: Unavailable"; "Surge Voltage (1sec. max.): -0.7 V min, 9 V max"; "Input Filter: Capacitance Filter". - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Mornsun FAQ 4.1: "'Hot-plug', simply refers to directly unplug or plug converters in the system without power-off. The converters is not allowed to hot-plug during operation in that it will produce several times or even more of large current and voltage spikes of the converters, affecting internal components and damaging the converters in worse circumstances. Therefore, the converters don't support hot-plug." - [Mornsun Fixed Input Application Guide 2021, FAQ 4.1](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Murata on abrupt input application: "Most low power DC-DC converters have relatively small input capacitors which do not take significant inrush surge energy. However some converters do take an inrush surge into their power components due to their conversion topology. These high inrush current converters can 'latch up' into a non-operational state if the input is applied very abruptly such as through a mechanical switch. A series inductor on the positive input line ... can alleviate both effects (inrush and latch-up), while also reducing EMI. Series resistance can also be added, but degrades efficiency and in the case of non-regulated converters, degrades output voltage accuracy." - [Murata DCAN-68 sec. 7 "Limiting inrush current"](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Murata on failure mode and fusing: "If over-stressed, a common failure mode of low power DC-DC converters is for their power transistors to go short circuit allowing a very high input current... In this case an input fuse is recommended." - [Murata DCAN-68, "Fusing"](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Murata: a shunt zener at the input (with series fuse) "can also give some protection against input voltage transients". - [Murata DCAN-68 sec. 9](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Mornsun start-up FAQ 4.3 (reason 2): for current-limited sources, "connect a small resistance or NTC at the input terminal of the converters to reduce the start current". - [Mornsun Application Guide FAQ 4.3](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [SNIP] Linear Technology AN88 (Goran Perica, 2001) "Ceramic Input Capacitors Can Cause Overvoltage Transients": hot-plugging a supply into low-ESR ceramic input capacitors through cable inductance produces spikes that "can easily be twice the amplitude of the input voltage step"; remedies are added damping - a series resistor, or a parallel higher-ESR aluminium electrolytic / tantalum / OS-CON capacitor (LT datasheets derived from it quote e.g. 1 ohm series, or an electrolytic whose ESR "eliminated the overshoot"), and checking the input waveform with a scope during hot-plug. - [LT AN88](https://www-cce.cldnet.analog.com/media/en/technical-documentation/application-notes/an88f.pdf); [ADI article "How NOT to Damage Your Switching Regulator Demo Board"](https://www.analog.com/en/resources/technical-articles/how-not-to-damage-your-switching-regulator-demo-board.html)
- [SNIP] TI (2025): cable inductance can make a hot-plugged converter input ring to nearly twice the DC value; an underdamped input without inrush control can damage the converter; fix is a damping network (series R + C). - [TI SSZTDA5](https://www.ti.com/document-viewer/lit/html/SSZTDA5/GUID-A708FC6E-38D2-4FCF-BEB3-0E9E75E1FCEC)
- [SNIP] A Mornsun troubleshooting table suggests a TVS in parallel at the module input against input over-voltage. - [Electronics For You / Mornsun, "Troubleshooting common DC-DC power start-up problems"](https://www.electronicsforu.com/special/troubleshooting-common-dc-dc-power-start-up-problems)
- [DS] Mornsun FAQ 4.4: do not use tantalum capacitors at input or output of these converters (surge breakdown risk); use "ceramic capacitors or aluminum electrolytic capacitors". - [Mornsun Application Guide FAQ 4.4](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [FORUM] Commercial use on USB power: an AliExpress ADuM3165-based USB isolator uses a Mornsun-type B0505S-2WR3 module fed from VBUS (identified by forum members). - [AAC forum thread](https://forum.allaboutcircuits.com/threads/usb-isolator-that-outputs-5-43-volts.207302/)

### Inferences
- The numbers line up uncomfortably: an undamped 5 V (or 5.25 V) step into a ceramic capacitor can ring toward 10-10.5 V, which exceeds the module's 9 V / 1 s surge rating. A ferrite bead + 4.7 uF ceramic is exactly the low-loss L + low-ESR C structure AN88 warns about, unless the bead is lossy at the ringing frequency (a few hundred kHz to low MHz for cable inductance of about 1 uH with 4.7 uF: f = 1/(2 pi sqrt(LC)) is about 73 kHz for 1 uH, where a ferrite bead is still mostly inductive, i.e. it adds little damping).
- Cheapest damping options consistent with the cited guidance: (a) a small series resistor in the +5 V feed (0.47-1 ohm; at the roughly 30-35 mA this design draws the drop is <35 mV); (b) a lossy bulk capacitor in parallel with the ceramic (aluminium electrolytic of about 10-47 uF with ESR of order 1 ohm, or a ceramic with a series resistor as an RC snubber); (c) a 5 V-standoff TVS / 5.6-6.2 V zener across the module input as a backstop. Tantalum is excluded by Mornsun's own advice.
- Mornsun's "hot plug" FAQ is worded for the generic case of plugging converters "in the system without power-off" (board/backplane hot-swap). A USB cable insertion is the same electrical event from the module's point of view, but with a soft, current-limited source and cable resistance (USB cables are typically a few hundred milliohm round trip, which already provides some damping). The widespread use of these modules in USB isolators shows the practice is common, not that it is within the datasheet.
- Unplugging (hot removal) under 20 mA load is benign: stored energy in a ferrite bead at tens of mA is negligible.

### Gaps
- No documented field-failure statistics or teardown reports of B0505S modules killed by USB hot-plug were found; the risk is inferred from the datasheet limit plus AN88 physics.
- The USB specification limits relevant here (maximum 10 uF downstream bulk capacitance at plug-in, VBUS 4.4-5.25 V at a low-power device) were not looked up in a primary source during this research; the 4.4-5.25 V figure is taken from the task brief.
- AN88 was seen via excerpts only; its exact measured overshoot table (values per capacitor type) was not extracted.

---

## 4. Inrush, start-up, reflected ripple, switching frequency, output ripple, LC filters, ferrite bead

### Takeaway
The B0505S-1WR3 switches at about 270 kHz, reflects about 15 mA of ripple current to its input and has 30 mVpp typ / 75 mVpp max output ripple; Mornsun's own Class B EMC circuit already places a 6.8 uH series inductor between two 4.7 uF capacitors at the input, so a series ferrite/inductor before the module is a manufacturer-sanctioned topology. The filter corner should sit around one tenth of the switching frequency and the LC must be damped (see section 3).

### Cited Findings
- [DS] B0505S-1WR3: switching frequency 270 kHz typ (100 % load, nominal input); reflected ripple current 15 mA typ; ripple & noise 30 mVpp typ, 75 mVpp max (20 MHz BW, 100 % load, "parallel cable" method); efficiency 78 % min / 82 % typ at full load; MTBF 3500 k hours (MIL-HDBK-217F, 25 C); case temperature rise 15 C typ. - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Mornsun recommended capacitors (Table 1): Vin 5 V: Cin 4.7 uF/16 V; Vout 3.3/5 V: Cout 10 uF/16 V. "Choosing suitable filter capacitor values is very important for a smooth operation of the modules, particularly to avoid start-up problems caused by capacitor values that are too high." - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Mornsun EMC Class B (CISPR32/EN55032 CE and RE) recommended circuit (Fig. 4/Table 2), 5 V input: C1/C2 = 4.7 uF/25 V, LDM = 6.8 uH (series differential-mode inductor at the input), C3 = Cout from Table 1, CY = 1 nF/4 kVDC between primary and secondary (e.g. Vishay HGZ102MBP, TDK CD45-E2GA102M-GKA); note: CY is for cases where EMI requirements are high. - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Mornsun filter design rule: LC filter corner fc = 1/(2 pi sqrt(LC)) "should be one of tenth of the converter's switching frequency"; output filter capacitance must not exceed the maximum capacitive load. - [Mornsun Application Guide sec. 3.6](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Mornsun: with these fixed-input unregulated converters use conventional ceramic capacitors, not tantalum, at the output: tantalum's low ESR "appears dummy output short when start-up, resulting in the input current impacts and damages the converter. Usually, inrush current of a 10uF tantalum capacitor has reached the limit of internal components." - [Mornsun Application Guide sec. 3.6 note 1](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Murata MEE1 (1 W SIP): start-up time for MEE1S0505 with 10 uF output capacitance and 2.2 us input rise time: 402 us; recommended output LC filter for 5 V outputs: L = 10 uH, C = 4.7 uF, bringing ripple to 5 mVpp max at rated load; ceramic capacitors recommended. - [Murata MEE1 datasheet](https://www.omo-ic.com/pdf/481731/MEE1S0315SC/P4-P6.html)
- [DS] Murata: series input inductor reduces inrush, latch-up risk and EMI (see section 3 quote); when choosing other LC values, mind the LC resonant frequency and the inductor's self-resonant frequency. - [Murata DCAN-68 sec. 7 and filtering section](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Recom RO series: internal operating frequency 50 kHz min / 100 kHz typ / 105 kHz max; output ripple and noise 100 mVp-p max (20 MHz BW); internal input filter: capacitor. - [Recom RO datasheet](https://recom-power.com/pdf/Econoline/RO.pdf)

### Inferences
- Mornsun's rule gives a target corner of about 27 kHz for the 270 kHz B0505S-1WR3; its own EMC circuit (6.8 uH with 4.7 uF) resonates at about 28 kHz - consistent. A typical 0603/0805 ferrite bead is only of order 1 uH or less at these frequencies, so with 4.7 uF its corner is >70 kHz: it does little for the 270 kHz fundamental but helps with the tens-of-MHz switching-edge noise. If conducted noise back onto USB matters, a real 4.7-10 uH inductor (as in Mornsun Fig. 4, with a capacitor on each side) is the documented solution.
- Resonance risk: bead/inductor + 4.7 uF ceramic is a high-Q tank excited by hot-plug (section 3) and potentially by the module's 15 mA reflected ripple if the resonance lands near 270 kHz (it would for L of about 74 nH with 4.7 uF - below typical bead inductance, so unlikely but layout-dependent). Damping with a series resistor or lossy parallel capacitor addresses both.
- Output side: 10 uF directly at the module plus an LDO gives far better than the 30-75 mVpp module ripple at the 3.3 V rail only to the extent of the LDO's PSRR at 270 kHz, which for a 2 uA-Iq LDO such as MCP1702 is poor; the 1 uF/10 uF ceramics do most of the work at that frequency. For a MAX3232/ADuM1201/LED load this is not critical.

### Gaps
- No inrush current figure (peak A, duration) is given in the B0505S-1WR3 datasheet or the Mornsun guide; no oscilloscope captures of B0505S start-up current were found.
- No Mornsun statement specifically about ferrite beads (as opposed to inductors) at the input was found.

---

## 5. Maximum capacitive load on the output; is 10 uF + 1 uF fine?

### Takeaway
Yes. The B0505S-1WR3 is rated for 2400 uF maximum capacitive load (tested over the input range at full load), and Mornsun's recommended output capacitor for 5 V output is exactly 10 uF; 10 uF + 1 uF ceramic is far inside the limit. The low limits (10-47 uF) apply to older or other-brand designs.

### Cited Findings
- [DS] B0505S-1WR3 capacitive load: 2400 uF max; note 3: "The maximum capacitive load offered were tested at input voltage range and full load." - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Mornsun FAQ 4.6: "R3 series products' capacitive load has been greatly improved, such as the B0505S-1WR3 capacitive load is up to 2400uF", and R3 parts can be tested with an electronic load in CC mode. - [Mornsun Application Guide FAQ 4.6](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Mornsun: too large capacitance or too low ESR "may cause the module to work unstable or bad start-up"; start-up failure reason 1 is capacitive load above the datasheet maximum. - [Mornsun Application Guide sec. 3.8 and FAQ 4.3](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Contrast, Murata MEE1 (1 W SIP): "will start into a capacitance of 47uF with an increased start time, however, the maximum recommended output capacitance is 10uF." - [Murata MEE1 datasheet](https://www.omo-ic.com/pdf/481731/MEE1S0315SC/P4-P6.html)
- [DS] Contrast, Recom RO: max capacitive load is defined as the capacitance "that will allow start up in under 1s without damage to the converter" at nominal input and full resistive load. - [Recom RO datasheet](https://recom-power.com/pdf/Econoline/RO.pdf); [SNIP] RO/E variant lists 2200 uF. - [Recom RO_E datasheet](https://recom-power.com/pdf/Econoline/RO_E.pdf)
- [DS] Murata: stated maximum output capacitance values are conservative, intended "for fast and reliable start-up across the operating temperature range". - [Murata DCAN-68 sec. 8](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)

### Inferences
- If a clone or a non-R3 B0505S-1W (or a Murata MEE1/CRE1) is substituted, 10 uF + 1 uF (plus the LDO output capacitor, which is behind the LDO and charged through it) is at or just above Murata's 10 uF recommendation but well below its 47 uF "will still start" figure - still acceptable.

### Gaps
- Capacitive-load limits of the specific clone brands (EVISUN, YLPTEC, Taisko) were not retrieved.

---

## 6. Isolation: 1500 VDC "functional" rating, working voltage, isolation capacitance, Y-capacitor

### Takeaway
The 1500 VDC figure is a 1-minute production/type test of barrier robustness, not a continuous working-voltage or safety (shock-protection) rating; unless a datasheet states basic/reinforced insulation at a system voltage it must be assumed functional only. For breaking a ground loop between a PC and a UPS serial port (near-zero continuous barrier voltage) this is the intended use; it must not be relied on for mains-referenced safety isolation. Barrier capacitance is about 20 pF; an optional 100 pF-1 nF Y-capacitor across the barrier reduces common-mode EMI but degrades transient isolation.

### Cited Findings
- [DS] B0505S-1WR3 isolation: input-output electric strength test 1500 VDC for 1 minute and 3000 VDC for 1 second, leakage current 1 mA max; insulation resistance 1000 Mohm min at 500 VDC; isolation capacitance 20 pF typ (100 kHz / 0.1 V). Datasheet shows UL62368-1 / EN62368-1 / BS EN62368-1 marks but states no insulation grade or working voltage. - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Mornsun: "Isolation voltage shown in datasheet is only valid for a one-minute quick test. Therefore, rated working voltage must refer to relevant standard if it's required longer operation at high withstand voltage." Table 2-1 (IEC950): isolation test voltage 1000 Vrms -> rated working voltage 130 Vrms; 1500 Vrms -> 230 Vrms; 3000 Vrms -> 1100 Vrms; 6000 Vrms -> 3050 Vrms. FAQ 4.5: "Isolation test voltage is not equal to insulation level of the entire system." - [Mornsun Application Guide sec. 2.2 g) and FAQ 4.5](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [DS] Murata definitions: BASIC = minimum protection against shock (one level of protection); REINFORCED/DOUBLE = two levels (BASIC + SUPPLEMENTARY); "Isolation that physically provides no guarantee of long term integrity is called 'FUNCTIONAL' or 'OPERATIONAL'." "A part with a production test voltage of 3kV may only have a functional level of safety isolation. The 'functional' 3kV test rating in this instance is a measure of how robust the barrier is against voltage transients causing converter damage and gives absolutely no guarantee of protection against electric shock. If no level of safety isolation is stated, it must be assumed that the isolation of the DC-DC converter is only functional." - [Murata DCAN-68, "Safety approval"](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Murata on continuous barrier voltage: "A common application is to simply break a ground connection with the isolation so ground currents do not circulate. Another is to provide a barrier to EMI in an isolated data interface. In both cases the continuous voltage across the barrier may be close to zero. If no safety rating is required for the barrier in the DC-DC converter, parts with a FUNCTIONAL safety rating can be used." And: "The reliability of the isolation barrier with high continuous voltages for devices with only functional isolation is not guaranteed ... For this reason FUNCTIONAL isolation devices are not recommended for this application." - [Murata DCAN-68, "Maximum continuous voltage barrier rating"](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Murata partial discharge: devices with only functional isolation "have low inception and extinction voltages even though their production hi-pot test voltage may be higher". - [Murata DCAN-68 sec. 6](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Recom RO-0505S: isolation 1 kVDC tested for 1 s (rated 500 VAC/60 Hz for 1 min); /H option 2 kVDC/1 s (1 kVAC/60 Hz 1 min); isolation resistance 10 Gohm min; isolation capacitance 20 pF min / 75 pF max; insulation grade "basic (IEC/EN60950-1)", "functional (IEC/EN60601-1)". - [Recom RO datasheet](https://recom-power.com/pdf/Econoline/RO.pdf)
- [DS] Murata: isolation capacitance of low-power isolated DC-DC converters ranges "from a few pF to hundreds pF"; leakage current formula IL = Vrms x 2 pi x f x C; example 2.5 pF (NXJ1S1205MC) at 115 VAC/60 Hz. - [Murata DCAN-68 sec. 5 and "Leakage current"](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)
- [DS] Y-capacitor guidance, Mornsun: CY "100-1000 pF" between input and output for common-mode suppression; B0505S-1WR3 Class B circuit uses CY = 1 nF/4 kVDC, flagged as needed when EMI requirements are high. - [Mornsun Application Guide sec. 3.6](https://mornsun-power.com/index/support_category/download/vid/614.html); [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Y-capacitor guidance, Murata: a capacitor C3 across the barrier "circulates [common-mode noise] locally", but "may need to be a safety rated component depending on the application and if fitted effectively increases the coupling capacitance of the converter, degrading its ability to isolate transients from one side of the converter to the other." - [Murata DCAN-68, common-mode filtering section](https://www.murata.com/-/media/webrenewal/products/power/appnote/dcan-68.ashx?la=en-us)

### Inferences
- Using Murata's formula with the B0505S-1WR3's 20 pF: 230 Vrms, 50 Hz across the barrier would pass 230 x 2 pi x 50 x 20e-12 = about 1.4 uA; a 1 nF Y-capacitor would raise this to about 72 uA. For 270 kHz common-mode switching noise the 20 pF is the path that injects noise into the isolated ground; the Y-capacitor gives that current a short local return, which is why Mornsun needs it for Class B radiated limits.
- For this design (USB host ground vs. UPS RS-232 ground, both normally near earth potential) the barrier's continuous stress is near zero, which is the use case Murata explicitly allows for functional isolation. A Y-capacitor is optional: fit a footprint (1 nF, rated at least as high as the barrier, e.g. 2 kV C0G/X7R or a Y-class part), leave unpopulated unless radiated emissions or RS-232 noise prove a problem; fitting it trades transient/ground-noise isolation for lower common-mode EMI. The overall board isolation is limited by the weakest of module, ADuM1201 and PCB creepage.
- The Mornsun IEC950 table is in Vrms; the B0505S-1WR3 rating is 1500 VDC (roughly equivalent to about 1060 Vrms peak-equivalent), which maps to the lowest row (order of 130 Vrms working voltage) - i.e. not a mains-safety barrier.

### Gaps
- Internal creepage/clearance distances inside the B0505S-1WR3 (potted SIP, transformer with enamelled wire) are not published in the datasheet; no teardown with measured internal spacing was found. The external pin 2-to-3 spacing on a SIP-4 with 2.54 mm pitch (pins 1, 2 then a gap to 3, 4) was not read from the mechanical drawing (image only).
- The exact insulation grade under the B0505S-1WR3's UL/EN 62368-1 certification is not stated in the datasheet text; the Mornsun product page displayed a notice that the product's UL certification "after May 1, 2024 is currently invalid" (https://www.mornsun-power.com/html/pdf/B0505S-1WR3.html), meaning unclear.

---

## 7. Genuine Mornsun R3 versus clones; pinout universality

### Takeaway
The SIP-4 pinout 1 = -Vin/GND, 2 = +Vin, 3 = -Vout/0V, 4 = +Vout is confirmed for Recom RO and described as "industry standard" by Mornsun; what differs between genuine R3 and older/cloned "B0505S-1W" parts is mainly short-circuit protection (R3: continuous, self-recovering; older 1W/R2-generation: about 1 s or none), capacitive-load capability (R3: 2400 uF) and no-load current. Clone datasheets were not retrievable, so their min-load and SCP behaviour are unverified.

### Cited Findings
- [DS] Recom RO SIP4 pinning: pin 1 -Vin, pin 2 +Vin, pin 3 -Vout, pin 4 +Vout; "industry standard pinout"; package 11.5 x 6.0 x 10.0 mm; pin pitch 2.54 mm. - [Recom RO datasheet](https://recom-power.com/pdf/Econoline/RO.pdf)
- [DS] Mornsun B05_S-1WR3: "Industry standard pin-out", "Compact SIP package", 11.60 x 6.00 x 10.16 mm; typical application figure labels terminals Vin, GND, +Vo, 0V. - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [DS] Genuine B0505S-1WR3: short-circuit protection "Continuous, self-recovery"; no-load input current 5 mA typ; capacitive load 2400 uF; ESD immunity IEC 61000-4-2 air +/-8 kV, contact +/-4 kV (criteria B); operating temperature -40 to +105 C. - [Mornsun B05_S-1WR3 datasheet](https://www.rcscomponents.kiev.ua/datasheets/B05_S-1WR3.pdf)
- [SNIP] Older Mornsun B_S-1W / B_D-1W series datasheet: short-circuit protection duration 1 s, "supply voltage must be discontinued at the end of short circuit duration"; "the minimum output load could not be less than 10% of full load". - [B_S-1W & B_D-1W series datasheet copy](https://datasheet.eeworld.com.cn/view/61578741.html)
- [SNIP] Electrodragon's page for the older Mornsun B0505S-1W states the module "is available without a continuous short circuit protection (SCP) feature". - [Electrodragon B-S-1W notes](https://w2.electrodragon.com/Chip-dat/morsun-dat/B-S-1W-dat/B-S-1W-dat.md)
- [DS] Recom RO: standard part short-circuit protection is 1 second; continuous SCP only with suffix "/P". - [Recom RO datasheet](https://recom-power.com/pdf/Econoline/RO.pdf)
- [SNIP] Distributor listings: Taisko B0505S-1W (LCSC C500271) listed with short-circuit protection; Taisko B0505S-1WR2 (LCSC C382171) described as having output short-circuit protection with auto-recovery and "international standard pinout"; other same-number brands on LCSC/JLCPCB include JETEKPS B0505S-1WR2, HENIPER B0505S-1WR, YLPTEC B0505S-2W, DEXU B0505S-3WR2. - [JLCPCB Taisko B0505S-1W](https://jlcpcb.com/partdetail/Taisko-B0505S1W/C500271); [LCSC Taisko B0505S-1WR2](https://www.lcsc.com/product-detail/C382171.html); [LCSC JETEKPS B0505S-1WR2](https://www.lcsc.com/product-detail/C5378000.html)
- [SNIP] A buying guide notes that marketplace listings mix genuine Mornsun parts and clones under the same number and advises testing each module under real load. - [microcontrollerslab buying guide](https://microcontrollerslab.com/best-isolated-dc-dc-converter-modules-b0505s-b1212s-b1205s-more-buying-guide/)

### Inferences
- The footprint is safe across brands (Recom, Mornsun and the Murata 1 W SIP families share the 1/2 input, 3/4 output arrangement - Murata's pin table was not retrieved in this session, see Gaps), so a clone drops in mechanically; the electrical differences that matter to this design are (a) SCP - a clone without continuous SCP can be destroyed by a sustained short on the isolated rail, (b) capacitive-load limit, (c) light-load voltage rise, which may be larger than the genuine R3's. The LDO-plus-preload architecture tolerates (c); the small 11 uF output capacitance tolerates (b).
- Because the design relies on "R3" properties only for SCP, buying from an authorised distributor (or LCSC part explicitly branded MORNSUN) is the simple control.

### Gaps
- No datasheets for EVISUN, YLPTEC or unbranded B0505S-1W parts were opened; no clone-versus-genuine teardown was found. Their min-load, SCP and isolation claims are unverified.
- Murata CRE1S0505SC / MEE1S0505SC and XP Power IE0505S pin tables were not retrieved; pin compatibility with those is stated by convention ("industry standard"), not verified here.

---

## 8. Alternatives that avoid the minimum-load problem

### Takeaway
Regulated SIP modules (Mornsun IB/IF series), transformer-driver ICs (TI SN6505A/B + small transformer + LDO) and chip-scale isolated power (ADI ADuM5020/isoPower, TI ISOW78xx) all remove the preload requirement, but for a 5 mA load the unregulated module + preload + LDO remains the cheapest and simplest; the chip-scale options have the worst EMI and the transformer-driver option the best but needs more parts.

### Cited Findings
- [DS] Mornsun selection guidance: regulated fixed-input series IB, IE, IF (unregulated stage with internal "linear regulator or zener diode") for loads "sensitive to power accuracy and ripple & noise" (sensors, precision op-amps, ADC/DAC) and for +/-5 % input; unregulated A/B/E/F/G/H for +/-10 % input and tolerant loads such as RS-485/CAN transceivers. - [Mornsun Application Guide sec. 1.1](https://mornsun-power.com/index/support_category/download/vid/614.html)
- [SNIP] Mornsun IB_LS-1WR3 (regulated 1 W SIP) lists output voltage accuracy +/-3 %. - [Mornsun IB_LS-1WR3 datasheet](https://www.mornsun-power.com/public/uploads/pdf/IB_LS-1WR3.pdf)
- [SNIP] Naming caution: Mornsun F0505S-1WR3 is NOT a regulated part - it is a fixed-input, unregulated 5 V single-output 1 W module (higher-isolation family) with the same 200/20 mA max/min output current. The regulated families are IB/IE/IF. - [Mornsun F_S-1WR3G datasheet](https://www.mornsun-power.com/public/uploads/pdf/F_S-1WR3G.pdf); [datasheets.com F0505S-1WR3](https://www.datasheets.com/mornsun/f0505s1wr3)
- [SNIP] TI SN6505A / SN6505B push-pull transformer driver: 2.25-5.5 V input, two 1 A power MOSFET switches, 1.7 A current limit, soft-start to limit inrush into large load capacitors, slew-rate control and spread-spectrum clocking for low EMI, UVLO, thermal shutdown, optional external clock, SOT23-6; SN6505A runs at 160 kHz (lower emissions), SN6505B at 420 kHz (smaller transformer, higher efficiency). - [TI SN6505B product page](https://www.ti.com/product/SN6505B); [TI SN6505 datasheet SLLSEP9I](https://www.ti.com/document-viewer/lit/html/SLLSEP9I/GUID-46FB8413-0856-4FAB-9E30-98DF939FDEF3)
- [SNIP] ADI ADuM5020: 500 mW regulated isolated DC-DC (isoPower) claimed "well below CISPR22/EN55022 Class B limits when at full load on a 2-layer PCB with ferrites". - [ADI ADuM5020 product page](https://www.analog.com/en/products/ADuM5020.html)
- [SNIP] TI on chip-scale isolated power (ISOW7841): integrating the transformer on-chip minimises its size and turns, and "for the same power transfer, this increases the switching frequency, which results in higher emissions"; TI claims ISOW7841 passes CISPR Class B with careful design where an unnamed competitor fails, and that 3.3 V input emits far less than 5 V input. (Vendor-published comparison.) - [TI SSZT972](https://ti.com/lit/pdf/sszt972)

Summary table (pros/cons; rows marked * rely partly on inference, see below):

| Option | Min-load issue | Regulation | EMI | Parts / effort | Notes |
|---|---|---|---|---|---|
| B0505S-1WR3 + preload + LDO (current design) | Solved by 340 ohm preload (about 80 mW wasted) | LDO-regulated 3.3 V | 270 kHz, 20 pF barrier; Class B with 6.8 uH + CY per Mornsun | Fewest | Hot-plug caveat applies |
| Mornsun IB05xxS/LS-1WR3 regulated SIP | Regulated internally (linear) | +/-3 % | Similar to B series* | Drop-in style* | Internal linear regulator: lower efficiency*; min load not confirmed |
| SN6505A/B + transformer + rectifier + LDO | None inherent to driver; soft-start limits inrush | Needs LDO | Best documented (slew control, spread spectrum) | Most parts; transformer selection | Addresses hot-plug inrush via soft-start |
| ADuM5020 / isoPower | None (regulated) | Regulated | High-frequency radiated emissions; needs ferrites/layout care | Single chip | 500 mW |
| TI ISOW78xx | None (regulated) | Regulated | Same class of issue; TI claims Class B achievable | Single chip incl. data isolators | Could replace ADuM1201 + module |

### Inferences
- (*) Rows marked with an asterisk combine the cited facts with general engineering judgement; efficiency and EMI of the IB series versus B series were not compared from datasheets.
- For a 5 mA load, a smaller unregulated module (0.25 W class, e.g. Recom RM series, where 10 % load is only 5 mA at 5 V) would meet the minimum load with the circuit's own draw and no preload - consistent with Mornsun's advice "to choose the converters with lower power" - but availability/price of 0.25 W SIP parts versus the ubiquitous B0505S was not checked.
- An ISOW78xx-type device would also remove the "hot plug unavailable" datasheet conflict, since it is an IC with soft-start rather than a free-running Royer stage, at the cost of the worst EMI profile of the options.

### Gaps
- No prices or stock were checked for any alternative.
- Minimum-load specification of the regulated Mornsun IB05xx-1WR3 parts was not confirmed; whether an "IB0505S-1WR3" in the exact SIP-4 footprint exists was not confirmed (found: IB_LS-1WR3, IB_XT-1WR3, IF_S-1WR3, IE_KS-1WR3 families).
- No SN6505 radiated-emission measurements, efficiency figures, or independent three-way EMI comparison (transformer driver vs isoPower vs ISOW) were found; ADuM6000 and XP Power IE series data were not retrieved.
- Recom "DC/DC Book of Knowledge", XP Power and CUI technical articles, and EEVblog / electronics.stackexchange threads with B0505S measurements were searched for but nothing specific was found or opened.
