# importing necessary modules
from machine import Pin, PWM
from time import sleep


def pinMode():
    led_external = Pin(0, mode=Pin.OUT)
    PB1 = Pin(14, Pin.IN,Pin.PULL_DOWN)
    
    BSel1 = Pin(2,Pin.IN,Pin.PULL_DOWN)
    BSel2 = Pin(3,Pin.IN,Pin.PULL_DOWN)
    BSel3 = Pin(4,Pin.IN,Pin.PULL_DOWN)
    BSel4 = Pin(5,Pin.IN,Pin.PULL_DOWN)

    LedG = Pin(21,Pin.OUT)
    LedR = Pin(22,Pin.OUT)
    return PB1, BSel1, BSel2,BSel3,BSel4, LedG, LedR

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


def readSelecter(BSel1,BSel2,BSel3,BSel4):
    bit1 = BSel1.value()*1
    bit2 = BSel2.value()*2
    bit3 = BSel3.value()*4
    bit4 = BSel4.value()*8
    #print(bit1,bit2,bit3,bit4)
    s = bit1+bit2+bit3+bit4
    return s

#main 
PB1, BSel1, BSel2,BSel3,BSel4, LedG, LedR = pinMode()
while True:
    if(PB1.value()):
        r= readSelecter(BSel1,BSel2,BSel3,BSel4)
        print(r)
    if(True):
        doorOpen()
    else:
        doorClose()
        
sleep(0.1)


