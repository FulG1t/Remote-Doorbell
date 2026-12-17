from server import start_server, set_doorbell_number, get_address

set_doorbell_number(3)
start_server(doorbell_number=3, disconnect_on_exit=True)

# after start_server returns (e.g. after Ctrl-C):
print("Server was at", get_address())