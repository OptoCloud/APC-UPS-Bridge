"""RS-232 line simulation, rev E: both directions between U2 (ADM3251E) and the UPS through the
series resistors, TVS diodes and patch cable, plus two fault cases and the CH340C clock tolerance.

The CH340C (5 V supply, TXD / RXD wired straight to U2) and the ADM3251E are behavioural (no vendor models): logic
thresholds, a propagation delay, the data sheet output swing and receiver input resistance.
The driver source resistance (300 ohm) is an assumption: the data sheet gives the swing into
3 kohm (5.0 V minimum, 5.7 V typical), a +/-12 mA short-circuit current and "typically +/-10 V".
Run:  python sim_signal.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ngs  # noqa: E402

OUT = os.path.dirname(os.path.abspath(__file__))


def uart_pwl(data, baud, v=4.4, t0=None, edge=20e-9):
    """PWL text for UART frames (idle high, start bit low, LSB first, one stop bit)."""
    tb = 1.0 / baud
    t = 2 * tb if t0 is None else t0
    pts = [(0, v)]
    level = 1
    for byte in data:
        bits = [0] + [(byte >> i) & 1 for i in range(8)] + [1]
        for b in bits:
            if b != level:
                pts.append((t, v * level))
                pts.append((t + edge, v * b))
                level = b
            t += tb
        t += tb          # one extra idle bit between frames
    return ' '.join('%.9g %.4g' % p for p in pts), t + 2 * tb


NET = """* UPSBridge rev E RS-232 line, baud {baud}
* ---- transmit: CH340C TXD (high level VCC - 0.6 V = 4.4 V minimum) -> ADM3251E TIN -> TOUT -> R3 -> D3 -> cable -> UPS RX
Vtxd txd 0 PWL({pwl_tx})
* ADM3251E TIN: worst-case high threshold 0.7 x VCC = 3.5 V.  Delay lumped into one RC of about
* 50 ns (the data sheet transmitter delay of 650 ns is represented by the slew stage below).
Biso iso1 0 V = 5.0*u(V(txd)-3.5)
Riso iso1 t1in 1k
Ciso t1in 0 50p
* ADM3251E driver: inverting, {vdrv} V open circuit, {rdrv} ohm, about 10 V/us slew
Bdrv d1 0 V = {vdrv}*(1 - 2*u(V(t1in)-2.5))
Rslew d1 d2 1k
Cslew d2 0 400p
Edrv d3 0 d2 0 1
Vdsn d3 d4 0
Rdrv d4 t1out {rdrv}
R3 t1out upsrx 100
* D3 SMAJ15CA, bidirectional: 16.7 V minimum breakdown, capacitance assumed (not from a data sheet)
Da3 upsrx m3 DZ15
Db3 0 m3 DZ15
Ccab1 upsrx 0 {ccab}
Rups upsrx 0 {rups}
Cups upsrx 0 100p
{fault_rx}

* ---- receive: UPS TX -> cable -> D2 -> R4 -> ADM3251E RIN -> ROUT -> CH340C RXD (direct)
Vutx utx0 0 PWL({pwl_rx})
* UPS driver: inverting RS-232 driver, {vups} V open circuit, 300 ohm
Bups u1 0 V = {vups}*(1 - 2*u(V(utx0)-1.65))
Rsl2 u1 u2 1k
Csl2 u2 0 400p
Eups u3 0 u2 0 1
Rupo u3 upstx 300
Ccab2 upstx 0 {ccab}
Da2 upstx m2 DZ15
Db2 0 m2 DZ15
.model DZ15 D(BV=16.7 IBV=1m RS=0.3 CJO={ctvs15})
R4 upstx r1in 100
Rrin r1in 0 {rrin}
Crin r1in 0 20p
* ADM3251E receiver: inverting, worst-case thresholds 2.4 V rising / 0.6 V falling, 5 V CMOS output
Brx r1q 0 V = 2.5*(1 - tanh(40*(V(r1in) - (0.6 + 1.8*V(r1out)/5.0))))
Rrx r1q r1out 2k
Crx r1out 0 30p
* straight to the CH340C RXD pin (10 pF pin and track; internal pull-up 150 uA typical)
R7 r1out rxd 1
Rpu rxd vpu 33k
Vpu vpu 0 5
Crxd rxd 0 10p
.options reltol=1e-4 method=gear
.tran {tstep} {tstop} 0 {tstep}
.end
"""

BASE = dict(vdrv=6.27, rdrv=300, ctvs15='300p', ccab='150p', rups='5k', rrin='5k',
            vups=8.0, fault_rx='')
VECS = ['v(txd)', 'v(t1out)', 'v(upsrx)', 'v(upstx)', 'v(r1in)', 'v(r1out)', 'i(vdsn)', 'v(utx0)', 'v(rxd)']


def edge_times(t, y, lo, hi):
    """Durations of the transitions between lo and hi (both directions)."""
    out = []
    above = y > hi
    below = y < lo
    state = 1 if above[0] else (-1 if below[0] else 0)
    tleave = None
    for i in range(1, len(t)):
        if state == 1 and not above[i]:
            tleave, state = t[i], 2
        elif state == -1 and not below[i]:
            tleave, state = t[i], -2
        elif state == 2 and below[i]:
            out.append(t[i] - tleave)
            state = -1
        elif state == -2 and above[i]:
            out.append(t[i] - tleave)
            state = 1
        elif state == 2 and above[i]:
            state = 1
        elif state == -2 and below[i]:
            state = -1
        elif state == 0:
            state = 1 if above[i] else (-1 if below[i] else 0)
    return out


def bits_ok(t, y, data, baud, t0, inverted_logic_level, rx_baud=None):
    """Sample a logic-level waveform mid-bit and compare with the sent bytes.

    The frames are sent at 'baud'.  The receiver runs at 'rx_baud' (default: the same) and
    resynchronises on every start bit, as a UART does."""
    tb = 1.0 / baud
    tr = 1.0 / (rx_baud or baud)
    tt = t0
    for byte in data:
        bits = [0] + [(byte >> i) & 1 for i in range(8)] + [1]
        for k, b in enumerate(bits):
            v = np.interp(tt + (k + 0.5) * tr, t, y)
            if (v > inverted_logic_level) != bool(b):
                return False
        tt += 11 * tb
    return True


def main():
    data = [0x55, 0x00, 0xFF, 0xA7]
    rows = []
    keep = {}
    cases = [
        ('9600 baud, nominal (5.7 V into 3 kohm)', 9600, {}),
        ('9600 baud, minimum driver swing (5.0 V into 3 kohm), 3 k load', 9600, dict(vdrv=5.5, rups='3k')),
        ('9600 baud, driver at 10 V open circuit', 9600, dict(vdrv=10.0)),
        ('9600 baud, heavy line: 3 k load, 1 nF TVS, 25 m cable', 9600, dict(rups='3k', ccab='1.25n', rrin='3k', ctvs15='1n')),
        ('9600 baud, weak UPS driver (5 V), 7 k receiver', 9600, dict(vups=5.0, rrin='7k')),
        ('9600 baud, strong UPS driver (15 V)', 9600, dict(vups=15.0)),
        ('115200 baud, nominal (margin check)', 115200, {}),
        ('9600 baud, CH340C clock 1.8 % fast (data sheet limit, -25 to 75 C)', 9600, dict(clk=1.018)),
        ('9600 baud, CH340C clock 1.8 % slow', 9600, dict(clk=0.982)),
        ('2400 baud, CH340C clock 1.8 % fast, heavy line', 2400, dict(clk=1.018, rups='3k', ccab='1.25n', rrin='3k', ctvs15='1n')),
        ('fault: UPS RX pin driven to +12 V through 300 ohm', 9600,
         dict(fault_rx='Vf fsrc 0 12\nRf fsrc upsrx 300')),
        ('fault: UPS RX pin driven to -12 V through 300 ohm', 9600,
         dict(fault_rx='Vf fsrc 0 -12\nRf fsrc upsrx 300')),
    ]
    for name, baud, ov in cases:
        p = dict(BASE)
        p.update(ov)
        clk = p.pop('clk', 1.0)                 # CH340C bit clock relative to the UPS (which is taken as exact)
        pwl, tstop = uart_pwl(data, baud)
        tb = 1.0 / baud
        pwl_tx, tstop_tx = uart_pwl(data, baud * clk, t0=2 * tb)
        p.update(baud=baud, pwl_tx=pwl_tx, pwl_rx=pwl, tstop='%.6g' % max(tstop, tstop_tx), tstep='%.3g' % (tb / 400))
        d, log = ngs.run(NET.format(**p), VECS)
        if not d:
            print('FAILED', name)
            print('\n'.join(log[-20:]))
            continue
        keep[name] = (d, baud)
        t = d['time']
        ux = d['v(upsrx)']
        hi, lo = ux.max(), ux.min()
        et = edge_times(t, ux, -3.0, 3.0)
        rin = d['v(r1in)']
        tx_ok = bits_ok(t, -ux, data, baud * clk, 2 * tb, 0.0, rx_baud=baud)    # at the UPS: mark is negative
        rx_ok = bits_ok(t, d['v(rxd)'], data, baud, 2 * tb, 2.3, rx_baud=baud * clk)   # CH340C high threshold 2.3 V
        rxd_hi = d['v(rxd)'].max()
        idrv = np.abs(d['i(vdsn)']).max() * 1e3
        rows.append((name, hi, lo, max(et) * 1e6 if et else float('nan'), rin.max(), rin.min(), tx_ok, rx_ok, idrv, rxd_hi))
        print('%-56s UPS RX pin %+.2f / %+.2f V  edge(+-3V) %.1f us  U2 RIN %+.2f / %+.2f V  tx bits %s  rx bits %s  driver I %.1f mA  RXD high %.2f V'
              % rows[-1])
    with open(os.path.join(OUT, 'signal_results.md'), 'w', encoding='utf8') as f:
        f.write('| Case | Level at UPS RX pin, space / mark (V) | Slowest edge through +/-3 V (us) | Level at U2 receiver input (V) | '
                'Bytes read correctly at UPS | Bytes read correctly at CH340C | Peak U2 driver current (mA) | High level at CH340C RXD (V) |\n|' + '---|' * 8 + '\n')
        for r in rows:
            f.write('| %s | %+.2f / %+.2f | %.1f | %+.2f / %+.2f | %s | %s | %.1f | %.2f |\n' % (
                r[0], r[1], r[2], r[3], r[4], r[5], 'yes' if r[6] else 'NO', 'yes' if r[7] else 'NO', r[8], r[9]))
    d, baud = keep['9600 baud, nominal (5.7 V into 3 kohm)']
    t = d['time']
    t1 = 24 / 9600.0
    ngs.plot(os.path.join(OUT, 'signal_9600.png'), 'RS-232 at 9600 baud, nominal: bytes 0x55 and 0x00', [
        dict(ylabel='to UPS, volts', t0=0, t1=t1, traces=[('CH340C TXD', t, d['v(txd)']), ('U2 TOUT', t, d['v(t1out)']),
                                                         ('UPS RX pin (J2 pin 7)', t, d['v(upsrx)'])],
             hlines=[(3.0, '+3 V'), (-3.0, '-3 V')]),
        dict(ylabel='from UPS, volts', t0=0, t1=t1, traces=[('UPS TX pin (J2 pin 1)', t, d['v(upstx)']), ('U2 RIN', t, d['v(r1in)']),
                                                           ('U2 ROUT (5 V)', t, d['v(r1out)']), ('CH340C RXD', t, d['v(rxd)'])],
             hlines=[(2.4, 'worst-case threshold 2.4 V'), (0.6, '0.6 V')]),
    ])
    d, baud = keep['9600 baud, heavy line: 3 k load, 1 nF TVS, 25 m cable']
    t = d['time']
    te = 3 / 9600.0
    ngs.plot(os.path.join(OUT, 'signal_edge.png'), 'First edges, heavy line case (3 k load, 1 nF TVS, 25 m cable)', [
        dict(ylabel='volts', t0=te - 60e-6, t1=te + 140e-6, tscale=1e6, tunit='us',
             traces=[('U2 TOUT', t, d['v(t1out)']), ('UPS RX pin', t, d['v(upsrx)'])], hlines=[(3.0, '+3 V'), (-3.0, '-3 V')]),
    ])
    d, baud = keep['fault: UPS RX pin driven to +12 V through 300 ohm']
    t = d['time']
    ngs.plot(os.path.join(OUT, 'signal_fault.png'), 'Fault: foreign +12 V driver (300 ohm) on the UPS RX pin', [
        dict(ylabel='volts', t0=0, t1=t1, traces=[('UPS RX pin', t, d['v(upsrx)']), ('U2 TOUT', t, d['v(t1out)'])],
             hlines=[(15.0, 'TOUT absolute maximum 15 V')]),
        dict(ylabel='driver current, A', t0=0, t1=t1, traces=[('I(U2 driver)', t, d['i(vdsn)'])]),
    ])


if __name__ == '__main__':
    main()
