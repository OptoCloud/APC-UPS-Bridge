| Case | VBUS peak at plug-in (V) | 5V_F (U2 VCC) peak (V) | +5V (CH340C) peak (V) | Cable current peak at plug-in (A) | 5V_F running (V) | 5V_F minimum after start (V) | Running current (mA) | Current in USB suspend (mA) | Converter starts / stops |
|---|---|---|---|---|---|---|---|---|---|
| nominal: 110 mA, 1 uH / 0.15 ohm cable | 4.97 | 4.95 | 4.93 | 3.52 | 4.95 | 4.95 | 120.1 | 113.1 | 1 / 0 |
| 145 mA (maximum with 3 kohm RS-232 load) | 4.97 | 4.94 | 4.92 | 3.52 | 4.93 | 4.93 | 155.1 | 148.1 | 1 / 0 |
| converter starts only at 4.5 V | 4.97 | 4.95 | 4.94 | 3.52 | 4.95 | 4.95 | 120.1 | 113.1 | 1 / 0 |
| VBUS 4.75 V, thin cable 1.5 uH / 0.6 ohm, 145 mA | 4.65 | 4.62 | 4.60 | 2.54 | 4.61 | 4.61 | 154.8 | 147.8 | 1 / 0 |
| VBUS 4.75 V, thin cable, 145 mA, start at 4.5 V | 4.66 | 4.63 | 4.61 | 2.54 | 4.61 | 4.61 | 154.8 | 147.8 | 1 / 0 |
| long cable 3 uH, VBUS 5.25 V | 5.31 | 5.30 | 5.19 | 3.09 | 5.19 | 5.19 | 120.3 | 113.4 | 1 / 0 |
| short cable 0.3 uH, VBUS 5.25 V | 5.23 | 5.21 | 5.19 | 4.01 | 5.21 | 5.21 | 120.3 | 113.4 | 1 / 0 |
| no USBLC6 clamp, 5.25 V, 1 uH | 5.22 | 5.20 | 5.18 | 3.70 | 5.20 | 5.20 | 120.3 | 113.4 | 1 / 0 |
| full-value capacitors (no bias derating) | 4.97 | 4.95 | 4.93 | 3.71 | 4.95 | 4.95 | 120.1 | 113.1 | 1 / 0 |
| heavily derated capacitors (C9+C16 = 4 uF), 145 mA, start at 4.5 V | 4.97 | 4.99 | 4.92 | 3.41 | 4.93 | 4.93 | 155.1 | 148.1 | 1 / 0 |
| R15 = 0.47 ohm, long cable 3 uH, VBUS 5.25 V | 5.51 | 5.58 | 5.26 | 3.58 | 5.19 | 5.19 | 120.3 | 113.4 | 1 / 0 |
| R15 = 2.2 ohm, long cable 3 uH, VBUS 5.25 V | 5.21 | 5.19 | 5.17 | 2.54 | 5.19 | 5.19 | 120.3 | 113.4 | 1 / 0 |
| WITHOUT R15 (bulk directly on 5V_F), nominal | 5.31 | 5.75 | 4.94 | 5.33 | 4.95 | 4.95 | 120.1 | 113.1 | 1 / 0 |
| WITHOUT R15, long cable 3 uH, VBUS 5.25 V | 5.96 | 6.16 | 5.48 | 4.29 | 5.19 | 5.19 | 120.3 | 113.4 | 1 / 0 |
| WITHOUT R15, short cable 0.3 uH, VBUS 5.25 V | 5.39 | 6.21 | 5.20 | 6.52 | 5.21 | 5.21 | 120.3 | 113.4 | 1 / 0 |
