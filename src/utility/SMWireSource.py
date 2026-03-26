import numpy as np
if True:
    from utility import SMWiredPy
else:
    import SMWiredPy

class SMWireSource(object):
    def __init__(self) -> None:
        self.COM = None
        self.Mac = None
        self.AcqConnectStatus = False
        self.AccelerometerRange = "16G"
        self.SampleSize = 800
        self.WiredNetwork = None
        self.SimulatorFlag = False
        pass

    def AcqConnect(self):
        if self.WiredNetwork is not None:
            print("Device was setted!".upper())
        self.WiredNetwork = SMWiredPy.SMWired(port=self.COM, configure_network='auto', max_device_number=1)
        if self.WiredNetwork._SMWired__ser.is_open:
            self.AcqConnectStatus = True
        else:
            print("Open Com port failure!".upper())
            self.WiredNetwork is None
        pass

    def AcqDisconnect(self):
        pass

    def getAcqInfo(self):
        if self.AcqConnectStatus:
            self.Devices = self.WiredNetwork.get_available_devices()
            for device in self.Devices:
                print("Version of '%s' is %s"%(device, self.WiredNetwork.get_version(device)))
            pass
        return self.Devices

    def getAccData(self):
        if self.AcqConnectStatus:
            MeasurementResult = self.WiredNetwork.measure(self.Mac, self.AccelerometerRange, self.SampleSize, self.SampleSize)
            # print(self.x, self.y, self.z)
            return np.array(MeasurementResult)
        else:
            print("Get data is not ready!")
            return None
    pass


if __name__ == '__main__':
    import datetime
    import time

    smwiresource = SMWireSource()
    smwiresource.COM = "COM3"
    smwiresource.Mac = "CA:B8:31:00:00:59"
    smwiresource.SampleSize = 12800
    smwiresource.AcqConnect()
    # time.sleep(10)

    if False:
        for _ in range(3):
            acq_data = smwiresource.getAccData()
            print(datetime.datetime.now())
            print(len(acq_data), len(acq_data[0]))
            pass
        time.sleep(1)

    else:
        count = 0
        while count <= 1000000:
            for _ in range(3):
                acq_data = smwiresource.getAccData()
                print(datetime.datetime.now())
                print(len(acq_data), len(acq_data[0]))
                pass
            time.sleep(1)
            count += 1
            pass