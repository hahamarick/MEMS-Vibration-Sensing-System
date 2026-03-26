from PyQt5 import QtWidgets, QtWidgets, QtCore
from PyQt5.QtWidgets import QMainWindow
from ui.Ui_MainWindow import Ui_MainWindow
from random import randint
from utility.Vibration import *
from utility.Configure import Configure
from utility.SMWireSource import SMWireSource
from utility.TDMSSource import TDMSSource
import queue
import datetime
import time
import os


acq_data = dict()
acq_device = SMWireSource()
tdms = TDMSSource()


class WorkThread(QtCore.QThread):
    def __init__(self):
        super().__init__()
        self._isRunning = True

    def run(self):
        print("acq_data run")
        global acq_data            
        self.dt = datetime.datetime.now()
        while True and self._isRunning:
            if True:
                acq_data = gene_acq_data(acq_device.sampling_frequency)
                # t = list(range(1024))
                # x = gene_signal(sampling_rate=self.sampling_rate
                # , amp=1, freq=randint(5, 20))
                # y = gene_signal(sampling_rate=self.sampling_rate, amp=1, freq=randint(5, 20))
                # z = gene_signal(sampling_rate=self.sampling_rate, amp=1, freq=randint(5, 20))
                time.sleep(0.1)        
                pass
            else:
                if acq_device.acq_connect_status:
                    print("get data failure!".upper())
                waveform = acq_device.get_acc_data()
                t = list(range(len(waveform[0])))
                x = waveform[0] - np.mean(waveform[0])
                y = waveform[1] - np.mean(waveform[1])
                z = waveform[2] - np.mean(waveform[2])
                acq_data = {"t":t, "x":x, "y":y, "z":z}
                time.sleep(0.2)
                pass
            # self.save_record()
        pass

    def save_record(self):
        if tdms.FileName is not None:   
            print("save_record")         
            tdms.write_tmds_data(acq_data)
            pass
        pass

    def stop(self):
            self._isRunning = False


class Main(QMainWindow, Ui_MainWindow):
    def __init__(self, parent=None):
        super(Main, self).__init__(parent)
        self.setupUi(main_window)
        self.pushButton.clicked.connect(self.start_acq)
        self.pushButton_2.clicked.connect(self.stop_acq)
        ## ---- setting timer ---- ##
        self.main_timer = QtCore.QTimer()
        self.main_timer.timeout.connect(self.main_loop)
        ## ---- setting queue ---- ##
        self.q = queue.Queue()
        ## ---- read xml ---- ##
        self.config = Configure(XmlFileName="config.xml")
        ## ---- setting acq thread ---- ##
        self.thread = WorkThread()


    def start_acq(self):
        print("start_acq")
        # # # global acq_device
        # # # ## ---- setting acq device ---- ##
        # # # acq_device.COM = self.config.SensorConnection['COM']
        # # # acq_device.mac = self.config.SensorConnection['MAC']
        # # # acq_device.accelerometer_range = self.comboBox_accelemeter_ragne.currentText()      
        # # # acq_device.sampling_frequency = int(self.comboBox_sampling_rate.currentText())
        # # # acq_device.sample_size = int(self.comboBox_sampling_rate.currentText())
        # # # print("debug 1")

        # # # if not acq_device.acq_connect_status or True:
        # # #     try:
        # # #         acq_device.acq_connect()
        # # #         print("debug 3")
        # # #         print("connect accelemeter success!".upper())
        # # #     except:
        # # #         print("connect accelemeter failure!".upper())
        # # #     pass
        # # # print("debug 2")


        tdms.FileName = os.path.join(self.config.Record['RecodeFolderPath'], datetime.datetime.now().strftime('%Y%m%d%H%M%S') + '.tdms')

        self.WidgetTimeWaveform.start_plot()
        self.WidgetSpectrumform.start_plot()
        self.main_timer.start(100)
        self.thread.start()
        self.thread._isRunning = True
        pass

    def stop_acq(self):     
        self.thread.stop()

        tdms.FileName = None
        self.WidgetTimeWaveform.stop_plot()
        self.WidgetSpectrumform.stop_plot()
        self.main_timer.stop()
        pass

    def update_data(self):
        global acq_data
        if not acq_data :
            print("acq data is empty!".upper())
        else:
            try :
                self.WidgetTimeWaveform.t = acq_data["t"]
                self.WidgetTimeWaveform.x = acq_data["x"]
                self.WidgetTimeWaveform.y = acq_data["y"]
                self.WidgetTimeWaveform.z = acq_data["z"]

                fft_size = len(acq_data["t"])
                f, ax = fft_cal(acq_data["x"], fft_size)
                f, ay = fft_cal(acq_data["y"], fft_size)
                f, az = fft_cal(acq_data["z"], fft_size)
                self.WidgetSpectrumform.t = f
                self.WidgetSpectrumform.x = ax
                self.WidgetSpectrumform.y = ay
                self.WidgetSpectrumform.z = az
                pass
            except:
                print("updata failure!".upper())
                pass
        pass

    def main_loop(self):
        # print("main_loop")
        self.update_data()
        pass

if __name__ == '__main__':
    import sys
    app = QtWidgets.QApplication(sys.argv)
    main_window = QtWidgets.QMainWindow()
    ui_main_window = Main(main_window)
    main_window.show()
    sys.exit(app.exec_())