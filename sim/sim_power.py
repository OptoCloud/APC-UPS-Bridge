"""Power path simulation, rev E: USB plug-in straight onto the ADM3251E supply (no switch), suspend.

Everything from the host port to the VCC pins of U2.  The ADM3251E is a behavioural load built
from data sheet rev G table 1 and 2 (see MODEL NOTES in the netlist).  The rev D version of this
file (with the soft-start switch) is in archive/revD/sim.  Run:  python sim_power.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ngs  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))

NET = """* UPSBridge rev E power path
.param vbus={vbus} lcab={lcab} rcab={rcab} c1={c1} cb={cb}
.param tplug=1m toff=70m

* ---- host port and cable.  Contact closure is modelled as a 1 us edge.
Vhost host 0 PWL(0 0 {{tplug}} 0 {{tplug+1u}} {{vbus}})
Rhost host h1 0.08
Lcab h1 h2 {{lcab}}
Rcab h2 vbus {{rcab}}

* ---- at the connector: C18, C19, USBLC6 clamp between VBUS and GND
C18 vbus n18 10n
R18 n18 0 0.05
C19 vbus n19 100n
R19 n19 0 0.03
{clamp}Dz 0 vbus DUSBLC
.model DUSBLC D(BV=6.8 IBV=1m RS=0.6 CJO=40p)

* ---- FB1 BLM18PG471: 0.2 ohm DC, about 1.5 uH at low frequency, 470 ohm resistive at 100 MHz
Rfb vbus f1 0.2
Lfb f1 f2 1.5u
Rfbp f1 f2 470
* node f2 = 5V_F.  R14 damps the ferrite + C1 resonance and carries only the CH340C current.
Rdamp f2 p5 2.2

* ---- +5V rail: C1 (bias derated), C2 + C5, CH340C supply current
C1 p5 n1 {{c1}}
R1e n1 0 0.01
C25 p5 n25 200n
R25 n25 0 0.03
* CH340C (data sheet V3D, 5 V): 7 mA typical in operation, 0.05 mA typical in USB suspend
Bch p5 0 I = u(V(p5)-2.6) * (0.05m + 6.95m*u({{toff}}-time))

* ---- 5V_F at the U2 pins: C7 + C8 directly
C78 f2 n78 110n
R78 n78 0 0.03
* ---- 5V_B: bulk C9 + C16 (bias derated) behind R15, LED D4 with R5
R15 f2 fb {r15}
Cb fb nb {{cb}}
Rbe nb 0 0.01
Rled fb led 1k
Dled led 0 DLED
.model DLED D(IS=1e-18 N=2 RS=5)

* MODEL NOTES, U2 (ADM3251E, behavioural):
*   Below the converter threshold the chip draws 2.5 mA (table 2, ICC(DISABLE) maximum).
*   With the converter running it draws {iadm} A (table 1 maximum: 110 mA no load, 145 mA with a
*   3 kohm RS-232 load).  The converter starts at {ven} V rising and stops {vhys} V lower
*   (the data sheet gives 4.5 V and 3.7 V as the two operating ranges and states that there is
*   hysteresis; the exact trip points are not specified, so two start values are simulated).
*   The start is modelled as a step of the full current, which is the hardest case for the rail.
*   U2 has no suspend input: it keeps running in USB suspend.
Ben enx 0 V = 0.5*(1 + tanh(60*(V(f2) - ({ven} - {vhys}*V(en)))))
Ren enx en 1k
Cen en 0 20n
Badm f2 0 I = 1.25m*(1 + tanh(8*(V(f2)-2.5))) + ({iadm} - 2.5m)*V(en)

.options reltol=1e-4 abstol=1e-9 vntol=1e-6 method=gear
.tran 0.1u 120m 0 {tmax}
.meas tran vbus_peak MAX v(vbus) from=1m to=3m
.meas tran f2_peak MAX v(f2) from=1m to=3m
.meas tran p5_peak MAX v(p5) from=1m to=3m
.meas tran i_plug_peak MAX i(Lcab) from=1m to=3m
.meas tran f2_min_run MIN v(f2) from=5m to=119m
.meas tran f2_final FIND v(f2) AT=68m
.meas tran p5_final FIND v(p5) AT=68m
.meas tran i_run FIND i(Lcab) AT=68m
.meas tran i_susp FIND i(Lcab) AT=119m
.end
"""

BASE = dict(vbus=5.0, lcab='1u', rcab=0.15, c1='3u', cb='6u', clamp='', r15=1.0, iadm=0.110, ven=4.2, vhys=0.5, tmax='0.2u')

CASES = [
    ('nominal: 110 mA, 1 uH / 0.15 ohm cable', {}),
    ('145 mA (maximum with 3 kohm RS-232 load)', dict(iadm=0.145)),
    ('converter starts only at 4.5 V', dict(ven=4.5, vhys=0.8)),
    ('VBUS 4.75 V, thin cable 1.5 uH / 0.6 ohm, 145 mA', dict(vbus=4.75, lcab='1.5u', rcab=0.6, iadm=0.145)),
    ('VBUS 4.75 V, thin cable, 145 mA, start at 4.5 V', dict(vbus=4.75, lcab='1.5u', rcab=0.6, iadm=0.145, ven=4.5, vhys=0.8)),
    ('long cable 3 uH, VBUS 5.25 V', dict(lcab='3u', vbus=5.25, rcab=0.25)),
    ('short cable 0.3 uH, VBUS 5.25 V', dict(lcab='0.3u', vbus=5.25, rcab=0.06)),
    ('no USBLC6 clamp, 5.25 V, 1 uH', dict(clamp='*', vbus=5.25)),
    ('full-value capacitors (no bias derating)', dict(c1='4.7u', cb='9.4u')),
    ('heavily derated capacitors (C9+C16 = 4 uF), 145 mA, start at 4.5 V', dict(cb='4u', iadm=0.145, ven=4.5, vhys=0.8)),
    ('R15 = 0.47 ohm, long cable 3 uH, VBUS 5.25 V', dict(r15=0.47, lcab='3u', vbus=5.25, rcab=0.25)),
    ('R15 = 2.2 ohm, long cable 3 uH, VBUS 5.25 V', dict(r15=2.2, lcab='3u', vbus=5.25, rcab=0.25)),
    ('WITHOUT R15 (bulk directly on 5V_F), nominal', dict(r15=0.001)),
    ('WITHOUT R15, long cable 3 uH, VBUS 5.25 V', dict(r15=0.001, lcab='3u', vbus=5.25, rcab=0.25)),
    ('WITHOUT R15, short cable 0.3 uH, VBUS 5.25 V', dict(r15=0.001, lcab='0.3u', vbus=5.25, rcab=0.06)),
]
VECS = ['v(vbus)', 'v(p5)', 'v(f2)', 'v(fb)', 'v(en)', 'i(lcab)']


def main():
    rows = []
    keep = {}
    for name, ov in CASES:
        p = dict(BASE)
        p.update(ov)
        data, log = ngs.run(NET.format(**p), VECS)
        m = ngs.meas(log)
        if not data:
            print('FAILED', name)
            print('\n'.join(log[-25:]))
            continue
        keep[name] = data
        en = data['v(en)']
        starts = int(((en[1:] > 0.5) & (en[:-1] <= 0.5)).sum())
        stops = int(((en[1:] < 0.5) & (en[:-1] >= 0.5)).sum())
        rows.append((name, m, starts, stops))
        print('%-66s VBUSpk %.2f  5V_Fpk %.2f  +5Vpk %.2f  Iplug %.2f A  5V_F run %.2f (min %.2f)  Irun %.1f mA  Isusp %.1f mA  '
              'converter starts %d stops %d' % (name, m['vbus_peak'], m['f2_peak'], m['p5_peak'], m['i_plug_peak'], m['f2_final'],
                                                m['f2_min_run'], m['i_run'] * 1e3, m['i_susp'] * 1e3, starts, stops))
    with open(os.path.join(OUT, 'power_results.md'), 'w', encoding='utf8') as f:
        f.write('| Case | VBUS peak at plug-in (V) | 5V_F (U2 VCC) peak (V) | +5V (CH340C) peak (V) | Cable current peak at plug-in (A) | '
                '5V_F running (V) | 5V_F minimum after start (V) | Running current (mA) | Current in USB suspend (mA) | '
                'Converter starts / stops |\n|' + '---|' * 10 + '\n')
        for name, m, starts, stops in rows:
            f.write('| %s | %.2f | %.2f | %.2f | %.2f | %.2f | %.2f | %.1f | %.1f | %d / %d |\n' % (
                name, m['vbus_peak'], m['f2_peak'], m['p5_peak'], m['i_plug_peak'], m['f2_final'], m['f2_min_run'],
                m['i_run'] * 1e3, m['i_susp'] * 1e3, starts, stops))
    nom = CASES[0][0]
    d = keep[nom]
    t = d['time']
    ngs.plot(os.path.join(OUT, 'power_overview.png'), 'Power path rev E, nominal: plug-in at 1 ms, USB suspend at 70 ms (U2 keeps running)', [
        dict(ylabel='volts', t0=0, t1=0.12, traces=[('VBUS at J1', t, d['v(vbus)']), ('5V_F (U2 VCC)', t, d['v(f2)']),
                                                   ('+5V (CH340C)', t, d['v(p5)'])],
             hlines=[(4.5, 'U2 minimum 4.5 V')]),
        dict(ylabel='volts', t0=0, t1=0.12, traces=[('U2 converter on (0/1)', t, d['v(en)'])]),
        dict(ylabel='cable current, A', t0=0, t1=0.12, traces=[('I(VBUS)', t, d['i(lcab)'])]),
    ])
    for key, fn, title in ((nom, 'power_plugin.png', 'Plug-in edge, rev E nominal (1 uH cable, R15 = 1 ohm)'),
                           ('long cable 3 uH, VBUS 5.25 V', 'power_plugin_worst.png', 'Plug-in edge, 3 uH cable, 5.25 V port, R15 = 1 ohm'),
                           ('WITHOUT R15, long cable 3 uH, VBUS 5.25 V', 'power_plugin_no_r15.png',
                            'Plug-in edge WITHOUT R15, 3 uH cable, 5.25 V port'),
                           ('no USBLC6 clamp, 5.25 V, 1 uH', 'power_plugin_noclamp.png', 'Plug-in edge without the USBLC6 clamp, 5.25 V')):
        d = keep[key]
        t = d['time']
        ngs.plot(os.path.join(OUT, fn), title, [
            dict(ylabel='volts', t0=0.00098, t1=0.00115, tscale=1e6, tunit='us',
                 traces=[('VBUS at J1', t, d['v(vbus)']), ('5V_F (U2 VCC)', t, d['v(f2)']), ('5V_B (bulk)', t, d['v(fb)']),
                         ('+5V (CH340C)', t, d['v(p5)'])],
                 hlines=[(5.5, '5.5 V'), (6.0, 'U2 and CH340C absolute maximum 6 V')]),
            dict(ylabel='cable current, A', t0=0.00098, t1=0.00115, tscale=1e6, tunit='us', traces=[('I(VBUS)', t, d['i(lcab)'])]),
        ])


if __name__ == '__main__':
    main()
