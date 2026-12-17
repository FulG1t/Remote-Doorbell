    from connect import connect
    import micro as mc
    from time import sleep 
    from database import add_doorbell_number
    from server import start_server, set_doorbell_number, get_address

    from machine import Pin, PWM



    def main():
        #connect()

        PB1,BSel1,BSel2,BSel3,BSel4,a,b = mc.pinMode()
        LedG = Pin(21,Pin.OUT)
        LedR = Pin(22,Pin.OUT)
        while True:
            sleep(0.1)
            if(PB1.value()):
                doorbell_number_pressed = mc.readSelecter(BSel1,BSel2,BSel3,BSel4)
                #set_doorbell_number(doorbell_number_pressed)
                print(doorbell_number_pressed)
                #request = add_doorbell_number(doorbell_number_pressed)
                print(request)
            #start_server(doorbell_number=doorbell_number_pressed, disconnect_on_exit=True)
            if(True):
                
                print("test")
                LedG.value(1)
                #mc.doorOpen()
                sleep(1)
                LedG.value(0)
                    
            if(True):
                print("van")
                LedR.value(1)
                #mc.doorOpen()
                sleep(1)
                LedR.value(0)
    main()
