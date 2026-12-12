"""Routing plan: net order, pad order and widths for route.py."""


def run(R):
    r = R.route_net
    # ground pads in the tightest spots get their plane via first, while there is still room for it
    # C19 to D1 pin 5 (VBUS) first: top layer only, under the diode body between its two pad rows
    r('/VBUS', ['D1.5', 'C19.1'], allow_via=False, fresh=True)
    r('/VBUS', ['C19.1', 'J1.1'], fresh=True, allow_via=False)       # socket pin -> C19 -> D1 on top
    # --- supply pads that drop into a power island on inner layer 2: a short straight stub to a via beside the pad
    R.via_at('/VBUS', 'C18.1', 17.85, 1.25, 0.4)
    R.via_at('+5V', 'R14.2', 17.8, 6.65, 0.4)
    R.via_at('+5V', 'C5.1', 22.75, 23.85, 0.4)
    R.via_at('/5V_SW', 'C9.1', 27.25, 11.2, 0.4)
    R.via_at('/5V_SW', 'U5.5', 27.65, 21.9, 0.4)
    EARLY_GND = ('D1', 'C3', 'C4', 'C19')
    R.ground_vias('GND', only=EARLY_GND)
    # --- USB data path (short, pin-constrained nets first)
    r('Net-(J1-D-)', ['J1.2', 'D1.3'])
    r('Net-(J1-D+)', ['J1.3', 'D1.1'])
    r('/USB_DM', ['D1.4', 'C4.1', 'R2.1'])
    r('/USB_DP', ['D1.6', 'C3.1', 'R1.1'])
    r('Net-(U1-USBDM)', ['U1.12', 'R2.2'])
    r('Net-(U1-USBDP)', ['U1.11', 'R1.2'])
    # --- U2 logic side: short pin-to-part nets first
    r('/5V_SW', ['U5.5', 'C17.1'], fresh=True)
    r('+5V', ['C5.1', 'U1.15'], fresh=True)
    r('+3V3', ['C6.1', 'U1.14', 'U1.13'])
    r('/RXD_5V', ['U2.8', 'R7.2'])
    r('/TXD_5V', ['U2.9', 'U5.4'])
    r('Net-(R11-Pad2)', ['R11.2', 'R12.1'])
    # --- soft-start switch
    r('Net-(Q1-G)', ['Q1.1', 'R8.2', 'C20.2', 'R9.1'])
    r('Net-(JP1-B)', ['Q2.3', 'R9.2', 'JP1.2'])
    r('/SLEEP_N', ['Q2.1', 'R10.1', 'U1.19'], via_cost=40)        # the long hop to U1 goes straight across the back
    # --- UART between the FT231X and the buffer / divider
    r('/UART_TXD', ['U5.2', 'R6.2', 'U1.20'])
    r('/UART_RXD', ['R7.1', 'R11.1', 'U1.4'])
    # --- U2 RS-232 side: charge pump capacitors right at the pins
    r('Net-(U2-V+)', ['U2.19', 'C11.2'])
    r('Net-(U2-C1+)', ['U2.18', 'C12.1'])
    r('Net-(U2-C1-)', ['U2.17', 'C12.2'])
    r('Net-(U2-C2+)', ['U2.14', 'C13.1'])
    r('Net-(U2-C2-)', ['U2.13', 'C13.2'])
    r('Net-(U2-V-)', ['U2.12', 'C14.1'])
    r('/VISO', ['U2.20', 'C11.1', 'C10.1', 'C15.1'], width=0.4)
    # --- RS-232 lines: jack pin -> TVS -> test point -> series resistor -> U2
    r('/UPS_RX', ['J2.7', 'D3.1', 'TP2.1', 'R3.2'], width=0.4)
    r('/UPS_TX', ['J2.1', 'D2.1', 'TP1.1', 'R4.2'], width=0.4)
    r('/RS232_TX', ['U2.16', 'R3.1'])
    r('/RS232_RX', ['U2.15', 'R4.1'])
    # --- supplies
    r('+3V3', ['C6.1', 'U1.13', 'U1.14', 'R6.1', 'U1.3'])
    r('/VBUS', ['C18.1', 'FB1.1'], width=0.4, fresh=True)      # filter input; fed from the socket pin through In2
    r('+5V', ['R14.2', 'C1.1', 'C2.1'], width=0.4, fresh=True)
    r('/5V_SW', ['C9.1', 'C8.1', 'C7.1', 'U2.3', 'U2.2', 'C16.1', 'Q1.3', 'R5.1'], width=0.4, fresh=True)
    r('/5V_F', ['FB1.2', 'R14.1', 'Q1.2', 'R8.1', 'C20.1'], width=0.4)
    r('Net-(D4-A)')
    # --- grounds: explicit surge return from the TVS diodes to the jack ground pin, then plane vias
    r('ISO_GND', ['J2.6', 'D3.2', 'D2.2'], width=0.4)
    R.ground_vias('ISO_GND')
    R.ground_vias('GND', skip=EARLY_GND)
