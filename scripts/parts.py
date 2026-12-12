"""Parts table shared by the schematic and board generators.

'lcsc' is filled in ONLY for numbers confirmed against an LCSC/JLCPCB listing.
"""
DATE = '2026-11-27'
REV = 'E'

DS = {
    'ADM3251E': 'https://www.analog.com/media/en/technical-documentation/data-sheets/ADM3251E.pdf',
    # WCH CH340DS1 V3D (covers CH340C), read 2026-11-27
    'CH340C': 'https://www.wch-ic.com/downloads/CH340DS1_PDF.html',
}

C0603 = 'Capacitor_SMD:C_0603_1608Metric'
R0603 = 'Resistor_SMD:R_0603_1608Metric'

PARTS = {
    'J1': dict(value='USB-B', fp='upsbridge:USB_B_THT_Horizontal_USB-B10-BRW', lcsc='C720549', mpn='USB-B10-BRW', mfr='XUNPU'),
    'J2': dict(value='RJ45 8P8C', fp='upsbridge:RJ45_8P8C_THT_54602-908LF', lcsc='C3000197', mpn='HC-RJ45-058-1-6', mfr='HCTL'),
    'FB1': dict(value='470R@100MHz', fp='Inductor_SMD:L_0603_1608Metric', lcsc='C97853', mpn='BLM18PG471SN1D', mfr='Murata'),
    'D1': dict(value='USBLC6-2SC6', fp='Package_TO_SOT_SMD:SOT-23-6', lcsc='C7519', mpn='USBLC6-2SC6', mfr='STMicroelectronics'),
    'D2': dict(value='SMAJ15CA', fp='Diode_SMD:D_SMA', lcsc='C726784', mpn='SMAJ15CA', mfr='TWGMC'),
    # D3 is the same 15 V part as D2: the ADM3251E driver can swing to about +/-10 V unloaded, which a 7 V TVS would clip
    'D3': dict(value='SMAJ15CA', fp='Diode_SMD:D_SMA', lcsc='C726784', mpn='SMAJ15CA', mfr='TWGMC'),
    # C84681: LCSC listing 'CH340C, SOP-16, WCH'; JLCPCB lists it as Extended (looked up 2026-11-27)
    'U1': dict(value='CH340C', fp='Package_SO:SOIC-16_3.9x9.9mm_P1.27mm', lcsc='C84681', mpn='CH340C', mfr='WCH', ds=DS['CH340C']),
    # C579198: JLCPCB listing 'ADM3251EARWZ, SOIC-20-300mil, Extended' (looked up 2026-11-23)
    'U2': dict(value='ADM3251E', fp='Package_SO:SOIC-20W_7.5x12.8mm_P1.27mm', lcsc='C579198', mpn='ADM3251EARWZ', mfr='Analog Devices'),
    'C_100n': dict(value='100n', fp=C0603, lcsc='C14663', mpn='CC0603KRX7R9BB104', mfr='Yageo'),
    'C_4u7': dict(value='4u7', fp=C0603, lcsc='C19666', mpn='CL10A475KO8NNNC', mfr='Samsung'),
    'R_100': dict(value='100R', fp=R0603, lcsc='C22775', mpn='0603WAF1000T5E', mfr='Uni-Royal'),
    'R_1k': dict(value='1k', fp=R0603, lcsc='C21190', mpn='0603WAF1001T5E', mfr='Uni-Royal'),
    'C_10n': dict(value='10n', fp=C0603, lcsc='C57112', mpn='0603B103K500NT', mfr='Fenghua'),
    # C22936: JLCPCB listing '0603WAF100KT5E, 1 ohm, 0603, Basic' (looked up 2026-11-27)
    'R_1R0': dict(value='1R', fp=R0603, lcsc='C22936', mpn='0603WAF100KT5E', mfr='Uni-Royal'),
    'R_2R2': dict(value='2R2', fp=R0603, lcsc='C22939', mpn='0603WAF220KT5E', mfr='Uni-Royal'),
    'R_4k7': dict(value='4k7', fp=R0603, lcsc='C23162', mpn='0603WAF4701T5E', mfr='Uni-Royal'),
    'R_10k': dict(value='10k', fp=R0603, lcsc='C25804', mpn='0603WAF1002T5E', mfr='Uni-Royal'),
    'LED': dict(value='RED', fp='LED_SMD:LED_0603_1608Metric', lcsc='C2286', mpn='KT-0603R', mfr='Hubei Kento'),
    'TP': dict(value='TP', fp='TestPoint:TestPoint_Pad_D1.5mm'),
    'MH': dict(value='M3', fp='MountingHole:MountingHole_3.2mm_M3'),
}
