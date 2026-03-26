from PyQt5 import QtWidgets, QtWidgets, QtCore
from PyQt5.QtWidgets import QMainWindow
from ui.Ui_MainWindow import Ui_MainWindow
from random import randint
from utility.Vibration import *
from utility.SMWireSource import SMWireSource
import queue
import datetime
import time
import queue


global q
q = dict()

class WorkThread(QtCore.QThread):
	# trigger = pyqtSignal()
    def __int__(self):
        super(WorkThread,self).__init__()

    def run(self):
        global q
        while True:
            dt = datetime.datetime.now()
            q = {'dt':dt}
            time.sleep(1)
		
		# 循环完毕后发出信号		
		# self.trigger.emit()        

class PyqtGraph(QMainWindow, Ui_MainWindow):
    def __init__(self, parent=None):
        super(PyqtGraph, self).__init__(parent)
        self.setupUi(main_window)
        self.pushButton.clicked.connect(self.start_acq)
        self.pushButton_2.clicked.connect(self.stop_acq)
        ## ---- setting timer ---- ##
        self.main_timer = QtCore.QTimer()
        self.main_timer.timeout.connect(self.main_loop)
        self.queue_timer = QtCore.QTimer()
        self.queue_timer.timeout.connect(self.get_acq_data)

        self.thread = WorkThread()
        
        pass

    def start_acq(self):
        self.main_timer.start(100)
        self.queue_timer.start(100)
        self.thread.start()
        pass

    def stop_acq(self):
        self.main_timer.stop()
        self.queue_timer.stop()
        pass

    def get_acq_data(self):
        print("get_acq_data")
        # time.sleep(2)
        pass

    def main_loop(self):
        global q
        print("main_loop", q)
        pass

if __name__ == '__main__':
    import sys
    app = QtWidgets.QApplication(sys.argv)
    main_window = QtWidgets.QMainWindow()
    ui_main_window = PyqtGraph(main_window)
    main_window.show()
    sys.exit(app.exec_())