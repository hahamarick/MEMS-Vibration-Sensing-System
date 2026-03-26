import pyqtgraph as pg
import numpy as np


ColorIndex = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]  ## setting lines color


class PyqtMplCanvas(pg.PlotWidget):
    """FigureCanvas的最终的父类其实是QWidget。"""
    def __init__(self):
        super(PyqtMplCanvas, self).__init__()
        self.data = None
        self.setBackground('w')
        self.plotItem.getViewBox().setMouseMode(pg.ViewBox.RectMode)
        self.DisableLines = [False, False, False]
        self.DataLabel = ["X", "Y", "Z"]
        self.InitialStatus = False
        self.SpectrumPlot = False
        self.SpectrumMax = 400
        self.pos = 10 ## cursor line positon
        self.posMin = 0
        self.posMax = 100
        self.orders = np.array([2, 3, 4, 5])
        pass     

    def initialFigure(self):
        self.plot(clear=True)    ## clear all plot
        self.addLegend()    ## display legend
        self.showGrid(x=True, y=True)
        if self.data is not None:
            t = self.data["t"]
            if False:
                for idx in range(self.data["data"].shape[1]):
                    # self.plot(t, self.data["data"][:, idx], pen=(idx, 3), width=10.0)
                    self.plot(t, self.data["data"][:, idx], pen=pg.mkPen(color=ColorIndex[idx%len(ColorIndex)], width=1.5))
            else:            
                for idx in range(len(self.DataLabel)):
                    idx_color = idx%len(ColorIndex)
                    exec('self.%sLine = self.plot(t, self.data["data"][:, idx], pen=pg.mkPen(color=ColorIndex[idx_color], width=1.5), name="%s")'%(self.DataLabel[idx], self.DataLabel[idx]))
                    pass
                pass
            ##---- plot 1X vertical line ----##
            if self.SpectrumPlot:
                ## plot 1X line ##
                self.v_line_1X = pg.InfiniteLine(angle=90, movable=True, pen=pg.mkPen(color=(255, 0, 0), width=3.0))
                self.v_line_1X.setPos(self.pos)
                self.v_line_1X.sigPositionChanged.connect(self.upd_drag)
                self.addItem(self.v_line_1X)
                ## plot order line ##
                for i in range(len(self.orders)):
                    exec('self.v_line_%sX = pg.InfiniteLine(angle=90, movable=False, pen=pg.mkPen(color=(255, 0, 0), width=2.0, dash=[2, 4]))'%(str(self.orders[i])))
                    exec('self.v_line_%sX.setPos(self.pos*self.orders[i])'%(str(self.orders[i])))
                    exec('self.addItem(self.v_line_%sX)'%(str(self.orders[i])))
                pass
            self.InitialStatus = True
            pass
        pass  

    def updateFigure(self):
        if self.data is not None:
            if not self.InitialStatus:
                self.initialFigure()
            else:

                self.initialFigure()


                ## self.update_data()
                t = self.data["t"]
                for idx in range(self.data["data"].shape[1]):
                    exec('self.%sLine.setData(t, self.data["data"][:, idx])'%(self.DataLabel[idx]))
                pass
        ##---- update plot Order vertical line ----##
        if self.SpectrumPlot:
            self.v_line_1X.setPos(self.pos)
            for i in range(len(self.orders)):
                if self.pos*self.orders[i] <= self.SpectrumMax:
                    exec('self.v_line_%sX.setPos(self.pos*self.orders[i])'%(str(self.orders[i])))
                else:
                    exec('self.v_line_%sX.setPos(self.pos*self.orders[i])'%(str(self.orders[i])))
                pass
            pass        
        pass
    
    def upd_drag(self, line):
        self.pos = line.pos()[0]
        if self.pos < 0:
            self.pos = 0
        if self.pos < self.posMin:
            self.pos = self.posMin
        if self.pos > self.posMax:
            self.pos = self.posMax
        print(self.pos)
        pass

    def getXY(self, pos=None, data=None):
        '''For filtering the position of the vertical lines, selecting
        limits and only prefered positions related to the x-data'''
        x_data = data[0]
        y_data = data[1]
        x_min = min(x_data)
        x_max = max(x_data)
        if pos < 0:
            pos = 0 
        elif pos < x_min:
            pos = x_min
            pos = 0 if pos < 0 else pos
        elif pos > x_max: 
            pos = x_max
        i = np.abs(np.array(x_data) - pos).argmin()
        x_val = x_data[i]
        y_val = y_data[i]
        return x_val, y_val    

if __name__ == '__main__':
    from PyQt5 import QtWidgets, QtCore
    from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QSizePolicy, QWidget
    from random import randint
    import sys
    import numpy as np


    class PyqtGraphWidget(QWidget):
        def __init__(self):
            super(PyqtGraphWidget, self).__init__()
            self.pyqtwidget = PyqtMplCanvas()
            self.layout = QVBoxLayout(self)
            self.layout.addWidget(self.pyqtwidget)
            self.pyqtwidget.SpectrumPlot = True

            self.timer = QtCore.QTimer()
            self.timer.timeout.connect(self.main_loop)
            self.FigureUpdateMinSecord = 100

            self.timer.start(self.FigureUpdateMinSecord)
            # self.pyqtwidget.update_data()
            # self.pyqtwidget.update_figure()

        def update_data(self, dataSize=100):
            self.pyqtwidget.data = \
            {"t": list(range(dataSize)),
             "data": np.array([[randint(0, dataSize) for _ in range(dataSize)], [randint(0, dataSize) for _ in range(dataSize)], [randint(0, dataSize) for _ in range(dataSize)]]).T}

            ## get 1X line position information ##
            data = [self.pyqtwidget.data["t"], self.pyqtwidget.data["data"][:, 0]]
            x, y = self.pyqtwidget.getXY(self.pyqtwidget.pos, data)
            print("1X Position = ".upper(), x, y)
            pass   
        
        def update_plot(self):
            # print("start_plot")
            self.update_data(dataSize=100)
            self.pyqtwidget.updateFigure()
            pass

        def stop_plot(self):
            self.timer.stop()
            pass

        def main_loop(self):
            self.update_plot()
            pass
        pass


    app = QApplication(sys.argv)
    ui = PyqtGraphWidget()
    ui.show()
    sys.exit(app.exec_()) 