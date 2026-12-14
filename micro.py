# importing necessary modules
from machine import Pin
from machine import PWM
from time import sleep


def pinModeSelect():
    led_external = Pin(0, mode=Pin.OUT)
    PB1 = Pin(14, Pin.IN,Pin.PULL_DOWN)
    
    BSel1 = Pin(2,Pin.IN,Pin.PULL_DOWN)
    BSel2 = Pin(3,Pin.IN,Pin.PULL_DOWN)
    BSel3 = Pin(4,Pin.IN,Pin.PULL_DOWN)
    BSel4 = Pin(5,Pin.IN,Pin.PULL_DOWN)

    LedG = Pin(21,Pin.OUT)
    LedR = Pin(22,Pin.OUT)

def doorOpen():
    LedG.value(1)
    pwm = PWM(Pin(16), freq=500, duty_u16=32768) 
    sleep(1)
    pwm.deinit()
    LedG.value(0)

    
def doorClose():
    LedR.value(1)
    pwm = PWM(Pin(16), freq=500, duty_u16=32768) 
    sleep(1)
    pwm.deinit()
    LedR.value(0)   


def readSelecter():
    bit1 = BSel1.value()*1
    bit2 = BSel2.value()*2
    bit3 = BSel3.value()*4
    bit4 = BSel4.value()*8
    #print(bit1,bit2,bit3,bit4)
    s = bit1+bit2+bit3+bit4
    return s

try:
    i = 0
    pinModeSelect()
    
    while True:
        # .toggle() reverses the state of the led object
        test = PB1.value() 
        print(i, " = ",test)
        i= i+1
        if(PB1.value()):
            led.value(1)
            print(readSelecter())
        if(True):
            doorOpen()
        else:
            doorClose()
        
        sleep(1)

except KeyboardInterrupt:
    print("Exiting")

# setting the led off in case the last toggle() leaves it on
# if the led is left on when the program terminates, it remains on until the board is rest or loses power.
finally:
    led.low()
