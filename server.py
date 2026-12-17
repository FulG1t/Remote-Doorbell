# server.py — HTTP control server for the doorbell with temporary WiFi (To be changed with common file).
# Prints connection status and address. Call start_server(doorbell_number)
# from another file. Open / Ignore buttons directly set the LED pins.
# After a click, the user sees a plain confirmation page (no buttons)
# so only one interaction is possible per request.

import socket
import network
from time import sleep
from machine import Pin
import micro as mc

from secrets import WLAN_SSID, WLAN_PASSWORD

#TO BE CHANGED
LedG = Pin(21, Pin.OUT)   # green LED  -> Open
LedR = Pin(22, Pin.OUT)   # red   LED  -> Ignore


_doorbell_number = 0
_wlan = None
_server_ip = None


def set_doorbell_number(n):
    """Update the number shown on the HTML page."""
    global _doorbell_number
    _doorbell_number = n


# Temporary WiFi
def wifi_connect(timeout=10):
    global _wlan
    _wlan = network.WLAN(network.STA_IF)
    _wlan.active(True)

    if _wlan.isconnected():
        ip = _wlan.ifconfig()[0]
        print("[WIFI] Already connected — IP:", ip)
        return ip

    print("[WIFI] Connecting to SSID:", WLAN_SSID)
    _wlan.connect(WLAN_SSID, WLAN_PASSWORD)

    for _ in range(timeout * 2):
        if _wlan.isconnected():
            ip = _wlan.ifconfig()[0]
            print("[WIFI] Connected — IP:", ip)
            return ip
        sleep(0.5)

    print("[WIFI] Connection FAILED after", timeout, "s")
    return None


def wifi_disconnect():
    global _wlan
    if _wlan is not None:
        try:
            _wlan.disconnect()
            _wlan.active(False)
            print("[WIFI] Disconnected")
        except Exception as e:
            print("[WIFI] Disconnect error:", e)
        _wlan = None


def wifi_status():
    global _wlan
    if _wlan is None:
        return {"connected": False, "ip": None, "ssid": None}
    return {
        "connected": _wlan.isconnected(),
        "ip": _wlan.ifconfig()[0] if _wlan.isconnected() else None,
        "ssid": WLAN_SSID,
    }


# HTML pages
def _page_html():
    """Main page: apartment number + Open / Ignore buttons."""
    return f"""<!DOCTYPE html>
<html><head><meta charset='utf-8'><title>Doorbell</title>
<style>
 body {{ font-family: sans-serif; text-align: center; margin-top: 40px; }}
 .num {{ font-size: 48px; font-weight: bold; }}
 button {{ font-size: 22px; padding: 14px 36px; margin: 16px; border: none;
           border-radius: 8px; cursor: pointer; }}
 #open   {{ background: #2ecc71; color: white; }}
 #ignore {{ background: #e74c3c; color: white; }}
</style></head>
<body>
 <h1>Doorbell</h1>
 <div class='num'>{_doorbell_number}</div>
 <p>Someone is at the door. What do you want to do?</p>
 <a href='/decision/open'><button id='open'>Open</button></a>
 <a href='/decision/ignore'><button id='ignore'>Ignore</button></a>
</body></html>"""


def _result_html(title, message):
    """Plain confirmation page — no buttons, one interaction per request."""
    return f"""<!DOCTYPE html>
<html><head><meta charset='utf-8'><title>{title}</title>
<style>
 body {{ font-family: sans-serif; text-align: center; margin-top: 40px; }}
 h1 {{ font-size: 32px; }}
 p  {{ font-size: 18px; color: #555; }}
</style></head>
<body>
 <h1>{title}</h1>
 <p>{message}</p>
 <p>You can close this page.</p>
</body></html>"""

# Router
def _handle_request(req):
    if "GET /decision/open" in req:
        mc.doorOpen(LedG)
        print("[HTTP] OPEN   -> LED green ON,  LED red OFF")
        return "200 OK", "text/html", _result_html(
            "Door opened", "The green LED is on.")

    if "GET /decision/ignore" in req:
        mc.doorClose(LedR)
        print("[HTTP] IGNORE -> LED red ON,    LED green OFF")
        return "200 OK", "text/html", _result_html(
            "Ignored", "The red LED is on.")

    if "GET /doorbell.json" in req:
        return "200 OK", "application/json", \
            '{{"doorbell": {}}}'.format(_doorbell_number)

    if "GET / " in req or "GET /index" in req:
        return "200 OK", "text/html", _page_html()

    return "404 Not Found", "text/plain", "not found"


# Server
def start_server(doorbell_number=0, port=80, timeout=0.2,
                 wifi_timeout=10, disconnect_on_exit=False):
    global _doorbell_number, _server_ip
    _doorbell_number = doorbell_number

    ip = wifi_connect(timeout=wifi_timeout)
    if ip is None:
        print("[SERVER] Aborted — no WiFi")
        return

    _server_ip = ip

    addr = socket.getaddrinfo('0.0.0.0', port)[0][-1]
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(addr)
    s.listen(2)
    s.settimeout(timeout)

    print("=" * 50)
    print("[SERVER] Status : RUNNING")
    print("[SERVER] Address: http://{}:{}".format(ip, port))
    print("[SERVER] Apartment number:", _doorbell_number)
    print("[SERVER] WiFi   : connected (SSID: {})".format(WLAN_SSID))
    print("=" * 50)

    try:
        while True:
            try:
                cl, client_addr = s.accept()
                req = cl.recv(1024).decode("utf-8", "ignore")
                status, ctype, body = _handle_request(req)
                
                
                
                resp = ("HTTP/1.1 {}\r\nContent-Type: {}\r\n"
                        "Content-Length: {}\r\nConnection: close\r\n\r\n{}"
                        .format(status, ctype, len(body), body))
                cl.send(resp.encode())
                cl.close()
            except OSError:
                pass
            except Exception as e:
                print("[SERVER] handler error:", e)
                try:
                    cl.close()
                except Exception:
                    pass
    finally:
        try:
            s.close()
        except Exception:
            pass
        print("[SERVER] Status : STOPPED")
        if disconnect_on_exit:
            wifi_disconnect()


def stop_wifi():
    wifi_disconnect()


def get_address():
    if _server_ip is None:
        return None
    return "http://{}:80".format(_server_ip)