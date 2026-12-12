# USB front end for a bus-powered FT231XS (isolated UPS serial adapter)

Source access note. Manufacturer sites (ftdichip.com, st.com, silabs.com) refused automated fetches, so the primary documents were read as full text from mirrors or Wayback Machine copies of the official URLs:

- **DS_FT231X**: FTDI datasheet FT_000565, **Version 1.4**, read from the SparkFun-hosted copy: [DS_FT231X v1.4](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf). Official location: https://ftdichip.com/wp-content/uploads/2020/08/DS_FT231X.pdf. Newer revisions may exist and were not checked.
- **AN_146**: FTDI FT_000292, **Version 1.1 (2013-11-01)**, Wayback copy of the official URL: [AN_146](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **TN_162**: FTDI FT_001219, Version 1.0: [TN_162](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/TN_162-Bus-Powered-with-Power-Switching-Configuration.pdf)
- **USB 2.0 specification** (Revision 2.0, April 2000), PJRC-hosted copy: [USB 2.0 spec](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **ST USBLC6-2 datasheet** DS4260 **Rev 7 (December 2021)**: [USBLC6-2](https://web.archive.org/web/2023/https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
- **CP2102N datasheet Rev 1.5**: [CP2102N](https://web.archive.org/web/2023/https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)

Figures in these PDFs were read through text extraction only. Component values in figures are reliable; exact net connectivity inside figures (for example whether a pin is drawn unconnected) is not, and is flagged where it matters.

Tags used below: **[SPEC]** = USB-IF requirement, **[VENDOR]** = datasheet or vendor application note, **[PRACTICE]** = common practice without a normative source. Each finding ends with "Source:" and its link.

---

## 1. FT231X bus-powered reference circuit, pins, limits and EEPROM defaults

### Takeaway
The design's VCC (4.7 uF + 100 nF), 3V3OUT (100 nF), 27 ohm and 47 pF choices match FTDI's Figure 6.1, and the 27 ohm resistors are required for the X-series (it has no internal series termination). Two things differ from FTDI's circuit: there is no 10 nF on the connector side of the ferrite, and FTDI's example beads are about 33 to 40 ohm, not 470 ohm. The default EEPROM declares 90 mA bus-powered with a unique factory serial, which suits a 50 to 60 mA board with no reprogramming.

### Cited Findings
- **[VENDOR] Figure 6.1 "Bus Powered Configuration" component values**: ferrite bead in series with VBUS, 10 nF from VBUS to GND at the connector, 27R in series with each of USBDM and USBDP, 47 pF from each data line to GND, 100 nF + 4.7 uF on VCC, 100 nF on 3V3OUT (which also feeds VCCIO). Source: [DS_FT231X v1.4, section 6.1, Figure 6.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] 27 ohm series resistors are required on the X-series**: "27 ohm / 1% for FT2xxB, FT2xxX, FT2232D, FT12x, FT31xD and VNC2 (series termination required for these families)"; "0 ohm for FT2xxR and FT313H". So the FT232R has internal termination and the FT231X does not. Source: [AN_146 v1.1, section 2.3](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR] 47 pF capacitors**: "47pF / NPO/C0G dielectric for USB 2.0 Full-speed products (FT2xxB, FT2xxR, FT2xxX, ...)". They are for edge-rate control. "the capacitance of any ESD suppressor must also be included in these values", and too much capacitance "may cause the USB transceiver to increase the drive strength, effectively defeating the intent". Source: [AN_146 v1.1, section 2.3](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR] The only internal USB resistor is the 1.5 k pull-up on USBDP**, powered from the 3V3OUT regulator. Source: [DS_FT231X v1.4, section 4.2 "+3.3V LDO Regulator"](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Ferrite bead**: "A ferrite bead is connected in series with the USB power supply to reduce EMI noise from the FT231X and associated circuitry being radiated down the USB cable to the USB host. The value of the Ferrite Bead depends on the total current drawn by the application." Example part: Laird MI0805K400R-10. Source: [DS_FT231X v1.4, section 6.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] 3V3OUT**: "requires an external decoupling capacitor"; its main purpose is the USB transceiver and reset generator, but "it can be used to supply external circuitry requiring a +3.3V nominal supply with a maximum current of 50mA". Pin table: "3V3 output at 50mA. May be used to power VCCIO." Source: [DS_FT231X v1.4, section 4.2 and Table 3.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Supply ranges**: VCC 2.97 V min, 5 V typ, 5.5 V max (Table 5.3; section 4.1 text says +3.3 V to +5.25 V). VCCIO 1.62 V to 3.63 V. If VCC is 3.3 V, 3V3OUT becomes an input and must be driven. Source: [DS_FT231X v1.4, section 5.3 and Table 3.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Supply current**: 8 mA typical operating (8.4 mA max), 125 uA typical in USB suspend. Source: [DS_FT231X v1.4, section 5.3](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] RESET#**: "The integrated Reset Generator Cell provides a reliable power-on reset ... The RESET# input pin allows an external device to reset the FT231X. RESET# can be tied to VCCIO." Source: [DS_FT231X v1.4, section 4.2 "RESET Generator"](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] SSOP-20 pin numbers**: 3V3OUT 13, RESET# 14, VCC 15, VCCIO 3, USBDM 12, USBDP 11, GND 6 and 16, TXD 20, RXD 4, RTS# 2, CTS# 9, DTR# 1, DSR# 7, DCD# 8, RI# 5, CBUS0 18, CBUS1 17, CBUS2 10, CBUS3 19. Source: [DS_FT231X v1.4, section 3.2](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Default MTP (EEPROM) values, Table 8.1**: VID 0403h, PID 6015h; Serial Number Enabled = Yes, "A unique serial number is generated and programmed into the MTP memory during device final test"; Manufacturer "FTDI"; Product Description "FT231X USB UART"; **Max Bus Power Current 90 mA**; Power Source Bus Powered; USB Version 0200; **Remote Wake Up Enabled** ("Taking RI# low will wake up the USB host controller from suspend in approximately 20 ms"); **Pull down I/O Pins in USB Suspend = Disabled**; drive strength 4 mA, slow slew; Load VCP Driver enabled; **CBUS0 = TXDEN, CBUS1 = RXLED#, CBUS2 = TXLED#, CBUS3 = SLEEP#**. Source: [DS_FT231X v1.4, section 8.1, Table 8.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Feature list**: "Device supplied pre-programmed with unique USB serial number." Source: [DS_FT231X v1.4, page 1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Datasheet internal conflict on defaults**: section 7.2 (RS485 example) states "CBUS2 = TXDEN and CBUS3 = PWREN# are the default device configurations", which contradicts Table 8.1 and the pin tables (CBUS0 TXDEN, CBUS3 SLEEP#). Source: [DS_FT231X v1.4, section 7.2](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf); contradicted by [the same document, Table 8.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Power descriptor rule**: "The power descriptors in the internal MTP memory of the FT231X should be programmed to match the current drawn by the device." Source: [DS_FT231X v1.4, section 6.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)

### Inferences
- 27 ohm + 47 pF: keep both. With the genuine ST USBLC6-2 (3.5 pF max to GND) each line carries about 50 pF, which is in line with FTDI's 47 pF guidance. Use C0G/NP0 for the 47 pF parts, as AN_146 specifies.
- The default 90 mA declaration covers a 50 to 60 mA load, so the board is a low-power (one unit load) device and FT_PROG is not needed for the power descriptor. If measured draw approaches 90 mA, reprogram it.
- 3V3OUT loading of 1 to 2 mA (ADuM1201 side 1) plus VCCIO is far inside the 50 mA limit.
- RESET#: the datasheet text read here says only that RESET# "can be tied to VCCIO". Tying pin 14 to VCCIO costs nothing and removes any dependence on an internal pull-up that this research could not confirm.
- Remote wake-up is enabled by default and RI# is the wake input. RI# is an input with an internal pull-up (see section 8), so leaving it open should not cause spurious wake events.
- Because Table 8.1 and section 7.2 disagree, read the actual CBUS configuration with FT_PROG on the first assembled board before relying on CBUS3 = SLEEP#.

### Gaps
- Whether RESET# has an internal pull-up and may be left open: not found in the extracted text of DS_FT231X v1.4. Figure 6.1 shows a RESET# pin but its connection could not be determined from text extraction.
- The impedance of FTDI's example beads (MI0805K400R-10, BK0603HS330-T) was not checked against their own datasheets; the "about 33 to 40 ohm at 100 MHz" figure is read from the part-number coding only.
- FT_PROG documentation (AN_124) was not consulted.

---

## 2. Can a CBUS pin gate the DC-DC in suspend? (PWREN# / SLEEP#)

### Takeaway
Yes. SLEEP# is already the factory default on CBUS3 (SSOP pin 19) and goes low in suspend. PWREN# is available on any CBUS pin but only after reprogramming with FT_PROG. FTDI's own P-FET circuit does not switch off fully with 3.3 V I/O, per TN_162, so the X-series needs a level-shifted gate drive or a different switch topology.

### Cited Findings
- **[VENDOR] CBUS options (Table 3.7)**, each available on CBUS0 to CBUS3: TRI-STATE, DRIVE 1, DRIVE 0, TXDEN, PWREN#, TXLED#, RXLED#, TX&RXLED#, SLEEP#, CLK24/12/6 MHz, GPIO, BCD Charger, BCD Charger#, BitBang_WR#, BitBang_RD#, VBUS_Sense, Time Stamp, Keep_Awake#. Source: [DS_FT231X v1.4, Table 3.7](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] PWREN#**: "Output is low after the device has been configured by USB, then high during USB suspend mode. This output can be used to control power to external logic P-Channel logic level MOSFET switch. Enable the interface pull-down option when using the PWREN# in this way." Source: [DS_FT231X v1.4, Table 3.7](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] SLEEP#**: "Goes low during USB suspend mode. Typically used to power down an external TTL to RS232 level converter IC in USB to RS232 converter designs." Default on CBUS3: "Logic 0 when the device is in suspend." Source: [DS_FT231X v1.4, Table 3.7 and Table 8.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] FTDI's power-switching circuit (Figure 6.3)**: P-channel MOSFET (IRLML6402 or equivalent) in the 5 V feed to external logic, gate driven from PWREN#, with "a 'soft start' circuit consisting of a 1k series resistor and a 0.1 uF capacitor ... Without the soft start circuit it is possible that the transient power surge, caused when the MOSFET switches on, will reset the FT231X or the USB host/hub controller." Stated slew is about 12.5 V/ms, 0 to 5 V in about 400 us. Alternative: a power switch IC with built-in soft start (Micrel MIC2025-2BM). PWREN# should be pulled up through 10 k. Source: [DS_FT231X v1.4, section 6.3](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Notes for switched designs**: set the "Pull-down on Suspend" option; the switched logic needs its own reset; "PWREN# gets its VCC from VCCIO". Source: [DS_FT231X v1.4, section 6.3 notes i to v](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] Known flaw in that circuit for 3.3 V I/O parts**: "The configuration below, as shown in the FT-X Series ICs datasheets, results in the MOSFET not completely turning off in USB suspend mode, since the device operates at 3.3V IO. ... Since the MOSFET source voltage is 5V and the gate voltage is only 3.3V, the gate of the MOSFET will be at -1.7V relative to the source. This exceeds the threshold voltage of the IRLML6402". FTDI's workaround is a non-inverting buffer or OR gate powered from VBUS (for example NC7ST32) between PWREN# and the gate. Source: [TN_162 v1.0, sections 3.2 and 4.1](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/TN_162-Bus-Powered-with-Power-Switching-Configuration.pdf)
- **[VENDOR] AN_146's soft-start variant (Figure 2.4)**: IRLML6402 with 100 k gate pull-up to VBUS, 100 nF, and 4.7 k to PWREN#. Source: [AN_146 v1.1, section 2.4.2, Figure 2.4](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)

### Inferences
- The simplest fix for the suspend overdraw is a load switch between the +5 V rail and the B0505S input, controlled from a CBUS pin. With a 3.3 V control signal, options that avoid the TN_162 problem are: (a) a load-switch IC with a logic-level active-high enable and controlled slew, driven directly by the default SLEEP# on CBUS3; (b) an N-channel FET or NPN driven by SLEEP# that pulls down the gate of a high-side P-FET whose gate is pulled up to 5 V, with an RC on the gate for soft start; (c) PWREN# through a VBUS-powered buffer as in TN_162.
- PWREN# is the better signal in principle because it is defined as staying high (load off) until the device is configured, which keeps the DC-DC's start-up surge out of the plug-in event. The pre-enumeration state of SLEEP# is not stated in the datasheet. PWREN# requires one FT_PROG session per board; SLEEP# works with factory defaults.
- A slew-limited switch also solves the bulk-capacitance question in section 3, because the 4.7 uF at the DC-DC input and the module's internal capacitance move behind the soft start.
- If a switch is added, the isolated side loses power in suspend, so the idle state of the isolated UART output during that time should be checked by whoever reviews the ADuM1201 side.

### Gaps
- State of SLEEP# between power-up and USB configuration is not documented in DS_FT231X v1.4.
- No commercial FTDI-based isolated adapter schematic was examined, so how such products handle suspend is not established here. AN_146 section 2.2.4 only points to FTDI AN_143 for peripheral-side isolation and names the ADuM4160 for USB-side isolation.

---

## 3. USB 2.0 power rules: bulk capacitance, inrush, 100 mA, suspend

### Takeaway
The design is at or over the 10 uF limit on VBUS-visible capacitance (4.7 uF + 4.7 uF + 0.1 uF plus the DC-DC module's internal input capacitance and its start-up surge), and its 8 to 30 mA suspend draw exceeds the suspend limit by a wide margin. Both are spec violations that a soft-started load switch on the DC-DC input would correct; the 50 to 60 mA operating draw is within the 100 mA unconfigured limit.

### Cited Findings
- **[SPEC] Unit load**: "A unit load is defined to be 100 mA. The number of unit loads a device can draw is an absolute maximum, not an average over time." A low-power function draws up to one unit load. Source: [USB 2.0 spec, sections 7.2.1 and 7.2.1.3](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[SPEC] Inrush and maximum capacitance**: "The maximum droop in the hub VBUS is 330 mV ... The maximum load (CRPB) that can be placed at the downstream end of a cable is 10 uF in parallel with 44 ohm. The 10 uF capacitance represents any bypass capacitor directly connected across the VBUS lines in the function plus any capacitive effects visible through the regulator in the device. The 44 ohm resistance represents one unit load of current drawn by the device during connect." Source: [USB 2.0 spec, section 7.2.4.1](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[SPEC] More capacitance requires limiting**: "If more bypass capacitance is required in the device, then the device must incorporate some form of VBUS surge current limiting, such that it matches the characteristics of the above load." Source: [USB 2.0 spec, section 7.2.4.1](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[SPEC] Why**: uncontrolled inrush "might pull the VBUS on the hub below its minimum operating level"; a further motive is "to minimize contact arcing, thereby prolonging connector contact life". Hub ports must carry at least 120 uF of low-ESR bypass. Source: [USB 2.0 spec, section 7.2.4.1](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[SPEC] Minimum capacitance**: "there must be some minimum capacitance on the device end of the cable to ensure that the inductive flyback on the open end of the cable does not cause the voltage on the device end to reverse polarity. A minimum of 1.0 uF is recommended for bypass across VBUS." (worded as a recommendation). Source: [USB 2.0 spec, section 7.2.4.2](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[SPEC] Suspend, original text**: low-power devices, or high-power devices operating at low power, "are limited to 500 uA of suspend current"; averaging is allowed over at most 1.0 second (TSUSAVG1). Source: [USB 2.0 spec, section 7.2.3](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[SPEC, second-hand] Suspend Current ECN**: the USB-IF "Suspend Current Limit Changes" ECN raised the limit to 2.5 mA for all devices, still averaged over 1 second. This was confirmed only through a search summary of the ECN, not by reading it. Source: [Suspend Current ECN (copy)](https://www.scribd.com/document/709990728/Suspend-Current-ECN)
- **[VENDOR] FTDI's statement of the rules**: "On plug-in to USB, the device should draw no more current than 100mA. In USB Suspend mode the device should draw no more than 2.5mA. ... No device can draw more than 500mA from the USB bus." Also: "A requirement of USB bus powered applications, is when in USB suspend mode, the application draws a total current of less than 2.5mA. This requirement includes external logic." Source: [DS_FT231X v1.4, sections 6.1 and 6.3](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR] AN_146 version of the suspend rule**: "a peripheral can draw up to 2.5mA if it is configured for remote wake capability. If the peripheral does not have remote wake capability, it can draw no more than 500uA". This is the older, pre-ECN reading; the FT231X default has remote wake enabled either way. Source: [AN_146 v1.1, section 2.4.1](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR] How designers comply**: "the USB 2.0 specification requires VBUS inrush current limiting equivalent to 10uF capacitance in parallel with a 44 ohm load" at initial plug-in, on high-power enable and on resume. "Larger bulk capacitance may be used, provided power is applied with a soft-start method so that the inrush specification is not exceeded. The FTDI FT-series ICs provide a Power Enable (PWREN#) signal to facilitate switching of a P-channel FET." Source: [AN_146 v1.1, section 2.4.2](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR] Local protection**: "Although most upstream USB host and hub ports provide some form of over-current protection, it may be desirable to provide local protection as well" (standard or resettable fuse). Source: [AN_146 v1.1, section 2.4.3](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)

### Inferences
- Capacitance budget: 4.7 uF + 0.1 uF (FT231X) + 4.7 uF (DC-DC input) = 9.5 uF nominal before the B0505S-1WR3's internal input capacitor, the USBLC6 and any 10 nF. The spec's wording includes "capacitive effects visible through the regulator", so the DC-DC's own start-up current (charging its output capacitor and the isolated-side decoupling through the transformer) also counts. The design should be treated as exceeding the 10 uF equivalent unless the module's datasheet shows otherwise. The ferrite bead does not change this: it is in series but has only 0.2 ohm DC resistance and no meaningful impedance at the millisecond timescale of bulk charging.
- Nominal ceramic values overstate real capacitance under 5 V DC bias, which works in the design's favour for inrush but should not be relied on for compliance.
- Lowest-effort corrections, in order: (1) put the DC-DC and its 4.7 uF behind a soft-started switch (section 2), leaving about 4.8 uF directly on VBUS; or (2) without a switch, reduce the DC-DC input capacitor so the direct total stays clearly under 10 uF, accepting that suspend current remains non-compliant.
- Suspend: 8 to 30 mA is 3 to 12 times the 2.5 mA limit and 16 to 60 times the original 500 uA limit. This is a compliance failure, not a functional one: nothing in the sources read says a host measures suspend current.
- Practical consequences of exceeding (reasoned, not sourced): a PC host port typically has only an over-current trip well above these levels, so the device will keep working; the cost is battery drain on a suspended laptop and a failed USB-IF test. For a UPS monitoring adapter on an always-on host that never suspends the port, suspend may never occur.

### Gaps
- No authoritative source was found on whether hosts or hubs enforce the suspend limit in practice. The only material found was forum opinion, which is not reported as fact.
- The Suspend Current ECN itself was not read directly (the copy retrieved was a Git LFS pointer, and the Scribd copy was seen only as a search summary).
- B0505S-1WR3 internal input capacitance, start-up inrush and no-load input current were not researched here (out of scope for this note; the module datasheet should be checked by the power-side reviewer).
- How commercial FTDI-based isolated adapters handle inrush and suspend: no schematics or teardown sources were examined.

---

## 4. Ferrite bead in VBUS: help or hurt?

### Takeaway
FTDI recommends a VBUS ferrite bead for bus-powered peripherals and places a 10 nF capacitor on the connector side of it, both close to the connector. The design's bead is acceptable on current and DC resistance but is roughly ten times the impedance of FTDI's example parts, and the design lacks the 10 nF on the raw-VBUS side.

### Cited Findings
- **[VENDOR]** "The USB specification prohibits the use of ferrite beads on the USB DP and DM data signals. It does, however, recommend them on the USB power signal (VBUS). It's common to add bulk and decoupling capacitors as shown in Figure 2.5". Figure 2.5 values: bead BK0603HS330-T between USB_VBUS and 5V0; 10 nF on the connector side; 100 nF and 4.7 uF on the 5V0 side. "The 10nF capacitor and ferrite bead should be placed as close to the USB connector as possible." Source: [AN_146 v1.1, section 2.4.4, Figure 2.5](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR]** Purpose of the bead is "to reduce EMI noise from the FT231X and associated circuitry being radiated down the USB cable to the USB host"; its value "depends on the total current drawn by the application". Source: [DS_FT231X v1.4, section 6.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[SPEC]** On data lines: "Use of ferrite beads on the D+ or D- lines of full-speed devices is discouraged." Source: [USB 2.0 spec, section 7.1.6.2](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[VENDOR]** FTDI's suggested bead is the Taiyo Yuden BK0603HS330-T; the datasheet's example is Laird MI0805K400R-10. Source: [AN_146 v1.1, Appendix A](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)

### Inferences
- The bead helps here more than in a plain FT231X design, because the B0505S is an unregulated switching converter whose input ripple would otherwise go straight up the cable. Keeping it is consistent with FTDI's guidance.
- BLM18PG471SN1D at 60 mA: about 12 mV drop across 0.2 ohm and well inside the 1 A rating, so it is electrically adequate.
- Add a 10 nF capacitor from raw VBUS to ground at the connector (FTDI Figures 6.1 and 2.5). In this design it also gives the USBLC6-2 pin 5 a local high-frequency return (see section 5).
- A bead followed by nearly 10 uF of low-ESR ceramic forms a lightly damped LC that can overshoot on hot-plug; a ferrite's loss is concentrated at high frequency and gives little damping at the LC resonance, which for sub-microhenry bead inductance and several microfarads falls in the tens to low hundreds of kilohertz. This is a reasoned risk, not a sourced one. A soft-started load switch for the DC-DC branch reduces the capacitance directly behind the bead to about 4.8 uF, and the FT231X VCC tolerates up to 5.5 V operating.

### Gaps
- AN_146's claim that the USB specification "recommends" a VBUS ferrite could not be located in the USB 2.0 specification text (searching found ferrites mentioned only for data lines). Treat it as FTDI's wording, not a spec requirement.
- No source was retrieved that quantifies hot-plug ringing with ceramic input capacitors behind a bead. Linear Technology's application note on ceramic input capacitor overvoltage transients is the usual reference but was not fetched or verified in this pass.
- Impedance curves of the 470 ohm bead under DC bias were not checked.

---

## 5. USBLC6-2SC6: pinout, wiring, capacitance, placement

### Takeaway
The stated pinout and flow-through wiring are correct for the genuine ST part, and connecting pin 5 to raw VBUS at the connector (ahead of the ferrite) matches ST's application diagram. Two points to act on: ST's layout figure shows a 100 nF capacitor at the VBUS pin, and several parts sold under the name "USBLC6-2SC6" are third-party devices with different electrical characteristics.

### Cited Findings
- **[VENDOR] Pinout (SOT23-6L, top view)**: 1 = I/O1, 2 = GND, 3 = I/O2, 4 = I/O2, 5 = VBUS, 6 = I/O1. Source: [ST USBLC6-2 DS4260 Rev 7, page 1 functional diagram](https://web.archive.org/web/2023/https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
- **[VENDOR] Capacitance**: I/O to GND 2.5 pF typ, 3.5 pF max (VR = 1.65 V); matching tolerance I/O to GND 0.015 pF; I/O to I/O 1.2 pF typ, 1.7 pF max. Source: [ST USBLC6-2 DS4260 Rev 7, Table 2](https://web.archive.org/web/2023/https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
- **[VENDOR] Other ratings**: leakage 10 nA typ, 150 nA max at 5.25 V; breakdown VBUS to GND 6 V min; clamping 12 V at 1 A and 17 V at 5 A (8/20 us), any I/O to GND; IEC 61000-4-2 level 4, 15 kV air and 8 kV contact. Features list: "Protects VBUS". Stated compatibility with USB 1.1 low and full speed and USB 2.0 high speed. Source: [ST USBLC6-2 DS4260 Rev 7, page 1 and Tables 1 and 2](https://web.archive.org/web/2023/https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
- **[VENDOR] Pin 5 connection**: the USB port application diagram shows the device's VBUS pin on the connector's VBUS line with D+ and D- passing through the device between connector and transceiver; the PCB layout figure shows D+in/D+out and D-in/D-out passing through, GND and VBUS pins, and "CBUS = 100nF". Source: [ST USBLC6-2 DS4260 Rev 7, Figure 13 and Figure 17](https://web.archive.org/web/2023/https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
- **[VENDOR] Layout rule**: "with the rail to rail topology, the track from data lines to I/O pins, from VCC to VBUS pin and from GND plane to GND pin must be as short as possible to avoid overvoltages due to parasitic phenomena". ST's worked example: 10 mm x 0.5 mm tracks are about 6 nH each and add about 144 V each to the clamp voltage during an 8 kV contact discharge (24 A/ns). Source: [ST USBLC6-2 DS4260 Rev 7, sections 2.2 and 2.3, Figures 5 and 6](https://web.archive.org/web/2023/https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
- **[VENDOR] Placement**: "A good precaution to take is to put the protection device as close as possible to the disturbance source (generally the connector)." Source: [ST USBLC6-2 DS4260 Rev 7, section 2.3 note](https://web.archive.org/web/2023/https://www.st.com/resource/en/datasheet/usblc6-2.pdf)
- **[VENDOR] FTDI agrees**: "Transient suppressor devices should be placed as the first board-level device next to any external connection point (i.e. USB connector)." FTDI ICs themselves are tested to only 2.5 to 3 kV ESD. No stubs or "T"s on DP/DM when adding protection. Source: [AN_146 v1.1, sections 2.1 and 2.2.1](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR] Same-name parts from other makers differ**: a UMW-branded "USBLC6-2SC6" datasheet lists about 0.8 pF typ I/O to GND, 30 kV ESD and a 10 to 15 V clamp, and its outline page is labelled SOD323; an Akyga-branded "USBLC6-2SC6" lists leakage up to 5 uA, clamp up to 22 V at 3 A and 0.5 pF typ. Neither matches ST's table. Sources: [UMW USBLC6-2SC6 (DigiKey-hosted)](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5338/USBLC6-2SC6.pdf); [Akyga USBLC6-2SC6 (TME-hosted)](https://www.tme.com/Document/9a146a3a6b05eb3badc7bd43fbd2b058/usblc6-2sc6.pdf)
- LCSC lists both the ST part (C7519) and a Slkor part under the same name. Sources: [LCSC C7519, ST USBLC6-2SC6](https://www.lcsc.com/product-detail/C7519.html); [LCSC Slkor USBLC6-2SC6](https://www.lcsc.com/product-detail/C48971164.html)

### Inferences
- Flow-through wiring is right: connector D+ into pin 1 and out of pin 6 (or the reverse), connector D- into pin 3 and out of pin 4, with no branch stub. Pins 1/6 and 3/4 are the same node inside the package (ST's PSpice model shows each line passing through the device), so the PCB trace should be broken and routed through the pads, not teed off.
- Order along each data line: connector, USBLC6-2, 27 ohm, 47 pF, FT231X. The series resistor after the clamp also limits residual surge current into the FT231X.
- Pin 5 on raw VBUS before the ferrite is correct. Putting it after the bead would place the bead's impedance in the clamp path for positive strikes, which ST's layout rule ("from VCC to VBUS pin ... as short as possible") argues against.
- Add 100 nF (ST Figure 17) directly at pin 5 to pin 2. FTDI's 10 nF on raw VBUS can sit at the same spot; 100 nF + 10 nF on the connector side adds a negligible amount to the 10 uF budget.
- In the JLCPCB bill of materials, pin the ST manufacturer part and LCSC number C7519 so a same-name substitute is not fitted. The substitutes would probably still work at full speed, but their leakage and clamping differ and the ST layout guidance was written for the ST die.

### Gaps
- The ST datasheet does not say what happens if pin 5 is left unconnected, nor state in words that it "must" be tied to VBUS; the conclusion rests on the application and layout figures.
- Figure 6 ("optimized layout") was not legible in text extraction beyond its labels.

---

## 6. Shield and ground practice for a Type-B device

### Takeaway
There is no USB-IF rule on how a device connects the shield to its signal ground; the specification leaves the scheme to the designer. FTDI's own advice is to avoid a hard-wired shield-to-ground connection and instead provide pads for a zero-ohm link or a capacitor, so the direct tie in this design is permitted but gives up the ability to tune it.

### Cited Findings
- **[SPEC]** "The shield must be terminated to the connector plug for completed assemblies. The shield and chassis are bonded together. The user selected grounding scheme for USB devices, and cables must be consistent with accepted industry practices and regulatory agency standards for safety and EMI/ESD/RFI." Source: [USB 2.0 spec, section 6.8 "USB Grounding"](https://www.pjrc.com/teensy/beta/usb20.pdf)
- **[VENDOR]** "Over the years, FTDI have experienced that on designs where a standard USB A-B or A-miniB cable is in use, such as with the USB-COM232-Plus1, it is best to avoid directly connecting the USB shield and signal ground on the PCB. Provide pads for a zero-ohm resistor for a DC path or capacitor for a high-frequency path between shield and signal ground. This allows flexibility in the best component selection to minimize signal noise while providing EMC compatibility." Source: [AN_146 v1.1, section 2.2.2](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR]** AN_146 Figure 2.5 draws a component between USB_SHIELD and GND marked "Populate: NO". Source: [AN_146 v1.1, Figure 2.5](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[PRACTICE, second-hand]** Forum threads attribute a "1 Mohm in parallel with 4.7 nF" shield-to-ground network to a Cypress paper and to TI and Atmel notes; the primary documents were not retrieved, and the threads themselves record that vendor advice conflicts. Sources: [All About Circuits thread quoting vendor notes](https://forum.allaboutcircuits.com/threads/usb-device-cable-shield-connection-grounding-it-or-not.58811/post-394974); [EEVblog "USB Shield Ground Connection"](https://www.eevblog.com/forum/projects/usb-shield-ground-connection/msg1857504/)

### Inferences
- Recommended footprint: one 0603 or 0805 pad pair between shield and USB ground, optionally a second in parallel. Options at assembly time are then 0 ohm (today's behaviour), a capacitor alone, or resistor plus capacitor. This follows AN_146 directly and costs two pads.
- For this board specifically: the USB side is referenced to the PC, and the UPS side is behind the isolation barrier, so the cable shield and USB ground both end at the same PC and there is no earth loop through the adapter whichever option is fitted. The choice affects only EMC and ESD behaviour on the USB side. A direct tie is the simplest ESD return for a strike to the connector shell; an RC tie reduces shield current from host ground noise.
- Whatever is chosen, shield copper, the shield network and all USB-side ground must stay on the USB side of the isolation gap; nothing connected to the shield should cross under the ADuM1201 or the DC-DC module.
- If a capacitor is used, its voltage rating matters only for ESD on the shell, not for the isolation rating, because both of its terminals are on the USB side.

### Gaps
- The Cypress, TI, Microchip and Intel primary documents on shield termination were not retrieved, so no specific RC values can be attributed to them with confidence. The TI document fetched under literature number SPRAAR7 turned out to be a general high-speed layout guide whose extracted text contained no shield guidance.
- Whether DS_FT231X Figure 6.1 draws the shield tied directly to GND could not be determined from text extraction (the labels "SHIELD" and "GND" are adjacent, with no visible component between them).
- No source was found that addresses shield termination specifically for galvanically isolated USB serial adapters.

---

## 7. Full-speed layout tolerance over about 15 mm on a 2-layer board

### Takeaway
FTDI's guideline asks for matched, 90 ohm differential routing over an unbroken ground plane but explicitly accepts that very short runs cannot meet controlled impedance. At 12 Mbit/s over about 15 mm, impedance control is not practically necessary; a tidy, parallel, equal-length pair over solid ground is enough.

### Cited Findings
- **[VENDOR]** Requirements listed: equal length; "USB signals are 90 ohm differential to each other / 45 ohm each to Signal Ground"; no stubs; run "consistently ... over the USB Signal Ground plane" with no "splits in the plane directly under DP and DM"; keep as short as possible; avoid right angles and noisy sources. Source: [AN_146 v1.1, section 2.1](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR]** "For very short runs, less than 1cm, it may not be possible to observe the controlled impedance specification. In practice, this is usually acceptable provided the other practices are followed." Source: [AN_146 v1.1, section 2.1](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[VENDOR]** AN_146's routing guidance is taken from Intel's "High Speed USB Platform Design Guidelines", which was written for 480 Mbit/s. Source: [AN_146 v1.1, section 2.1 and Appendix A](https://web.archive.org/web/2023/https://ftdichip.com/wp-content/uploads/2020/08/AN_146_USB_Hardware_Design_Guidelines_for_FTDI_ICs.pdf)
- **[SPEC]** A full-speed driver's output impedance must be between 28 and 44 ohm per line. Source: [USB 2.0 spec, section 7.1.1.1](https://www.pjrc.com/teensy/beta/usb20.pdf)

### Inferences
- The 27 ohm external resistors exist to bring the FT231X's low-impedance outputs into the spec's 28 to 44 ohm driver range, which is why they are mandatory, not optional tuning parts.
- A 15 mm trace is about 0.1 ns of delay, far shorter than a full-speed edge, which is deliberately slowed by the 27 ohm and 47 pF network. The trace behaves as a lumped few-picofarad load, so its characteristic impedance has no practical effect, and a millimetre or two of length mismatch is irrelevant.
- On 1.6 mm two-layer FR4 a true 90 ohm differential pair needs impractically wide traces, which is the situation AN_146 excuses. Route the pair side by side with ordinary widths, similar lengths, an unbroken ground pour beneath on the opposite layer, no vias if avoidable, and symmetric placement of the USBLC6-2, resistors and capacitors.
- 15 mm is slightly over FTDI's "less than 1 cm" wording, but that sentence is about when impedance control becomes impossible, not a limit beyond which it becomes mandatory for full speed.

### Gaps
- The full-speed rise and fall time limits in the USB 2.0 electrical tables were not looked up in this pass, so the "edge far longer than trace delay" argument is stated without the spec's numbers.
- No vendor document was found that gives a specific full-speed trace length below which impedance control can be ignored on two-layer boards.

---

## 8. FT231X pin behaviour in reset, enumeration and suspend; pull-up on TXD

### Takeaway
During reset the UART pins are tri-stated, and only input pins are documented as having internal pull-ups, so TXD floats while the chip is in reset. A pull-up on TXD to VCCIO is a sound, cheap precaution to hold the isolator input at idle-high; the datasheet does not describe TXD's level in suspend.

### Cited Findings
- **[VENDOR]** "When the FT231X is in reset, the UART interface I/O pins are tri-stated. Input pins have internal 200k pull-up resistors to VCCIO, so they will gently pull high unless driven by some external logic." Source: [DS_FT231X v1.4, section 6.2 note](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR]** "When used in Input Mode, the input pins are pulled to VCCIO via internal 75k (approx.) resistors. These pins can be programmed to gently pull low during USB suspend (PWREN# = '1') by setting an option in the MTP memory." The DC tables give input pull-up resistance as 40 k min, 75 k typ, 190 k max. Source: [DS_FT231X v1.4, Table 3.3 note and section 5.3](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR]** The suspend pull-down option is disabled by default: "Enabling this option will make the device pull down on the UART interface lines when in USB suspend mode (PWREN# is high)." Source: [DS_FT231X v1.4, Table 8.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR]** TXD is an output ("Transmit Asynchronous Data Output"); RXD, CTS#, DSR#, DCD# and RI# are inputs. Outputs are "True 3.3V CMOS drive"; inputs are 5 V tolerant. Source: [DS_FT231X v1.4, Table 3.3 and page 1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- **[VENDOR]** FTDI advises enabling the suspend pull-down option when external logic is power-switched with PWREN#. Source: [DS_FT231X v1.4, section 6.3 note ii and Table 3.7](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)

### Inferences
- The datasheet is inconsistent about the pull-up value (200 k in the section 6.2 note, 75 k approx. elsewhere); design for the 40 k to 190 k range in the DC table.
- Because TXD is an output with no documented pull-up, it is undefined while the FT231X is held in reset or powering up. A 10 k to 100 k pull-up from TXD to VCCIO/3V3OUT keeps the ADuM1201 input at the UART idle level so the UPS side does not see a false start bit or break. It adds at most 0.33 mA when TXD drives low.
- With default settings (suspend pull-down disabled) there is no documented mechanism that pulls TXD low in suspend. If the suspend pull-down option is ever enabled (FTDI recommends it with power switching), it would oppose a TXD pull-up, so the two choices need to be made together.
- The RXD input (from the ADuM1201) has an internal pull-up, so it idles high if the isolator output is ever undriven.
- Unused modem inputs (CTS#, DSR#, DCD#, RI#) can be left open because of their internal pull-ups. With hardware flow control off, CTS# level does not matter.

### Gaps
- The datasheet does not state TXD's state between the end of reset and USB configuration, or during suspend with default settings (driven high, held, or tri-stated). This should be measured on the first board.
- Unused CBUS pins: default functions are TXDEN, RXLED#, TXLED# and SLEEP#, all outputs. The datasheet gives no instruction about leaving them unconnected; this is assumed safe but unconfirmed.

---

## 9. Counterfeit risk and driver support; serial numbers and stable device naming

### Takeaway
The FT231X ships with a unique factory serial number and is supported by the mainline Linux `ftdi_sio` driver under ID 0403:6015, so a stable per-device name is available. Documented counterfeit problems concern FT232R-type clones and FTDI's Windows driver; this research found no evidence either way about counterfeit FT231X parts at LCSC/JLCPCB.

### Cited Findings
- **[VENDOR]** Unique serial number programmed at final test; VID 0403h, PID 6015h; Manufacturer "FTDI"; Product "FT231X USB UART". Source: [DS_FT231X v1.4, Table 8.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- Linux kernel: `#define FTDI_FTX_PID 0x6015 /* FT-X series (FT201X, FT230X, FT231X, etc) */` in the `ftdi_sio` driver's ID table (checked in v6.6). Source: [linux v6.6 drivers/usb/serial/ftdi_sio_ids.h, line 27](https://github.com/torvalds/linux/blob/v6.6/drivers/usb/serial/ftdi_sio_ids.h)
- **[VENDOR]** FTDI states royalty-free Virtual COM Port drivers are provided, and the default EEPROM has "Load VCP Driver" enabled. Source: [DS_FT231X v1.4, page 1 and Table 8.1](https://cdn.sparkfun.com/assets/f/2/a/5/0/COM-27909_DS_FT231X.pdf)
- Counterfeit history (FT232-series clones): in 2014 an FTDI Windows driver update set the USB PID of non-genuine chips to zero, making them unusable. Source: [Hackaday, 2014-10-22](https://hackaday.com/2014/10/22/watch-that-windows-update-ftdi-drivers-are-killing-fake-chips)
- In 2016 a later Windows driver instead injected the text "NON GENUINE DEVICE FOUND!" into the serial data stream of chips it judged fake. Source: [Hackaday, 2016-02-01](https://hackaday.com/2016/02/01/ftdi-drivers-break-fake-chips-again/)

### Inferences
- With the default descriptors, Linux udev should present the port as `/dev/serial/by-id/usb-FTDI_FT231X_USB_UART_<serial>-if00-port0`, where `<serial>` is the chip's factory serial. The name pattern is inferred from udev's usual manufacturer_product_serial scheme and the Table 8.1 strings, not from a source that shows this exact string.
- The Linux driver is an independent open-source implementation, so the Windows-driver counterfeit countermeasures do not apply to a Linux host (for example a NUT server). On Windows, a fake chip could corrupt serial data, which for a UPS protocol would look like garbage responses.
- A simple acceptance check for assembled boards: confirm 0403:6015, the product string, and that two boards show different serial numbers.

### Gaps
- No source was found on counterfeit or remarked FT230X/FT231X parts specifically, or on the authenticity of LCSC/JLCPCB FTDI stock. Whether LCSC is an FTDI-authorised distributor was not checked.
- Current behaviour of FTDI's Windows driver toward non-genuine chips (after 2016) was not researched.
- No kernel or udev documentation was fetched to confirm the exact by-id string.

---

## 10. CP2102N as an alternative

### Takeaway
The CP2102N needs fewer external USB parts (no series resistors, no crystal) and has dedicated suspend outputs that are also asserted before enumeration, which suits gating a DC-DC. Its factory serial-number uniqueness could not be confirmed from a primary source, which matters for the stable-naming requirement.

### Cited Findings
- **[VENDOR]** "Integrated USB transceiver; no external resistors required"; "Integrated clock; no external crystal required"; on-chip matching and pull-up resistors; USB 2.0 full speed; up to 3 Mbaud; low operating current 9.5 mA. Source: [CP2102N datasheet Rev 1.5, page 1 and section 4.1](https://web.archive.org/web/2023/https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)
- **[VENDOR]** Internal regulator: VREGIN 3.0 to 5.25 V, 3.3 V output specified for 1 to 100 mA load; 4.7 uF and 0.1 uF bypass shown in the connection diagrams; USB suspend supply current 195 uA typ (pull-up current extra). Source: [CP2102N datasheet Rev 1.5, sections 2 and 3](https://web.archive.org/web/2023/https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)
- **[VENDOR]** Suspend outputs: "On entering Suspend mode, the CP2102N asserts the SUSPEND and SUSPENDb signals. SUSPEND and SUSPENDb are also asserted after a CP2102N reset until device configuration is complete". They "temporarily float high during a CP2102N reset"; a 10 k pull-down is suggested if that matters. Source: [CP2102N datasheet Rev 1.5, section 4.1](https://web.archive.org/web/2023/https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)
- **[VENDOR]** Extra parts the CP2102N needs: "a 1 k pull-up on the RSTb pin is recommended", and "A resistor divider (or functionally-equivalent circuit) on VBUS is required" on the VBUS sense pin (22.1 k shown in the diagrams) in both bus- and self-powered configurations. Source: [CP2102N datasheet Rev 1.5, section 2](https://web.archive.org/web/2023/https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)
- **[VENDOR]** Pin behaviour: "All pins temporarily float high during a device reset"; pin latch states can be configured for normal operation, suspend and reset; remote wake via a WAKEUP pin. Source: [CP2102N datasheet Rev 1.5, sections 4.3 and 4.3.5](https://web.archive.org/web/2023/https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)
- **[VENDOR]** The serial number is one of the customisable fields in the device's programmable memory, alongside VID, PID, power descriptor and strings. Source: [CP2102N datasheet Rev 1.5, feature list](https://web.archive.org/web/2023/https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf)
- **[VENDOR, search summary only]** Silicon Labs' PID request page is reported to say that, by default, CP21xx devices other than CP2101/2/3 are factory-programmed with "a unique 32-bit serial number per device family", presented as an eight-character hex string. The wording is ambiguous about per-chip uniqueness and the page was not read directly. Source: [Silicon Labs PID request page](https://www.silabs.com/products/interface/request-product-id)

### Inferences
- For this design the CP2102N's practical advantages are a lower part count on the USB lines and a SUSPENDb-style signal that holds a load switch off from reset until configuration, which is the behaviour wanted for both inrush and suspend. Its disadvantages are QFN-only packaging (harder to hand-solder than SSOP-20), the VBUS divider and RSTb pull-up, and the unverified serial-number point.
- The FT231XS already provides a documented unique serial and an equivalent suspend signal (SLEEP# by default, PWREN# after FT_PROG), so there is no strong reason to change parts on these grounds alone.

### Gaps
- Per-chip uniqueness of the CP2102N factory serial number is unconfirmed. The datasheet Rev 1.5 text and Silicon Labs AN721 (searched for "serial") do not state it; AN721 describes only programming custom or tool-generated serials.
- CP2102N default VID/PID and default declared max power were not extracted.
- Counterfeit exposure and LCSC availability of the CP2102N were not researched.
