from PyQt5 import QtWidgets, QtCore
from pyqtgraph import PlotWidget
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QSizePolicy, QWidget
import sys
import pyqtgraph as pg
from random import randint


class PyqtMplCanvas(pg.PlotWidget):
    """FigureCanvas的最终的父类其实是QWidget。"""
    def __init__(self):
        super(PyqtMplCanvas, self).__init__()
        self.setBackground('w')
        self.t = list(range(100)) 
        self.x = [0 for _ in range(100)]        
        self.y = [0 for _ in range(100)]        
        self.z = [0 for _ in range(100)]        
        self.data_line_x = self.plot(self.x, self.y, pen=pg.mkPen(color=(255, 0, 0), width=2))
        self.data_line_y = self.plot(self.x, self.y, pen=pg.mkPen(color=(0, 255, 0), width=2))
        self.data_line_z = self.plot(self.x, self.y, pen=pg.mkPen(color=(0, 0, 255), width=2))
        self.plotItem.getViewBox().setMouseMode(pg.ViewBox.RectMode)
        pass     

    def update_data(self):
        self.t = list(range(100))  # 100 time points
        self.x = [randint(0,100) for _ in range(100)]  # 100 data points
        self.y = [randint(0,100) for _ in range(100)]  # 100 data points
        self.z = [randint(0,100) for _ in range(100)]  # 100 data points
        pass      

    def start_plot(self, *args, **kwargs):
        print("start_dynamic_plot")
        self.index = 0.0   
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_figure)
        self.timer.start(200)        
        pass

    def update_figure(self):
        # self.update_data()
        self.data_line_t = list(range(100))  # 100 time points
        self.data_line_x.setData(self.t, self.x)  # Update the data.
        self.data_line_y.setData(self.t, self.y)
        self.data_line_z.setData(self.t, self.z)
        pass

    def stop_plot(self):
        self.timer.stop()
        pass


class PyqtGraphWidget(QWidget):
    def __init__(self):
        super(PyqtGraphWidget, self).__init__()
        self.pyqtwidget = PyqtMplCanvas()
        # self.layout = QVBoxLayout(self)
        # self.layout.addWidget(self.pyqtwidget)
        self.pyqtwidget.start_plot()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    ui = PyqtGraphWidget()
    ui.show()
    sys.exit(app.exec_()) 