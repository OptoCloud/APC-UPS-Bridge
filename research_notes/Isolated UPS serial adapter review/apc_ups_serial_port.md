# APC Smart-UPS RJ45/RJ50 serial port and APC serial cables

Evidence labels used throughout:
- **[MFR]** manufacturer-documented (APC / Schneider Electric FAQ or manual)
- **[PROJECT]** open-source project documentation (NUT, apcupsd)
- **[COMMUNITY]** community-maintained pinout page or user test report
- **[SNIPPET]** seen only as a search-result summary; the page itself could not be opened, so wording and context are unverified
- **[HEARSAY]** single forum statement, unverified

Sources that could NOT be opened in this session (important, see Gaps): the apcupsd manual (apcupsd.org has a broken TLS certificate; mirrors returned 404), APC Application Note 12 (DNS failure), pinoutguide.com (HTTP 522; its sister site pinouts.ru was read instead), all community.se.com threads (HTTP 403), web.archive.org (blocked).

## 1. Wiring of cable 940-0625A, RJ50 vs RJ45, and pin numbering

### Takeaway
The only pin table found (pinouts.ru, community-maintained, 36 "correct" vs 2 "incorrect" user votes) agrees exactly with the board's assumption: in 8-pin numbering pin 1 = UPS TxD, pin 6 = signal ground, pin 7 = UPS RxD, with pin 3 being chassis ground. No APC-published pin table for 940-0625A was found, so this is community-verified, not manufacturer-documented.

### Cited Findings
- [COMMUNITY] Pin table exactly as given, with both numbering conventions side by side (UPS side; RJ50 = 10-pin numbering, RJ45 = 8-pin numbering, i.e. 8-pin number = 10-pin number minus 1). Source: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml)

  | Pin (RJ50) | Pin (RJ45) | Pin Name | Description | Pin (DB9F) |
  |---|---|---|---|---|
  | 2 | 1 | TxD | Transmit | 2 |
  | 4 | 3 | Frame GND | Chassis Ground | conn.frame |
  | 7 | 6 | GND | Signal Ground | 5 |
  | 8 | 7 | RxD | Receive | 3 |

- [COMMUNITY] Same page: "The jack in the UPS is actually a 10 pin RJ45 (RJ50)." and "However, you can just as easily use a 8 pin RJ45 connector, which is more standard." All other RJ50 pins are marked N/C in the cable. On the DB9 side "1 & 4 Shorted" and "7 & 8 Shorted" (DCD-DTR and RTS-CTS loopbacks inside the PC-end shell). Source: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml)
- [COMMUNITY] Internal inconsistency on that page: the table names RJ50 pin 2 "TxD" and pin 8 "RxD" (UPS point of view), while the wiring sketch labels the DB9 pin 2 wire "RD" and DB9 pin 3 wire "TD" (PC point of view). These are the same wiring seen from opposite ends, not a real conflict: RJ50-2 goes to DB9-2 (PC RxD), so it is the UPS output; RJ50-8 goes to DB9-3 (PC TxD), so it is the UPS input. Source: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml)
- [COMMUNITY] The page does not state the pin orientation (which end is pin 1 relative to the latch). Source: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml)
- [COMMUNITY] User reports: 38 approved, 36 CORRECT, 2 INCORRECT. One INCORRECT (2015) says only "not RJ50, RJ45(8pin)" (disputes the connector type, not the wiring); the other (2022) says "couldnt get it working". Source: [pinouts.ru reports](https://pinouts.ru/reports/apc_0625_cable.shtml)
- [COMMUNITY] Directly relevant precedent for the board's patch-cable approach (2022, SMT750I): "Correct pinout for APC UPS SMT750I. (1+4 and 7+8 shorted inside DB-9 plug as well)"; "I put together 30cm long adapter cable with DB-9 female (PC side) to RJ45 Cat6 keystone jack, then used regular 1:1 (not cross-over) Cat6 UTP 3 meter cable to reach UPS."; "Make sure not to use cross-over UTP cable in this case." Source: [pinouts.ru reports](https://pinouts.ru/reports/apc_0625_cable.shtml)
- [COMMUNITY] "Chassis ground is not necessary. Otherwise great solution!!" (2022 report). Source: [pinouts.ru reports](https://pinouts.ru/reports/apc_0625_cable.shtml)
- [COMMUNITY] Independent hobbyist write-up: the jack is an RJ50, "a slightly wider variant of the well known RJ45 with 10 wires versus 8"; an RJ45 plug "fits fine, albeit a bit loose". Source: [klaasdc APC Smart-UPS decode](https://sites.google.com/site/klaasdc/apc-smartups-decode/testingandserialconnection)
- [MFR] APC describes the cable as a "Keyed RJ45 to DB9" cable and does not call it RJ50 in this FAQ. Source: [Schneider FAQ FA156800](https://www.se.com/be/en/faqs/FA156800/)
- [SNIPPET] A Schneider community post describes AP940-0625A as a 9-pin serial to RJ50 cable. Source: [community.se.com thread](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/Which-serial-cable-to-upgrade-firmware-of-my-SMT750RMI2U/td-p/352280)

### Inferences
- The board assumption (8-pin plug: 1 = UPS TX, 7 = UPS RX, 6 = GND) is consistent with the one detailed table found and with at least one user who used exactly a straight Cat6 patch cable into an SMT750I.
- A straight patch cable also carries 8-pin pin 3 (= RJ50 pin 4, chassis ground) to the board. Leaving that pad unconnected matches a user report that chassis ground is not needed, and preserves isolation.
- Sources disagree on connector naming (APC: "keyed RJ45"; pinouts.ru and hobbyists: 10P10C RJ50; one user: plain 8-pin). The wiring table is not disputed by anyone who gave detail.
- A crossover Ethernet cable would break this (pairs 1/2 and 3/6 swap, so TX would land on pin 3 and ground on pin 2). Only straight-through cables are usable.

### Gaps
- No APC-published pin table for 940-0625A found.
- Pin 1 orientation of the UPS jack is not stated by any source read; it must be confirmed by continuity check against a real 940-0625A or by measuring which pin idles at a negative RS-232 voltage.
- What "keyed" means mechanically for the APC plug, and whether every model's jack accepts an unkeyed 8P8C plug, is not documented; only user reports say it fits.
- Whether an 8P8C plug stresses the two outer contacts of a 10P10C jack over time: commonly asserted for RJ50 jacks in general, but no source was found for this port.

## 2. What the other jack pins carry; safety of leaving them unconnected

### Takeaway
No source documents the full 10-pin pinout of the Smart-UPS serial jack. The closest evidence (Back-UPS CS RJ50 port plus one user test saying the same signals exist on SMT) suggests the remaining pins carry USB and simple-signalling lines, none of which is a hazard when left open. The real hazard is on the RX pin itself: on APC ports the serial input doubles as a shutdown input.

### Cited Findings
- [COMMUNITY] In the 940-0625A cable every RJ50 pin other than 2, 4, 7, 8 is N/C, so APC's own cable leaves them open. Source: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml)
- [COMMUNITY] Back-UPS CS 500 RJ50 jack (10-pin numbering; not a Smart-UPS, paraphrased from the page): 1 = USB_VCC (5 V, ferrite, 6.2 V zener on PCB); 2 = ON_BATT (active high, logic 1 is 12 V through 3 kOhm, logic 0 open-collector 2N2222 to ground); 3 = Lo_BATT (active low, same circuit style); 4 = GND (direct); 5, 6 = not connected; 7 = GND (ferrite-decoupled); 8 = INVSD (active high, drives a 2N2222 base through 3 kOhm, 1 kOhm base to ground); 9 = USB Data-; 10 = USB Data+. In the APC USB cable pin 4 goes to the USB shield and pin 7 to USB GND. Source: [pinouts.ru APC USB cable](https://pinouts.ru/UPS/apc_usb_cable.shtml)
- [COMMUNITY] One user report (2016) on the 940-0625A page claims those Back-UPS signals are also present on the SMT jack: "SMT UPS also does have USB on RJ50 socket!"; "TX does go high when ON_BATT etc."; "Tested (except pin 8 but they should work too)."; "(I would not test RJ50 USB + USB socket connection at the same time though)." Single report, unconfirmed. Source: [pinouts.ru reports](https://pinouts.ru/reports/apc_0625_cable.shtml)
- [MFR] For DB9 SU/SUA units the serial input and output double as simple-signalling lines: pin 1 (RXD), "When on-battery, the UPS shuts down (after a delay) when a high RS-232 level is applied to Pin 1 for 4.5 seconds."; pin 2 (TXD) "generates a low-to-high RS-232 level when the output load transfers to UPS battery power". Source: [APC Smart-UPS 600 manual, section 6.4](https://tv.manualsonline.com/manuals/mfg/apc/600.html?p=28); same content in [Schneider FAQ FA156537](https://www.se.com/us/en/faqs/FA156537/)
- [MFR] "A Smart-UPS will turn off if a standard serial cable is connected. This is due to the proprietary pinout of APC Smart-UPS serial cables." and "Do not connect the serial cable if it is not marked with one of these part numbers." Source: [Schneider FAQ FA156800](https://www.se.com/be/en/faqs/FA156800/)
- [PROJECT] On DB9 models, DTR and RTS from the PC usually drive the UPS on/off line, so opening the port can power down the load (the mechanism behind the "standard cable turns the UPS off" warning). Source: [NUT apcsmart protocol](https://networkupstools.org/protocols/apcsmart.html)

### Inferences
- Mapping a centred 8P8C plug onto the Back-UPS-style 10-pin layout: 8-pin 1 = RJ50-2 (TxD/ON_BATT), 2 = RJ50-3 (Lo_BATT), 3 = RJ50-4 (chassis/GND), 4 and 5 = RJ50-5 and 6 (NC), 6 = RJ50-7 (GND), 7 = RJ50-8 (RxD/INVSD), 8 = RJ50-9 (USB D-, if the SMT claim is right). RJ50 pins 1 (USB 5 V) and 10 (USB D+) are not reached by an 8-position plug at all. Nothing in this list is a power output that could be damaged by an open pad. This mapping for Smart-UPS is an extrapolation from Back-UPS data plus one user report.
- DESIGN RISK (inference from the DB9 documentation, not confirmed for the RJ jack): if the UPS RX line is held at a high (positive, "space") RS-232 level for about 4.5 s while the UPS is on battery, the UPS may interpret it as a simple-signalling shutdown request. The adapter must therefore idle its UPS-side driver at mark (negative) in every state: host unplugged, isolator primary unpowered, USB suspend, and during a serial BREAK. Check the default output state of the isolator and add a pull-up on the MAX3232 T_IN so that an unpowered or floating logic side yields mark, not space. The Back-UPS INVSD pin being the same physical pin as Smart-UPS RxD (RJ50-8), and ON_BATT the same as TxD (RJ50-2), supports this dual-use reading.
- The same dual use means the UPS TX line makes a level transition on going to battery, which the host UART sees as noise or a framing error; harmless.

### Gaps
- No manufacturer or measured full pinout of the SMT/SMX/SRT 10-pin serial jack was found.
- Whether the RJ-jack models honour the 4.5 s shutdown-on-RX behaviour is undocumented in sources read.
- Whether 8-pin pin 8 really carries USB D- on Smart-UPS, and whether a long unterminated stub on it could disturb the rear USB port, is untested (the one user who reported USB on the jack advised against using both at once).

## 3. Which models use the RJ jack vs DB9; DB9 cable pinouts for comparison

### Takeaway
APC states SMT, SMX, SMC and SRT use the RJ45-style cable (940-0625A / 940-1525A smart, 940-0128D simple) and SU, SUA, SUM, SURT use DB9 cables (940-0024 / 940-1524 smart, 940-0020 simple). On the DB9 UPS port, UPS RxD is pin 1 and UPS TxD is pin 2.

### Cited Findings
- [MFR] "SU, SUA, SUM, and SURT models use a DB9 to DB9 Serial cable. These cables are the 940-0024 or 940-1524 (Smart-Signaling) or 940-0020 (Simple Signaling)"; SMT, SMX, SMC, SRT use the keyed RJ45 to DB9 cable "940-0625A or 940-1525A (Smart Signaling) or 940-0128D (Simple Signaling)". Source: [Schneider FAQ FA156800](https://www.se.com/be/en/faqs/FA156800/)
- [COMMUNITY] pinouts.ru compatibility list for 940-0625A: SMX750/1000/1500/3000, SMT750/1000/1500/2200/3000, Smart-UPS SURTD, SMC750/1000/1500/2000/3000; user reports add SUA1000ICH-45, SMT750I, SMT750IC, SMT1500RMI2U, SRT2200, SRT3000. Note SURTD appears here although APC's FAQ puts SURT in the DB9 group. The page's separate device list shows "SMT100" (a user asks "do you mean SMT1000 instead of SMT100?"). Sources: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml), [reports](https://pinouts.ru/reports/apc_0625_cable.shtml)
- [SNIPPET] Not every unit has the port: one SMT1500 owner reports no serial port on the back of the unit; NUT's apc_modbus page says serial ports are missing on many newer devices. Sources: [community.se.com SMT1500 Linux control](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/SMT1500-Linux-control/td-p/342228), [apc_modbus(8)](https://man.archlinux.org/man/apc_modbus.8.en)
- [SNIPPET] APC has said it no longer ships the RJ45-to-serial cable with some Smart-UPS models (e-waste reduction). Source: [apc.com FAQ FA338173](https://www.se.com/uk/en/faqs/FA338173/)
- [MFR] DB9 UPS port (SU/SUA): pin 1 RXD / shutdown input; pin 2 TXD / on-battery; pins 3, 5, 6 open-collector outputs ("must be pulled up to a common referenced supply no greater than +40 Vdc", "maximum noninductive load of 25 mAdc"); pin 4 common ("Use only Pin 4 as the common."); pin 7 on/off control ("Pin 7 should be normally unconnected."); pin 8 DC supply. Sources: [APC Smart-UPS 600 manual](https://tv.manualsonline.com/manuals/mfg/apc/600.html?p=28), [Schneider FAQ FA156537](https://www.se.com/us/en/faqs/FA156537/)
- [PROJECT] "APC's smart serial ports put TxD on pin 1 and RxD on pin 2" versus a normal port with TxD on 3 and RxD on 2, so a straight-through cable does not work. (NUT's wording puts "TxD" on pin 1 from the PC's point of view, i.e. the line the PC transmits on; APC's manual calls the same pin the UPS RXD.) Source: [NUT apcsmart protocol](https://networkupstools.org/protocols/apcsmart.html)
- [PROJECT] 940-0024C: DB9 male (UPS) to DB9 female (computer), shielded 28 AWG, "The DB shells are connected to each other via the shield." Loopback pins on the PC side exist only "to keep PowerChute happy"; NUT drivers do not need them. Sources: [NUT cables](https://networkupstools.org/cables.html), [NUT apcsmart protocol](https://networkupstools.org/protocols/apcsmart.html)

### Inferences
- 940-0024C effectively wires PC TxD (DB9F-3) to UPS pin 1, PC RxD (DB9F-2) to UPS pin 2 and PC GND (5) to UPS pin 9, with the shield bonding both shells. The pin-9 ground detail is the commonly published wiring but the exact diagram could not be extracted from the NUT page (images) in this session.
- APC's own DB9 cable bonds PC chassis to UPS chassis through the shield, and 940-0625A ties RJ50-4 (chassis) to the DB9 frame. So APC's cables deliberately create a chassis-to-chassis connection; an isolated adapter that leaves pin 3 open departs from that, with one user confirming it still works.

### Gaps
- Exact pin-by-pin tables for 940-0024C and 940-1524 were not retrievable as text (NUT shows images; apcupsd manual unreachable).
- No authoritative per-model list of which SMT/SMC SKUs physically have the serial jack.

## 4. Serial parameters and protocol (apcsmart, Microlink, Modbus), software support

### Takeaway
The legacy "apcsmart" (UPS-Link) protocol is 2400 baud 8N1, but evidence indicates SMT/SMX/SRT units do not speak it on the serial jack; they need Modbus RTU enabled on the front panel, at 9600 8N1. The board's 2400-baud assumption is therefore probably wrong for the models that have this jack, though this is a software setting and not a hardware issue provided the isolator and transceiver handle 9600 baud.

### Cited Findings
- [PROJECT] apcsmart protocol: "standard RS-232 serial communications at 2400 bps/8N1"; flow control not specified; commands must not be sent too fast. Described for Back-UPS Pro, Smart-UPS and Matrix-UPS; the page does not mention Microlink. Source: [NUT apcsmart protocol](https://networkupstools.org/protocols/apcsmart.html)
- [PROJECT] NUT apc_modbus: tested on SMT1500 (firmware 9.6), SMX750 (10.1), SMX1500 and SMX2200 (15.0); serial, TCP and USB all tested; serial defaults 9600 baud, 8 data bits, parity N, 1 stop bit, slave ID 1. Modbus must be enabled on the front panel: Advanced Menu mode, Configuration, enable Modbus. Source: [apc_modbus(8)](https://man.archlinux.org/man/apc_modbus.8.en)
- [PROJECT] apc_modbus caveat: the driver is read-only for now, cannot set variables or send commands, so it cannot command the UPS to power off at the end of a host shutdown. Source: [apc_modbus(8)](https://man.archlinux.org/man/apc_modbus.8.en)
- [MFR] "SMT Smart Connected UPS with firmware 4.1 or above will communicate via Modbus over Serial and USB." SMTL 750/1000 rack models support serial and USB Modbus (firmware 01.3 / 01.5); SMTL 1500 serial only. SMC does not support Modbus. Source: [Schneider FAQ FA402663](https://www.se.com/us/en/faqs/FA402663/)
- [SNIPPET] Conflicting firmware thresholds from Schneider forum replies: one says UPS firmware rev 9.0 or later is required for Modbus RTU; a separate thread says an SMT2200 on firmware 7.1 is not Modbus-capable. Possible reconciliation: FA402663's "4.1" refers to the newer SmartConnect ("C"-suffix) SMT generation, and "9.x" to the older SMT generation, but no source read states this. Sources: [community.se.com Modbus SMT3000I](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/Modbus-communication-SMT3000I/td-p/296147), [community.se.com smt1000rmi2uc Modbus](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/smt1000rmi2uc-and-modbus-protocol/td-p/297253)
- [SNIPPET] Schneider gateway guidance for Smart-UPS serial Modbus: cable 940-0625 or 940-1525; 9600 baud, 8 data bits, no parity, 1 stop bit, no flow control. Source: [community.se.com Gateway FAQ](https://community.se.com/t5/Gateway-FAQ/Connecting-a-Smart-UPS-to-the-Gateway-with-serial-Modbus/ta-p/447051)
- [HEARSAY/SNIPPET] A forum reply states apcupsd does not support (legacy) serial communication to SMT2200, SMX2200 or SRT2200; another says Modbus over USB needs apcupsd 3.14.13 or later. Source: [community.se.com OpenSUSE thread](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/Can-not-get-OpenSUSE-Xen-Dom0-to-connect-to-APC-SmartUPS-2200/m-p/334075)
- [SNIPPET] An SMT1500I user with a 940-0625A cable got "device not found" over serial for apcupsd while USB worked; resolution unknown. Source: [community.se.com Smart-Ups SMT1500I](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/Smart-Ups-SMT1500I/td-p/319786)
- [COMMUNITY] A hobbyist got no response to the NUT-documented (apcsmart) protocol with a homemade cable on a newer Smart-UPS, while PowerChute did recognise the UPS through the same PL2303 adapter, consistent with the port speaking a different (Microlink) protocol by default. Source: [klaasdc APC Smart-UPS decode](https://sites.google.com/site/klaasdc/apc-smartups-decode/testingandserialconnection)
- [COMMUNITY] SMC models are listed as compatible with the 940-0625A cable, yet per APC they have no Modbus. Sources: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml); [Schneider FAQ FA402663](https://www.se.com/us/en/faqs/FA402663/)

### Inferences
- For SMT/SMX/SRT: expect Microlink (proprietary) on the jack by default; usable open-source path is Modbus RTU at 9600 8N1 after enabling it on the front panel, with apcupsd (modbus UPSTYPE) or NUT apc_modbus. NUT apcsmart at 2400 baud is unlikely to work on these models.
- For SMC: neither apcsmart nor Modbus is documented as available, so the adapter may be unusable with open-source tools on SMC units (unverified).
- The adapter should be specified for at least 9600 baud; nothing in the sources requires hardware flow control or any modem-control line.
- PowerChute's cable detection uses the DB9 loopbacks (1-4, 7-8); a USB adapter replacing the cable would need DTR-DCD and RTS-CTS looped at the UART level only if PowerChute compatibility matters. Open-source drivers do not need them.

### Gaps
- The apcupsd manual sections on MODBUS (which, from memory, give firmware 09.x for SMT and 15.x for SMX, serial Modbus support from apcupsd 3.14.11, and the statement that Microlink itself is unsupported) could not be opened to verify; treat those specifics as unconfirmed.
- Modbus baud rate configurability and Schneider's "Modbus Implementation in APC Smart-UPS" application note (SPD_MPAO-98KJ7F_EN) were not read.

## 5. RS-232 voltage levels; compatibility with MAX3232-class drivers

### Takeaway
No source read gives the actual output swing or input thresholds of the UPS port. APC only says "RS-232 level". Indirect evidence (an ordinary USB-serial adapter works) suggests standard thresholds, but this is unmeasured.

### Cited Findings
- [MFR] APC describes the DB9 pins 1, 2 and 7 only as high/low "RS-232 level" signals, without numeric thresholds. Source: [APC Smart-UPS 600 manual](https://tv.manualsonline.com/manuals/mfg/apc/600.html?p=28)
- [COMMUNITY] A PL2303-based USB-to-serial adapter worked with PowerChute on a newer Smart-UPS. Source: [klaasdc APC Smart-UPS decode](https://sites.google.com/site/klaasdc/apc-smartups-decode/testingandserialconnection)
- [COMMUNITY] On the Back-UPS CS RJ50 port the equivalent input pin (INVSD, same physical pin as Smart-UPS RxD) is a bare 2N2222 base through 3 kOhm with 1 kOhm to ground, and the output (ON_BATT) is 12 V through 3 kOhm or open-collector to ground, i.e. not a true bipolar RS-232 driver on that product line. Source: [pinouts.ru APC USB cable](https://pinouts.ru/UPS/apc_usb_cable.shtml)

### Inferences
- A MAX3232 (about +/-5.5 V) very probably works, because a USB-serial adapter of the charge-pump class (typically a similar swing; not stated by the source) is reported working, but no measured confirmation was found for the RJ-jack Smart-UPS.
- If the Smart-UPS receiver resembles the Back-UPS transistor input, it presents a load of a few kOhm to the driver and only needs a positive voltage of a few volts for "space"; a MAX3232 can drive that.
- If the Smart-UPS transmitter resembles the Back-UPS circuit (swinging between about 0 V and +12 V instead of negative to positive), a MAX3232 receiver would still decode it correctly since its thresholds sit a little above 0 V. Whether the UPS output goes negative at idle is unknown.

### Gaps
- No measured idle or active voltages for RJ50 pins 2 and 8 on any SMT/SMX/SRT found. This should be measured on the actual UPS before committing (DMM on 8-pin pin 1 vs pin 6 at idle).
- Input impedance and absolute maximum input voltage of the UPS RX pin are undocumented.
- MAX3232 threshold and output-swing figures were not checked against the datasheet in this session.

## 6. Ground reference of the UPS serial port; ground-loop or damage reports

### Takeaway
Nothing found states whether Smart-UPS serial ground is bonded to chassis/earth, floating, or battery-referenced, and no ground-loop damage reports were found. Pinout pages distinguish "signal ground" from "chassis ground" pins, and APC cables bond chassis to the PC shell.

### Cited Findings
- [COMMUNITY] 940-0625A has separate pins for "Chassis Ground" (RJ50-4, wired to the DB9 connector frame) and "Signal Ground" (RJ50-7, wired to DB9-5). Source: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml)
- [COMMUNITY] On the Back-UPS CS, RJ50-4 is "GND, direct connection, no decoupling" and RJ50-7 is GND through a ferrite; i.e. both are the same ground net at DC on that product. Source: [pinouts.ru APC USB cable](https://pinouts.ru/UPS/apc_usb_cable.shtml)
- [PROJECT] In 940-0024C "The DB shells are connected to each other via the shield." Source: [NUT cables](https://networkupstools.org/cables.html)
- [MFR] For the DB9 port APC instructs "Use only Pin 4 as the common." and makes no statement about chassis or isolation. Source: [APC Smart-UPS 600 manual](https://tv.manualsonline.com/manuals/mfg/apc/600.html?p=28)
- A targeted search for ground-loop, isolation or damage reports on APC serial ports returned nothing relevant; the nearest hit only notes a 3-wire (TX, RX, ground) connection suffices. Source: [conserver.com APC notes](https://www.conserver.com/consoles/Clues/cons-apc.html)

### Inferences
- If Smart-UPS follows the Back-UPS pattern, signal ground and chassis ground are common at DC, so a non-isolated adapter would tie PC USB ground to UPS chassis/earth. Isolation is then a reasonable precaution against ground loops between differently earthed equipment, but the motivation rests on general practice, not on documented APC failures.
- Leaving pin 3 (chassis) open on the isolated side is consistent with the isolation goal.

### Gaps
- No documentation or measurement of signal-ground to chassis/earth/battery relationship for SMT/SMX/SRT. Easy to measure: resistance from 8-pin pin 6 to pin 3 and to the earth pin of the UPS inlet (UPS unplugged).
- No documented ground-loop or serial-port damage incidents found either way.

## 7. Warnings about plugging Ethernet devices or wrong cables into the port

### Takeaway
APC's documented warning is about unintended shutdown from non-APC serial cables, not about electrical damage. Reports on plain Ethernet cables are conflicting and all second-hand; no source read describes damage to either the UPS or network equipment.

### Cited Findings
- [MFR] "A Smart-UPS will turn off if a standard serial cable is connected."; "Do not connect the serial cable if it is not marked with one of these part numbers." The RJ45 cable is "keyed" to differentiate it from standard cables. Source: [Schneider FAQ FA156800](https://www.se.com/be/en/faqs/FA156800/)
- [SNIPPET/HEARSAY] One forum answer: APC uses an RJ45 jack for the serial port on newer products and plugging an ordinary Ethernet cable in will not cause a shutdown. Source: [community.se.com "Serial Port" failure](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/quot-Serial-Port-quot-failure/td-p/312675)
- [SNIPPET/HEARSAY] Another thread: a CAT5 cable plugged into the rear serial RJ45 port coincided with a shutdown; a user in a related thread reports a production UPS turning off and data loss after attaching the wrong serial cable. Source: [community.se.com Smart-UPS 3000 shuts off](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/Smart-UPS-3000-automatically-shuts-off-if-wrong-serial-cable-is/td-p/337251)
- [SNIPPET] Forum note distinguishing ports: the NMC uses a standard RJ45 Ethernet port, the serial port uses an RJ50 data port. Source: [community.se.com SRT2200RMXLI console](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/SRT2200RMXLI-console-connection-and-RJ45-built-in/td-p/455596)

### Inferences
- A passive patch cable with nothing on the far end cannot assert anything, so it is harmless. The risk arises when the far end is a live Ethernet port (PoE at around 48 V on pairs 1/2-3/6 or 4/5-7/8) or a Cisco-style console port; those could drive the RX/shutdown pin or put PoE voltage across UPS signal pins. The adapter's 8P8C jack should be clearly labelled "UPS serial, not Ethernet", and the adapter should tolerate being plugged into a PoE switch by mistake (pins 1, 6, 7 are exposed).
- With mode-A PoE the voltage appears between pairs 1/2 and 3/6, i.e. between the adapter's RX input (pin 1) and ground (pin 6), which could exceed the RS-232 receiver input rating. This is a design consideration derived from pin positions, not from any APC source; a compliant PoE source should not power up without a valid detection signature, so the risk is mainly with passive PoE injectors.
- The shutdown mechanism explained in section 2 (RX held high for 4.5 s while on battery; on DB9 models a level on pin 7) is the documented reason "wrong cable" causes power-off.

### Gaps
- The community.se.com threads could not be opened (403), so details such as model, which port, and whether the shutdown was reproducible are unknown.
- No source found reporting hardware damage from Ethernet gear on this port.

## 8. DC power available on the serial port (added question)

### Takeaway
The older DB9 port does provide DC power: APC documents an unregulated +24 Vdc on pin 8, limited to 40 mA, present whenever the UPS is powered. For the RJ45/RJ50 jack no source documents any DC supply output, and the pins a standard 8-wire plug reaches do not include anything usable as a supply; no example was found of an adapter powering its UPS-side electronics from the port.

### Cited Findings
- [MFR] DB9 port: "An unregulated +24 Vdc appears at Pin 8 of the interface port whenever the UPS is powered." "The supply is limited to 40 mAdc maximum." Common is pin 4. Source: [APC Smart-UPS 600 manual, section 6.4](https://tv.manualsonline.com/manuals/mfg/apc/600.html?p=28)
- [MFR] The current Schneider FAQ for SU and SUA lists pin 8 as a DC operating voltage output but gives no voltage or current figure. Source: [Schneider FAQ FA156537](https://www.se.com/us/en/faqs/FA156537/)
- [SNIPPET, MFR document not opened] APC Application Note 12 reportedly gives a different limit (50 mA), a wide tolerance (roughly +/-10 V around 24 V), says pin 8 power is not implemented on Back-UPS Pro or Smart-UPS v/s, that Smart-UPS 250 supplies only 18 Vdc, and that pin 8 is switched under certain conditions: on some Smart-UPS models it stays on when the UPS is off (allowing battery discharge), on others it switches off after a delay following utility failure or shutdown. Source: [APC appnote 12 (repeater-builder mirror)](https://www.repeater-builder.com/backup-power/pdfs/apc-appnote-12.pdf)
- [MFR] Related ratings on the DB9: the open-collector status outputs (pins 3, 5, 6) "must be pulled up to a common referenced supply no greater than +40 Vdc", max 25 mAdc, with pin 4 as common. Source: [APC Smart-UPS 600 manual](https://tv.manualsonline.com/manuals/mfg/apc/600.html?p=28)
- [COMMUNITY] RJ50 jack (Back-UPS CS data): pin 1 "USB_VCC" is the USB 5 V line (ferrite plus 6.2 V zener clamp on the PCB), wired to the host's USB +5 V in APC's cable, i.e. power arriving from the host, not a UPS output. The only UPS-sourced voltage is the ON_BATT high level, 12 V through 3 kOhm, only while that signal is asserted. Source: [pinouts.ru APC USB cable](https://pinouts.ru/UPS/apc_usb_cable.shtml)
- [COMMUNITY] 940-0625A uses no power pin: only TxD, RxD, signal ground and chassis are wired. Source: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml)

### Inferences
- Pin 8 on the DB9 is evidently the supply intended for the pull-ups or relay coils of simple-signalling accessories (it sits on the same connector as open-collector outputs that need an external pull-up supply), but no source read says this explicitly or names the accessories.
- DB9 models: 24 V at 40 mA (about 1 W) is ample for a MAX3232 plus isolator secondary (order of 5 mA at 3.3 V, the figure supplied in the brief), via a regulator sized for an unregulated, battery-derived input that may range well above and below 24 V. Risks: the supply is referenced to the UPS common, may disappear in some states (per the unverified appnote summary), and on some models reportedly loads the battery when the UPS is off.
- RJ-jack models (the board's target): no usable supply. A 12 V source behind 3 kOhm can deliver at most 4 mA into a short and under 3 mA at 3.3 V, only while on battery, and loading it would corrupt the TxD/ON_BATT signal itself. RJ50 pin 1 is not reachable through an 8-position plug and is a USB VBUS input in any case. Conclusion: the board needs its own isolated DC-DC (or equivalent) for the UPS-side circuitry; port-powering is not supported by any evidence for SMT/SMX/SRT.
- Parasitic powering from the UPS TX line (as some opto-isolated RS-232 dongles do) is not supported by the data: the line's source impedance and idle polarity are unknown, and it is the data line the adapter must receive.

### Gaps
- APC Application Note 12 itself was not readable; the 50 mA figure, model exceptions and switching behaviour come from a search summary only and conflict with the manual's 40 mA.
- No source ties specific accessories (940-0020/0023 cables, AP9610 relay I/O module, opto-isolated cables) to pin 8 usage.
- No DIY or commercial isolated adapter that powers its UPS side from the port was found; this was not searched exhaustively.
- No documented cases of damage or shutdown from loading pin 8; no source-impedance measurements.
- MAX3232 and isolator supply-current figures were not looked up from datasheets in this session; the 5 mA figure is the brief's estimate.

## 9. The user's unit: SMT1000I, firmware UPS 15.1 / ID=18, made 2014-10, NUT apc_modbus at 9600 8N1, slave 1

### Takeaway
The planned software setup matches the NUT driver's documented defaults and APC's statement that SMT units do Modbus over serial, and the cable pinout is user-confirmed on sibling SMT models. Nothing found confirms this exact model and firmware, and the firmware threshold for Modbus is the least certain point.

### Cited Findings
- [PROJECT] 9600 baud, 8 data bits, no parity, 1 stop bit and slave ID 1 are exactly the apc_modbus serial defaults. Modbus must first be enabled on the front panel (Advanced Menu mode, Configuration). Source: [apc_modbus(8)](https://man.archlinux.org/man/apc_modbus.8.en)
- [PROJECT] SMT1000 is not among the models the driver was tested on (SMT1500 firmware 9.6, SMX750 10.1, SMX1500 and SMX2200 15.0); the page says the driver "should work with most" APC Modbus devices. The driver is read-only, so NUT cannot command this UPS to cut output after a host shutdown. Source: [apc_modbus(8)](https://man.archlinux.org/man/apc_modbus.8.en)
- [MFR] APC states SMT models use cable 940-0625A / 940-1525A, and that SMT "Smart Connected" units with firmware 4.1 or above do Modbus over serial and USB. Sources: [Schneider FAQ FA156800](https://www.se.com/be/en/faqs/FA156800/), [Schneider FAQ FA402663](https://www.se.com/us/en/faqs/FA402663/)
- [SNIPPET] Forum replies give "UPS firmware rev 9.0 or later" as the Modbus RTU requirement, and report an SMT2200 on 7.1 as not capable. Source: [community.se.com Modbus SMT3000I](https://community.se.com/t5/APC-UPS-Data-Center-Enterprise/Modbus-communication-SMT3000I/td-p/296147)
- [COMMUNITY] The 940-0625A pinout is user-confirmed on SMT750I, SMT750IC and SMT1500RMI2U; SMT1000 is in the page's family list, but no report names an SMT1000I specifically. Sources: [pinouts.ru 940-0625A](https://pinouts.ru/UPS/apc_0625_cable.shtml), [reports](https://pinouts.ru/reports/apc_0625_cable.shtml)

### Inferences
- Confirmed for this unit by class: it is an SMT, so it belongs to the RJ-jack group; the board's pin assignment matches the cable used with it; 9600 8N1 slave 1 is the right starting configuration; 2400-baud apcsmart should not be expected to work.
- Firmware 15.1 is numerically above both thresholds quoted (4.1 and 9.0), which suggests Modbus is present, but APC firmware numbering is per hardware ID and a 2014 unit is not a "Smart Connected" (cloud) model, so FA402663's wording does not strictly cover it. The decisive check is whether a Modbus entry appears in the front-panel Advanced Configuration menu.
- Not confirmed: that an SMT1000I physically has the serial jack (most do, but one SMT1500 owner reports none), the jack's pin 1 orientation, RS-232 levels, the ground-to-chassis relationship, and whether RX held high causes shutdown on this model. All are quick bench checks on the unit itself.

### Gaps
- No source found that names SMT1000I with firmware UPS 15.1 / ID=18 as Modbus-capable or tested with apc_modbus.
- Whether Modbus on this firmware is enabled by default or needs the front-panel setting was not found for this specific model.
