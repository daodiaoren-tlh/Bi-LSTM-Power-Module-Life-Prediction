import snap7

class PLCInterface:
    def __init__(self, ip):
        self.plc = snap7.client.Client()
        self.plc.connect(ip, 0, 1)
    
    def read_sensor_data(self):
        data = self.plc.db_read(1, 0, 64)
        return self._parse_data(data)