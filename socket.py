import socket
import network
from machine import Pin, ADC
from time import sleep, ticks_ms
import requests
from secrets import WLAN_SSID, WLAN_PASSWORD, API_TOKEN

# --- Output device (example: onboard LED + external relay) ---
led = Pin("LED", Pin.OUT)
relay = Pin(15, Pin.OUT)          # example output pin
state = {"led": 0, "relay": 0}

# --- Sensor (example: onboard temp sensor on ADC4) ---
sensor_temp = ADC(4)
CONVERSION_FACTOR = 3.3 / 65535

def read_sensor():
    raw = sensor_temp.read_u16() * CONVERSION_FACTOR
    celsius = 27 - (raw - 0.706) / 0.001721
    return round(celsius, 2)

def connect():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(WLAN_SSID, WLAN_PASSWORD)
    while not wlan.isconnected():
        print("Waiting for connection...")
        sleep(0.5)
    ip = wlan.ifconfig()[0]
    print(f"Connected on {ip}")
    return ip

def write_to_database(dataToSend):
    url = ("https://eu-central-1-1.aws.cloud2.influxdata.com/api/v2/write"
           "?org=University%20of%20Oulu&bucket=get-started&precision=s")
    headers = {
        'Authorization': 'Token ' + API_TOKEN,
        'Content-Type': 'text/plain; charset=utf-8'
    }
    try:
        r = requests.post(url, data=dataToSend, headers=headers)
        print("influx status:", r.status_code)
        r.close()
    except Exception as e:
        print("influx error:", e)

def handle_request(req_str):
    """Return (status_line, body) for a raw HTTP request string."""
    # Very small router — sufficient for a control server
    if "GET /led/on" in req_str:
        led.on(); state["led"] = 1
        return "200 OK", '{"led":1}'
    if "GET /led/off" in req_str:
        led.off(); state["led"] = 0
        return "200 OK", '{"led":0}'
    if "GET /relay/on" in req_str:
        relay.on(); state["relay"] = 1
        return "200 OK", '{"relay":1}'
    if "GET /relay/off" in req_str:
        relay.off(); state["relay"] = 0
        return "200 OK", '{"relay":0}'
    if "GET /status" in req_str:
        return "200 OK", '{"led":%d,"relay":%d,"temp":%s}' % (
            state["led"], state["relay"], read_sensor())
    if "GET / " in req_str or "GET /index" in req_str:
        # tiny control page for the browser
        html = ("<html><body><h1>Pico W Control</h1>"
                "<a href='/led/on'>LED ON</a> | <a href='/led/off'>LED OFF</a><br>"
                "<a href='/relay/on'>Relay ON</a> | <a href='/relay/off'>Relay OFF</a><br>"
                "<a href='/status'>Status</a></body></html>")
        return "200 OK", html
    return "404 Not Found", '{"error":"not found"}'

def serve_forever(ip):
    addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(2)
    s.settimeout(1.0)               # <-- key: don't block forever
    print("HTTP control server on http://%s/" % ip)

    last_post = ticks_ms()
    while True:
        # ---- handle any pending HTTP request ----
        try:
            cl, client_addr = s.accept()
            req = cl.recv(1024).decode("utf-8", "ignore")
            status, body = handle_request(req)
            ctype = "text/html" if body.startswith("<") else "application/json"
            cl.send("HTTP/1.1 %s\r\nContent-Type: %s\r\nConnection: close\r\n\r\n%s"
                    % (status, ctype, body))
            cl.close()
        except OSError:
            pass                    # timeout — no client, just continue

        # ---- periodic sensor -> InfluxDB write (every 10 s) ----
        if ticks_ms() - last_post > 10_000:
            t = read_sensor()
            write_to_database("pico,location=lab temp=%s" % t)
            last_post = ticks_ms()

ip = connect()
serve_forever(ip)