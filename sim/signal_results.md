| Case | Level at UPS RX pin, space / mark (V) | Slowest edge through +/-3 V (us) | Level at U2 receiver input (V) | Bytes read correctly at UPS | Bytes read correctly at CH340C | Peak U2 driver current (mA) | High level at CH340C RXD (V) |
|---|---|---|---|---|---|---|---|
| 9600 baud, nominal (5.7 V into 3 kohm) | +5.81 / -5.81 | 0.6 | +7.41 / -7.41 | yes | yes | 5.2 | 5.00 |
| 9600 baud, minimum driver swing (5.0 V into 3 kohm), 3 k load | +4.85 / -4.85 | 0.7 | +7.41 / -7.41 | yes | yes | 4.2 | 5.00 |
| 9600 baud, driver at 10 V open circuit | +9.26 / -9.26 | 0.3 | +7.41 / -7.41 | yes | yes | 8.1 | 5.00 |
| 9600 baud, heavy line: 3 k load, 1 nF TVS, 25 m cable | +5.53 / -5.53 | 1.1 | +7.06 / -7.06 | yes | yes | 13.0 | 5.00 |
| 9600 baud, weak UPS driver (5 V), 7 k receiver | +5.81 / -5.81 | 0.6 | +4.73 / -4.73 | yes | yes | 5.2 | 5.00 |
| 9600 baud, strong UPS driver (15 V) | +5.81 / -5.81 | 0.6 | +13.89 / -13.89 | yes | yes | 5.2 | 5.00 |
| 115200 baud, nominal (margin check) | +5.81 / -5.81 | 0.5 | +7.41 / -7.41 | yes | yes | 5.2 | 5.00 |
| 9600 baud, CH340C clock 1.8 % fast (data sheet limit, -25 to 75 C) | +5.81 / -5.81 | 0.5 | +7.41 / -7.41 | yes | yes | 5.2 | 5.00 |
| 9600 baud, CH340C clock 1.8 % slow | +5.81 / -5.81 | 0.5 | +7.41 / -7.41 | yes | yes | 5.2 | 5.00 |
| 2400 baud, CH340C clock 1.8 % fast, heavy line | +5.53 / -5.53 | 1.1 | +7.06 / -7.06 | yes | yes | 13.0 | 5.00 |
| fault: UPS RX pin driven to +12 V through 300 ohm | +9.23 / +4.03 | nan | +7.41 / -7.41 | NO | yes | 25.8 | 5.00 |
| fault: UPS RX pin driven to -12 V through 300 ohm | -4.03 / -9.23 | nan | +7.41 / -7.41 | NO | yes | 25.8 | 5.00 |
