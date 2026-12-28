import time
from machine import Pin, ADC

# ==========================================================
# POTMETERBEREIK (uit je eerdere opzet; pas zo nodig aan)
# ==========================================================
X_MIN = 0
X_MAX = 3280
Y_MIN = 400
Y_MAX = 2700

INVERT_INPUT_X = False
INVERT_INPUT_Y = False

ALPHA = 0.35          # Filter tegen ruis (0.1 = heel vloeiend, 1.0 = geen filter)
INTERVAL_MS = 10      # 10 ms = 100 Hz update-snelheid

# ==========================================================
# PINNEN INSTELLEN (ADC1)
# ==========================================================
pot_x = ADC(Pin(34))
pot_y = ADC(Pin(35))
pot_x.atten(ADC.ATTN_11DB)
pot_y.atten(ADC.ATTN_11DB)

def schaal_naar_4095(waarde, min_val, max_val):
    begrensd = max(min_val, min(max_val, waarde))
    return int(((begrensd - min_val) / (max_val - min_val)) * 4095)

glad_x = float(pot_x.read())
glad_y = float(pot_y.read())

while True:
    ruw_x = pot_x.read()
    ruw_y = pot_y.read()

    if INVERT_INPUT_X:
        ruw_x = (X_MIN + X_MAX) - ruw_x
    if INVERT_INPUT_Y:
        ruw_y = (Y_MIN + Y_MAX) - ruw_y

    glad_x = (ALPHA * ruw_x) + ((1.0 - ALPHA) * glad_x)
    glad_y = (ALPHA * ruw_y) + ((1.0 - ALPHA) * glad_y)

    x_out = schaal_naar_4095(glad_x, X_MIN, X_MAX)
    y_out = schaal_naar_4095(glad_y, Y_MIN, Y_MAX)

    # Stuurt over dezelfde USB-poort naar je pc
    print(f"J:{x_out},{y_out}")

    time.sleep_ms(INTERVAL_MS)