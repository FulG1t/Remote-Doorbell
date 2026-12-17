from machine import Pin
from time import sleep 
import network
import rp2
import sys
from secrets_data import WLAN_SSID, WLAN_PASSWORD

def connect():
    led = Pin("LED", Pin.OUT) 
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WLAN_SSID, WLAN_PASSWORD)
    while wlan.isconnected() == False:
        if rp2.bootsel_button() == 1:
            sys.exit()
        print('Waiting for connection...')
        led.on()
        sleep(0.5)
        led.off()
        sleep(0.5)
    ip = wlan.ifconfig()[0]
    print(f'Connected on {ip}')
    return ip