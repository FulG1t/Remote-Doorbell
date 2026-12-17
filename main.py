from connect import connect
import micro as mc
from time import sleep 
from database import add_doorbell_number
from server import start_server, set_doorbell_number, get_address

def main():
    connect()
    PB1,BSel1,BSel2,BSel3,BSel4,LedG,LedR= mc.pinMode()
    while True:
        sleep(0.1)
        if(PB1.value()):
            doorbell_number_pressed = mc.readSelecter(BSel1,BSel2,BSel3,BSel4)
            set_doorbell_number(doorbell_number_pressed)
            print(doorbell_number_pressed)
            request = add_doorbell_number(doorbell_number_pressed)
            print(request)
        start_server(doorbell_number=doorbell_number_pressed, disconnect_on_exit=True)
main()