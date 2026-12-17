import requests
from secrets_data import API_TOKEN

def write_to_database(dataToSend):
    url="https://eu-central-1-1.aws.cloud2.influxdata.com/api/v2/write?org=University%20of%20Oulu&bucket=doorbell-data&precision=s" 
    headers = {
        'Authorization' : 'Token ' + API_TOKEN,
        'Content-Type' : 'text/plain; charset=utf-8'
        }
    r = requests.post(url, data=dataToSend, headers=headers)
    status_code = r.status_code
    r.close()
    return status_code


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
    return write_to_database('doorbellsystem door_bell={}i'.format(doorBellNumber))
