# Isolated RS-232 interface (ADuM1201 + MAX3232 + TVS/series-R): design verification fact sheet

Reading notes for the report writer:

- "Read directly" = I extracted the PDF text and read the table/paragraph myself. Sources read directly: TI MAX3232 datasheet SLLS410O (June 2021), TI technical article SSZT891 (Nov 2017), ADI ADuM1200/ADuM1201 datasheet Rev. K (distributor mirror), TI Digital Isolator Design Guide SLLA284G (Sept 2023).
- "Search snippet" = the figure came from a search-engine extract of the named page; I could not open the page itself. Treat as probably right but unconfirmed.
- analog.com (Maxim MAX3232 / MAX3232E datasheets, ADuM120x Rev. L, AN-1109, AN-0971, APP 651), ftdichip.com (FT231X datasheet, AN_184) and ez.analog.com all timed out or returned 403. Everything that depends on those documents is listed under Gaps, not asserted.
- Items under "Inferences" are my reasoning or general engineering practice, not datasheet facts.
- Citation format: each finding ends with "Source:" followed by the link.

## 1. MAX3232 (TI and Maxim/ADI): capacitors, levels, ratings, unused pins, ESD

### Takeaway
Four 100 nF pump capacitors plus 100 nF bypass is exactly the TI-specified configuration for 3.3 V +/-0.3 V, the V+ capacitor may return to either VCC or GND, and the unused driver input must be tied to a valid logic level while the unused receiver input can be left open. One thing to check on the BOM: the TI MAX3232 has +/-15 kV HBM on the RS-232 pins without any "E" suffix, but for the Maxim part "MAX3232ESE" the "E" is (to my knowledge, unverified this session) the temperature grade, not the ESD-enhanced family (that would be MAX3232EESE).

### Cited Findings
All from TI MAX3232 datasheet SLLS410O, January 2000, revised June 2021 (Rev. O), read directly, unless noted.

- Capacitors (Table 9-1): VCC = 3.3 V +/-0.3 V: C1 = 0.1 uF, C2/C3/C4 = 0.1 uF. VCC = 5 V +/-0.5 V: C1 = 0.047 uF, C2-C4 = 0.33 uF. VCC = 3 V to 5.5 V: C1 = 0.1 uF, C2-C4 = 0.47 uF. Bypass capacitor shown as 0.1 uF. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Figure 9-1 note: "C3 can be connected to VCC or GND." Nonpolarized ceramic capacitors are acceptable. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Driver output swing, RL = 3 kohm to GND: VOH min 5 V, typ 5.4 V; VOL min -5 V, typ -5.4 V. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Driver logic: DIN low gives DOUT high (positive); DIN high gives DOUT low (negative) (Table 8-1). Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Driver short-circuit output current: +/-35 mA typ, +/-60 mA max (VO = 0 V). "Outputs are protected against shorts to ground." Not more than one output should be shorted at a time. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Driver output resistance with VCC, V+, V- = 0 V (unpowered), VO = +/-2 V: 300 ohm min, 10 Mohm typ. "When MAX3232 is unpowered, it can be safely connected to an active remote RS232 device." Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Absolute maximum ratings: VCC -0.3 to 6 V; V+ -0.3 to 7 V; V- +0.3 to -7 V; V+ minus V- 13 V; driver input -0.3 to 6 V; receiver input -25 to +25 V; driver output -13.2 to +13.2 V; receiver output -0.3 to VCC + 0.3 V. (The table columns were scrambled in text extraction; I mapped values to rows. The +/-13.2 V driver-output figure is independently confirmed by TI SSZT891.) Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf); [TI SSZT891](https://www.ti.com/lit/SSZT891)
- Recommended operating: receiver input -25 to +25 V; driver input 0 to 5.5 V (accepts 5 V logic at 3.3 V supply); VIH 2 V at VCC = 3.3 V (2.4 V at 5 V); VIL 0.8 V. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Receiver thresholds at VCC = 3.3 V: VIT+ typ 1.5 V, max 2.4 V; VIT- min 0.6 V, typ 1.2 V; hysteresis typ 0.3 V. Input resistance 3 / 5 / 7 kohm (min/typ/max) for VI = +/-3 V to +/-25 V. "Each RIN input includes an internal standard RS232 load." The application figure draws 5 kohm from each RIN to GND. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Receiver logic: RIN low gives ROUT high; RIN high gives ROUT low; RIN open (disconnected, or connected driver off) gives ROUT high. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Receiver output: VOH min VCC - 0.6 V at -1 mA; VOL max 0.4 V at 1.6 mA. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Unused driver inputs: "Both DIN inputs must be valid high or low" (8.3.2) and "All DIN, FORCEOFF and FORCEON inputs must be connected to valid low or high logic levels" (9.2.2). Driver input leakage +/-0.01 uA typ, +/-1 uA max, i.e. no internal pull resistor. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Maxim wording (search snippet of a 1999-era Maxim MAX3222/MAX3232 datasheet copy, page itself returned 403): transmitter inputs do not have pull-up resistors; connect unused inputs to GND or VCC. Source: [datasheetq copy of Maxim datasheet](https://datasheetq.com/pdf-html/142430-1999/MaximIC/7page/MAX3232CSE.html)
- Supply current, no load, VCC 3.3 V to 5 V: 0.3 mA typ, 1 mA max. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Speed: 150 kbit/s min, 250 kbit/s typ (RL 3 kohm, CL 1000 pF); slew rate 6 to 30 V/us; propagation delays 300 ns typ. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- ESD (TI, non-E part): HBM 15 000 V on RIN, DOUT and GND pins; HBM 3000 V on all other pins; CDM 1000 V. No IEC 61000-4-2 figure appears in the SLLS410O ESD table. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- TI lists the MAX3232E (SLLS664E, June 2021) as a separate device; TI's RS-232 product pages advertise parts with IEC 61000-4-2 support including +/-15 kV air-gap and +/-15 kV HBM (search snippet; exact MAX3232E contact-discharge figure not read). Source: [TI MAX3232E datasheet](https://www.ti.com/lit/gpn/MAX3232E)
- Clones/counterfeits: a hobbyist reported fake "MAX3232" boards that worked for weeks, then failed drawing high current and overheating; he guessed (not measured) that the die lacks good ESD/latch-up protection. A decap teardown found the fake die is a different, smaller design. Source: [heypete blog](https://blog.heypete.com/?p=64); [Hackaday](https://hackaday.com/2016/09/12/decapsulation-reveals-fake-chips)

### Inferences
- Design choice confirmed: 4 x 100 nF + 100 nF bypass at 3.3 V matches TI Table 9-1 exactly. Either return for C3 is allowed by TI.
- Pump capacitor voltage rating: V+ and V- abs max are 7 V, and the outputs regulate near +/-5.4 V, so 16 V X7R (or 25 V) 0603 parts leave ample margin for DC-bias capacitance loss. (Reasoning, not a datasheet statement.)
- Unused channel: tie DIN2 (pin 10) directly to GND or VCC (VCC parks DOUT2 at the negative/mark level); leave DOUT2 (pin 7) open. Leave RIN2 (pin 8) open: its internal 5 kohm load holds it at 0 V and ROUT2 (pin 9) sits high; leave ROUT2 open. Grounding RIN2 is also harmless.
- Logic-level compatibility at 3.3 V is fine: MAX3232 ROUT VOH min 2.7 V vs ADuM1201 VIH 0.7 x VDD = 2.31 V; ADuM1201 VOH (VDD - 0.1 V at 20 uA) vs MAX3232 VIH 2.0 V.
- Loaded supply current: one driver at about 5.4 V into a 3 to 7 kohm load sources 0.8 to 1.8 mA, roughly doubled at VCC by the voltage doubler, so budget a few mA on the isolated rail, not 0.3 mA.
- Part-number caution (from my background knowledge of Maxim ordering codes, NOT verified this session): in "MAX3232ESE" the E is the -40 to +85 C grade and SE the 16-pin narrow SOIC; the +/-15 kV ESD family is "MAX3232E", ordered as MAX3232EESE. A TI-made MAX3232 (e.g. MAX3232ID/IDR) has 15 kV HBM regardless. Check which manufacturer's part is on the BOM.

### Gaps
- Maxim/ADI MAX3222-MAX3241 datasheet (19-0273) and MAX3222E-MAX3246E datasheet could not be fetched: Maxim capacitor table, Maxim abs max (I expect T_OUT +/-13.2 V and R_IN +/-25 V as on TI, unconfirmed), Maxim supply current, Maxim statement on C3 return, and the Maxim E-version ESD numbers (HBM / IEC contact / IEC air) are unverified.
- No datasheet for HGSEMI, UMW or other Chinese MAX3232 equivalents was found; their RS-232-pin ESD rating is unknown. I found no source for a specific figure such as 2 kV.
- TI MAX3232E IEC 61000-4-2 contact/air values not read directly.

## 2. TVS selection and series resistance on the RS-232 lines

### Takeaway
SMAJ7.0CA on the driver output and SMAJ15CA on the receiver input are both consistent with TI's own selection rule (standoff above the operating voltage, clamp at or below the IC absolute maximum): 12.0 V clamp vs +/-13.2 V driver rating, 24.4 V clamp vs +/-25 V receiver rating. The 7 V part will conduct if that line is ever driven by a foreign RS-232 driver above about 7.8 to 8.6 V, which is a mis-wiring fault and is current-limited by the far-end driver.

### Cited Findings
- TI selection rule: choose VWM (standoff) larger than the transceiver's operating region; make sure the clamping voltage VC does not exceed the IC absolute maximum. Source: [TI SSZT891](https://www.ti.com/lit/SSZT891)
- TI's worked example for the MAX3232 driver (operating +/-5.4 V, abs max +/-13.2 V) is the Bourns SMBJ8.0CA: 8 V working voltage, 13.6 V max clamping voltage. (Note TI's own example clamps 0.4 V above the 13.2 V rating.) Source: [TI SSZT891](https://www.ti.com/lit/SSZT891)
- SMAJ7.0CA (Littelfuse table, search snippet): VR 7.0 V; VBR 7.78 V min, 8.60 V max at IT = 10 mA; VC 12.0 V max at IPP 33.3 A; IR 200 uA max at VR; 400 W (10/1000 us). Source: [Littelfuse SMAJ table copy hosted on TI E2E](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/138/SMAJ33A_5F00_ds.pdf); [Farnell listing](https://it.farnell.com/en-IT/littelfuse/smaj7-0ca/tvs-diode-400w-7v-bidir-do-214ac/dp/2762827)
- SMAJ7.0CA leakage conflict: JLCPCB lists 200 uA, datasheets.com says 1 uA; 200 uA matches the Littelfuse table. Source: [JLCPCB C1973005](https://jlcpcb.com/partdetail/C1973005); contradicted by [datasheets.com](https://www.datasheets.com/littelfuse/smaj7.0ca)
- SMAJ15CA (distributor listings, search snippet): VBR 16.7 V min; VC 24.4 V max at IPP 16.4 A; IR 1 uA max; 400 W (10/1000 us). Source: [LCSC C223985](https://www.lcsc.com/product-detail/C223985.html); [RS listing](https://uk.rs-online.com/web/p/tvs-diodes/7645530)
- RS-232 standard limits (National Semiconductor AN-216, search snippet): driver open-circuit voltage up to 25 V, driver short-circuit current limit 100 mA, maximum receiver input voltage +/-25 V; receiver load 3 to 7 kohm; circuit capacitance limit 2500 pF. Source: [National AN-216](https://bitsavers.mirrorservice.org/components/national/_appNotes/AN-0216.pdf); [Wikipedia RS-232](https://www.wikipedia.com/wiki/RS232)
- Littelfuse states RS-232 signals can swing -12 V to +12 V and that IEC 61000-4-2 is the most appropriate standard for the port. Source: [Littelfuse serial port page](https://littelfuse.com/technical-resources_old/application-designs/circuits/serial-port.aspx)

### Inferences
- Driver line (SMAJ7.0CA): standoff 7.0 V vs 5.4 V typical swing gives 1.6 V margin; worst-case clamp 12.0 V is 1.2 V under the 13.2 V rating, better than TI's SMBJ8.0CA example. Appropriate. At 5.4 V the leakage is well under the 200 uA limit specified at 7 V and is negligible against a driver that can source tens of mA.
- Fault case on the driver line: if a +/-12 V driver is connected to this pin (wrong cable), the TVS conducts above 7.78 to 8.60 V and carries the far driver's short-circuit current (TI part 35 to 60 mA; standard allows up to 100 mA), i.e. roughly 0.3 to 0.9 W continuously in the diode. Without the TVS a +/-12 V contention is inside the +/-13.2 V rating, but +/-15 V or the 25 V open-circuit limit is not, so the TVS helps there. SMAJ steady-state power rating was not verified (see Gaps). In the intended wiring this pin faces the UPS receiver, so the case does not arise.
- Receiver line (SMAJ15CA): 15 V standoff covers the +/-15 V loaded maximum; breakdown starts at 16.7 V min; clamp 24.4 V is under the 25 V rating. A source idling above 15 V open-circuit is pulled down by the MAX3232's 3 to 7 kohm input load, so the pin normally sits below standoff; if it still exceeds 16.7 V the TVS draws current limited by the source driver. There is no standard SMAJ value that is both higher in standoff and still clamps under 25 V, so SMAJ15CA is the natural choice. Leakage 1 uA is irrelevant.
- 100 ohm in series with the driver: with a 3 kohm load the divider loses 3.2 % (5.0 V min becomes 4.84 V, 5.4 V typ becomes 5.23 V); with 7 kohm 1.4 %. Strictly the 5 V minimum at the interface point is missed by 0.16 V at worst case, but any receiver with standard +/-3 V thresholds has over 1.8 V margin. RC with the full 2500 pF allowed load is 0.25 us against a 417 us bit at 2400 baud. Fine.
- 100 ohm in series with the receiver: against the 3 to 7 kohm input it attenuates 1.4 to 3.2 %, irrelevant next to thresholds of 0.6 to 2.4 V.
- Topology connector, then TVS to ground, then series resistor, then IC is the usual arrangement: the TVS takes the bulk current and the resistor limits the residual current into the IC's internal clamps. I did not retrieve a vendor application note that states this for RS-232 with values (see Gaps), so treat as common practice.
- Capacitance of SMAJ-class TVS (hundreds of pF to low nF, unverified) is acceptable at 2400 baud with a 1 to 3 m cable; it counts toward the 2500 pF load budget but timing margin is enormous.

### Gaps
- Official Littelfuse SMAJ datasheet not opened: SMAJ15CA max VBR, junction capacitance of both parts, steady-state power rating, and the note on doubled leakage for low-voltage bidirectional types are unconfirmed.
- No TI/Maxim/Littelfuse/Semtech/Bourns application note giving series-resistor values or placement for RS-232 port protection was retrieved. Maxim APP 651 "ESD Protection for I/O Ports" exists but could not be fetched.
- Actual APC UPS serial output voltage (idle and open-circuit) was not researched here.
- Surge rating of a 0603 100 ohm resistor during a TVS clamp event was not checked.

## 3. Is external TVS needed with a +/-15 kV part; relevant surge threats

### Takeaway
With a genuine TI MAX3232 (15 kV HBM on RIN/DOUT) the TVS diodes are optional insurance rather than a necessity for a 1 to 3 m indoor cable; they become worthwhile if the fitted part is a non-E Maxim device or a clone of unknown ESD robustness. I could not retrieve a primary source quantifying HBM versus IEC 61000-4-2 or the cable-length applicability of EFT/surge tests.

### Cited Findings
- TI MAX3232: 15 kV HBM on RIN, DOUT, GND; 3 kV HBM other pins; 1 kV CDM. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- Maxim/ADI APP 651 describes IEC 61000-4-2 as the more stringent test for ICs with I/O pins than HBM and covers RS-232 ports specifically (search snippet; document not read). Source: [ADI ESD Protection for I/O Ports](https://www.analog.com/en/technical-articles/esd-protection-for-io-ports.html)
- Littelfuse identifies IEC 61000-4-2 (ESD) as the applicable standard for an RS-232 port. Source: [Littelfuse serial port page](https://littelfuse.com/technical-resources_old/application-designs/circuits/serial-port.aspx)
- Fake MAX3232 parts have failed in the field with high current draw and overheating. Source: [heypete blog](https://blog.heypete.com/?p=64)

### Inferences
- HBM 15 kV does not equal IEC 61000-4-2 15 kV: the IEC gun delivers a much higher peak current for the same voltage. A part with only an HBM rating may still survive system-level ESD, but that is not guaranteed by the datasheet.
- For a short cable between a UPS and a PC in the same room the realistic threat is ESD when plugging the RJ45 (IEC 61000-4-2). Fast transients (IEC 61000-4-4) couple capacitively from mains wiring and are handled by the same TVS. Lightning-type surge (IEC 61000-4-5) is normally a concern for long or outdoor lines, not a 1 to 3 m lead. (General EMC practice, not sourced this session.)
- The 400 W SMAJ parts are larger than needed for ESD alone; they are fine, and small ESD-rated arrays would also do. Keeping them is the conservative choice.

### Gaps
- No primary source read for: HBM (100 pF / 1.5 kohm) vs IEC 61000-4-2 (150 pF / 330 ohm) network values and peak currents; cable-length thresholds for EFT and surge testing in product EMC standards.

## 4. ADuM1201: pinout, currents, isolation, known issues, alternatives

### Takeaway
ADuM1201ARZ suits the job: one channel each way, 2.7 to 5.5 V per side, under 1 mA per side at 3 V and low data rates, and its output defaults high when the input side is unpowered, which gives a mark (negative) level on the RS-232 line. Its inputs have no pull resistors and its output is indeterminate while its own side is unpowered, so the power-up interval is the thing to guard.

### Cited Findings
All from ADuM1200/ADuM1201 datasheet Rev. K, read directly from a distributor mirror, unless noted. A Rev. L exists on analog.com (search snippet) but was not readable.

- ADuM1201 pinout: 1 VDD1, 2 VOA (output), 3 VIB (input), 4 GND1, 5 GND2, 6 VOB (output), 7 VIA (input), 8 VDD2. So side 1 has one output (pin 2) and one input (pin 3); side 2 has one input (pin 7) and one output (pin 6). ADuM1200: pins 2 and 3 are both inputs (VIA, VIB), pins 7 and 6 both outputs (VOA, VOB). Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Supply range 2.7 V to 5.5 V either side (non-automotive grades); maximum input rise/fall time 1.0 ms. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Truth table (ADuM1201): VDD1 unpowered, VDD2 powered: VOA indeterminate, VOB high. VDD1 powered, VDD2 unpowered: VOA high, VOB indeterminate. Outputs return to the input state within 1 us of power restoration. (Table text was partly scrambled in extraction; this reading matches the ADuM1200 rows, where both outputs go high with VDD1 unpowered.) Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- DC correctness: transitions send about 1 ns pulses across the transformer; with no input transition for more than about 1 us, refresh pulses are sent; if the decoder gets no pulses for more than about 5 us the input side is assumed unpowered and the output is forced to the default state by a watchdog. Refresh rate at 3 V: 1.1 Mbps typ. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Supply current, 3 V operation (2.7 to 3.6 V): per-channel quiescent input 0.26 mA typ / 0.35 mA max, output 0.11 mA typ / 0.20 mA max. ADuM1201 total, DC to 2 Mbps: IDD1 0.4 mA typ / 0.8 mA max, IDD2 0.4 mA typ / 0.8 mA max. Dynamic adders at 3 V: 0.10 mA/Mbps input, 0.03 mA/Mbps output, applying only above half the refresh rate. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- A grade (ADuM1201AR): max data rate 1 Mbps, min pulse width 1000 ns, propagation delay 50 to 150 ns at 3 V. Input thresholds 0.7 x VDD (high) and 0.3 x VDD (low); output high VDD - 0.1 V at 20 uA. Input current +/-10 uA max (no pull-up or pull-down). Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Decoupling: bypassing "strongly recommended" at both supply pins; value between 0.01 uF and 0.1 uF; total lead length between capacitor ends and the supply pin not over 20 mm. Datasheet refers to AN-1109 for layout. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Isolation: 2500 V rms for 1 minute (UL 1577; each part proof-tested at 3000 V rms for 1 s); minimum external clearance 4.90 mm; minimum external creepage 4.01 mm; internal gap 0.017 mm min; CTI > 400, material group II; input-to-output capacitance 1.0 pF; resistance 10^12 ohm. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Working voltage: CSA basic insulation 400 V rms (566 V peak); VDE V 0884-10 reinforced 560 V peak; 50-year lifetime limit for bipolar AC 565 V peak; functional insulation up to 1131 V peak. Common-mode transient immunity 25 kV/us min, abs max 100 kV/us. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Magnetic immunity: 3 V operation is the most susceptible mode; at 1 MHz the allowable field is 0.2 kgauss, equivalent to 0.5 kA at 5 mm from the part. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- Emissions: the 1 ns iCoupler pulses have peak currents up to 70 mA and can radiate if layout is neglected; 100 nF bypass is described as adequate for the AC current (search snippet of AN-1109). Source: [ADI AN-1109](https://www.analog.com/en/resources/app-notes/an-1109.html)
- Known behaviour reports (search snippets, threads not opened): a user reported a small output glitch on ADuM1200/1201 when the output side is already powered and the input-side supply is ramping up or down; ADI also hosts an FAQ titled "Why do outputs of ADuM1200 oscillate when the input side of the IC suddenly loses power". Source: [EngineerZone thread](https://ez.analog.com/interface-isolation/f/q-a/108563/adum1200-1201-glitch-on-power-up-down/321659); [EngineerZone FAQ](https://ez.analog.com/interface-isolation/w/documents/33701/why-do-outputs-of-adum1200-oscillate-when-the-input-side-of-the-ic-suddenly-loses-power)
- Low-default sibling: ADuM1210 outputs default low when input power is off (search snippet). Source: [ADI ADuM1210 datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/adum1210.pdf)
- Alternative ISO7721 (TI): default output high without suffix F, low with suffix F, on input power or signal loss; outputs undetermined while supplies are between 1.7 V and 2.25 V (search snippet of the TI datasheet). Source: [TI ISO7720/ISO7721 SLLSEP3](https://www.ti.com/lit/pdf/SLLSEP3)

### Inferences
- Channel assignment for this design: FT231X TXD into pin 3 (VIB), out on pin 6 (VOB) to MAX3232 DIN; MAX3232 ROUT into pin 7 (VIA), out on pin 2 (VOA) to FT231X RXD, with side 1 on the USB side. Mirror-image use (side 2 on USB) is equally valid. Verify the schematic symbol against this pin list, since ADuM1200 and ADuM1201 share a footprint but not directions.
- Default-high helps: with the USB side dead and the isolated side alive, MAX3232 DIN is held high and the line rests at mark. If the isolated rail is derived from USB power, both sides rise together and the relevant state is "VDD2 unpowered, output indeterminate", where the default-high feature does not help.
- 2400 baud (bit period 417 us) is far below the 1 Mbps A-grade limit; current draw stays at the quiescent figure (about 0.4 mA per side typ at 3 V, slightly more at 3.3 V).
- 100 nF on each side satisfies the 0.01 to 0.1 uF requirement; place each within a few mm of pins 1/4 and 8/5.
- The 2500 V rms rating and 4 mm creepage give functional/basic isolation suitable for breaking a ground loop between SELV circuits; it should not be relied on as reinforced mains insulation at 230 V in a hobby layout.

### Gaps
- pi121U31 (2Pai Semi), CA-IS3721 (Chipanalog) and Si8621 default states, supply currents and ratings: no data retrieved. Only ISO7721 was confirmed, and only from a search snippet.
- ADI EngineerZone answers on the power-up glitch (size, duration, ADI's recommended fix) could not be opened.
- Rev. L changes to the ADuM120x datasheet not checked.

## 5. Idle levels, polarity and spurious characters at power-up

### Takeaway
Confirmed from the TI function table: a high (idle) UART level at DIN produces a negative DOUT, so the line to the UPS rests at mark (about -5.4 V), and an open or undriven receiver input reads back as idle high. The exposure to a spurious start bit is the interval where the isolator input or MAX3232 DIN is not a defined high: FT231X in reset (pins reportedly tri-stated) and supply ramp-up on the isolated side.

### Cited Findings
- DIN high gives DOUT low; DIN low gives DOUT high (Table 8-1). VOL typ -5.4 V into 3 kohm. Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- RIN open gives ROUT high (Table 8-2), "Open = input disconnected or connected driver off". Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- ADuM1201: output on the powered side goes high when the opposite (input) side is unpowered; the output of an unpowered side is indeterminate; the watchdog acts after about 5 us without pulses; outputs follow inputs within 1 us of power restoration. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- ADuM1201 inputs draw at most +/-10 uA, i.e. they have no internal pull resistor. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- MAX3232 driver inputs must be at a valid level; they have no pull resistor (leakage 1 uA max). Source: [TI SLLS410O](https://www.ti.com/lit/ds/symlink/max3232.pdf)
- FT231X (search snippet of the datasheet, not read directly): UART I/O pins are tri-stated while the chip is in reset; an MTP memory option makes TXD and other UART outputs pull low gently during USB suspend. FTDI application note AN_184 (v3.3 2020, v3.5 2025) tabulates reset/suspend/active pin states for FT231X. Source: [FTDI AN_184](https://www.ftdichip.com/old2020/support/Documents/AppNotes/AN_184%20FTDI%20Device%20Input%20Output%20Pin%20States.pdf); [FT231X datasheet copy](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)

### Inferences
- A floating ADuM1201 input (FT231X TXD tri-stated in reset) is an undefined logic level. If it reads low for longer than roughly half a bit time (208 us at 2400 baud), the MAX3232 drives the line positive (space) and the UPS UART may see a start bit and frame a garbage character. A pull-up of 10 k to 47 kohm from FT231X TXD / ADuM1201 pin 3 to the USB-side 3.3 V removes this. Any internal weak pull-up in the FT231X would help but was not confirmed.
- A second pull-up (10 k to 100 kohm) from MAX3232 DIN1 to the isolated 3.3 V keeps DIN high while the isolator output is indeterminate during the isolated rail ramp. It costs at most 0.33 mA when the line is driven low and does not disturb normal operation (ADuM output drives 4 mA).
- Do not enable the FT231X "pull down in suspend" MTP option for TXD: a low TXD in suspend is a continuous space (break) on the RS-232 line whenever the isolated side stays powered.
- During MAX3232 charge-pump start-up the output magnitude is below valid RS-232 levels for a short time; with DIN held high the output only moves negative, which is the mark direction and cannot create a start bit.
- Microsecond-scale glitches from the isolator (refresh/watchdog scale 1 to 5 us) are far shorter than a 417 us bit and are further slowed by the MAX3232 slew limit (30 V/us max) and line capacitance; a conventional UART that samples mid-bit would reject them. This depends on the UPS's receiver, which is unknown.
- On the receive path, an unplugged or unpowered UPS gives ROUT high, so the PC sees idle, not a break.

### Gaps
- FT231X TXD state before enumeration, in suspend with default MTP settings, and the internal pull-up value could not be read from the FT231X datasheet or AN_184 (403).
- No measurement or vendor statement found on MAX3232 driver output behaviour during VCC ramp.
- Which APC single-character commands act immediately versus require a repeated or delayed sequence was outside what I could source here; it determines how serious one garbage byte is.
- No source found describing how commercial isolated UPS cables suppress power-up bytes.

## 6. PCB layout for the isolated interface

### Takeaway
Keep every layer clear of copper under the isolator body and across the gap, place the 100 nF bypass capacitors tight to the supply pins, and treat the 4.0 mm package creepage as the figure the board should not undercut. A bridging Y capacitor is an EMI measure that ADI suggests for 2-layer boards with emissions problems; for a 2400-baud link it is optional and I found no source that requires it.

### Cited Findings
- "On all layers keep the space under the isolator free from traces, vias, and pads to maintain maximum creepage distance." Source: [TI SLLA284G Digital Isolator Design Guide](https://www.ti.com/lit/pdf/slla284)
- Board slots: for a groove wider than 1 mm, existing creepage plus groove width plus twice the groove depth must meet the required creepage. Source: [TI SLLA284G](https://www.ti.com/lit/pdf/slla284)
- Bypass: place 0.1 uF or 0.01 uF capacitors at the device with the supply side connected directly to the supply pin; use two vias per capacitor terminal to planes where planes exist. Source: [TI SLLA284G](https://www.ti.com/lit/pdf/slla284)
- ADuM1201 package limits: creepage 4.01 mm min, clearance 4.90 mm min, CTI > 400 (material group II); bypass 0.01 to 0.1 uF within 20 mm total lead length. Source: [ADuM1200/1201 Rev. K](https://www.hestore.hu/prod_getfile.php?id=23458)
- AN-1109 (search snippet): two emission mechanisms are edge emissions and input-to-output dipole emissions; a safety stitching capacitor can be used to reduce emissions on a 2-layer board; more layers improve the effectiveness of the recommendations. Source: [ADI AN-1109](https://www.analog.com/en/resources/app-notes/an-1109.html)
- AN-0971 (isoPower parts, search snippet): cross-barrier stitching capacitance from overlapping inner planes was among measures giving more than 25 dB reduction in peak emissions. This note targets isolators with integrated DC-DC converters, not plain ADuM120x. Source: [ADI AN-0971](https://www.analog.com/en/resources/app-notes/an-0971.html)
- A capacitor across the barrier (Y capacitor) or interleaved planes gives common-mode return current a short low-impedance path (search snippet). Source: [Silicon Labs EMI in isolated systems](https://pages.silabs.com/rs/634-SLU-379/images/Solve_EMI_Problems_in_Isolated_Automotive_Systems-Silicon_Labs.pdf)
- PCB grooves can extend creepage for a given package (search snippet). Source: [Skyworks AN583](https://www.skyworksinc.com/-/media/SkyWorks/SL/documents/public/application-notes/AN583.pdf)

### Inferences
- With a narrow-body SOIC-8 the pad-to-pad gap is about 4 mm; keep the same 4 mm (or more) between all USB-side and isolated-side copper everywhere on the board, including under any isolated DC-DC module, ground pours, the RJ45 shield and mounting hardware. Pull back both ground pours on every layer.
- Y capacitor: omit by default at this data rate. If an isolated DC-DC converter is on the board and conducted/radiated noise turns out to be a problem, a footprint for a safety-rated 1 to 2.2 nF Y capacitor (left unpopulated) is a cheap hedge. Fitting it couples mains-frequency common-mode current and ESD energy across the barrier, which partly defeats the ground-loop isolation.
- ESD to the isolated side: an isolated island has no DC return, so a discharge raises the whole island until something breaks over; the isolator is only proof-tested to 3000 V rms. A high-value, high-voltage bleed resistor (megohm range) and/or a PCB spark gap across the barrier at a place of the designer's choosing is a commonly used remedy. I found no primary source for values, so treat as opinion.
- TVS return path: connect both TVS diodes to isolated ground with short, wide copper right at the RJ45, ahead of the 100 ohm resistors, so surge current does not flow past the MAX3232.

### Gaps
- AN-1109 and AN-0971 PDFs could not be opened: no numbers for stitching capacitance, edge-guard via spacing or keep-out dimensions.
- No authoritative source retrieved on when a barrier-bridging resistor or spark gap should be fitted or omitted.
- Creepage requirement for this product (which depends on the working voltage and pollution degree the designer assumes) was not derived from a safety standard.
