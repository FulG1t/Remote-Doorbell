from machine import Pin
from time import sleep 
import network
import socket
import requests
import rp2
import sys
from secrets import WLAN_SSID, WLAN_PASSWORD, API_TOKEN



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


def write_to_database(dataToSend):
    url="https://eu-central-1-1.aws.cloud2.influxdata.com/api/v2/write?org=University%20of%20Oulu&bucket=doorbell-data&precision=s" 
    headers = {
        'Authorization' : 'Token ' + API_TOKEN,
        'Content-Type' : 'text/plain; charset=utf-8'
        }
    r = requests.post(url, data=dataToSend, headers=headers)
    print("request status: ", r.status_code)
    if r.status_code != 204:
        print(r.text)
    r.close()

ip = connect()

def add_doorbell_number(doorBellNumber, min_doorbell=0, max_doorbell=9):
    '''
    Adds an integer value between min_doorbell and max_doorbell to the influxDB cloud
    '''
    # Type checking
    if not (isinstance(min_doorbell, int) and isinstance(max_doorbell, int)) and isinstance(doorBellNumber, int):
        raise TypeError('min_doorbell, max_doorbell and doorBellNumber must be integers')

    # The selected Doorbell must be between min_doorbell and max_doorbell
    if not (min_doorbell <= doorBellNumber <= max_doorbell):
        raise ValueError('Number must be between {} and {}'.format(min_doorbell, max_doorbell))

    # Measurement is doorbellsystem, data is doorbellNumber
    write_to_database('doorbellsystem door_bell={}i'.format(doorBellNumber))

