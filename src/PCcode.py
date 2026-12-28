import time
import serial
import pyvjoy

COM_POORT = "COM12"
BAUDRATE = 115200

joystick = pyvjoy.VJoyDevice(1)

ser = serial.Serial()
ser.port = COM_POORT
ser.baudrate = BAUDRATE
ser.timeout = 0.2
ser.dtr = False
ser.rts = False
ser.open()
ser.reset_input_buffer()

print(f"Luisteren op {COM_POORT} ({BAUDRATE} baud)...")

def schaal_naar_vjoy(waarde_0_4095):
    waarde = max(0, min(4095, waarde_0_4095))
    return int((waarde / 4095.0) * 32767) + 1

buffer = ""
teller = 0
laatste_print = time.time()
laatste_waarschuwing = 0.0

try:
    while True:
        ruw = ser.read(ser.in_waiting or 1)
        if not ruw:
            continue

        buffer += ruw.decode("utf-8", errors="ignore")

        if "\n" not in buffer:
            if len(buffer) > 256:
                print(f"Geen regeleinde (\\n) ontvangen! Ruw stukje: {buffer[:60]!r}")
                buffer = ""
            continue

        regels = buffer.split("\n")
        buffer = regels[-1]  # Bewaar eventueel onvolledig laatste stukje

        laatste_xy = None
        for r in regels[:-1]:
            regel = r.strip()
            if not regel:
                continue

            if not regel.startswith("J:") or "," not in regel:
                nu = time.time()
                if nu - laatste_waarschuwing >= 1.0:
                    laatste_waarschuwing = nu
                    print(f"Onverwacht formaat (verwacht 'J:x,y'): {regel!r}")
                continue

            try:
                x_str, y_str = regel[2:].split(",", 1)
                laatste_xy = (int(x_str), int(y_str))
                teller += 1
            except ValueError:
                continue

        if laatste_xy is None:
            continue

        x_val, y_val = laatste_xy
        vx = schaal_naar_vjoy(x_val)
        vy = schaal_naar_vjoy(y_val)

        ok_x = joystick.set_axis(pyvjoy.HID_USAGE_X, vx)
        ok_y = joystick.set_axis(pyvjoy.HID_USAGE_Y, vy)

        nu = time.time()
        dt = nu - laatste_print
        if dt >= 0.5:
            hz = teller / dt
            print(f"{hz:5.1f} Hz | X: {x_val:4d} (vJoy {vx:5d}, ok={ok_x}) | Y: {y_val:4d} (vJoy {vy:5d}, ok={ok_y})")
            teller = 0
            laatste_print = nu

except KeyboardInterrupt:
    print("\nGestopt.")
finally:
    ser.close()