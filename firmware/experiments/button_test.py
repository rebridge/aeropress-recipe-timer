# button_test.py
from machine import Pin
from inputs import Button
import time

led = Pin("LED", Pin.OUT)
btn = Button(12)

while True:
    if btn.pressed():
        led.toggle()
    time.sleep_ms(1)