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
        
        self.Cursor = None
        self.CursorPos = 10
        self.CursorPosMin = 0
        self.CursorPosMax = 1000000

        self.Order = None
        self.OrderPos = 15
        self.OrderPosMin = 0
        self.OrderPosMax = 1000000
        self.Orders = np.array([2, 3, 4, 5, 6, 7, 8, 9, 10])   

        self.YLabel = ""
        pass     

    def initialFigure(self):
        self.plot(clear=True)    ## clear all plot
        self.addLegend()    ## display legend
        self.showGrid(x=True, y=True)
        if self.data is not None:
            ## ---- plot timewave or spctrum data ---- ##
            t = self.data["t"]
            for idx in range(len(self.DataLabel)):
                idx_color = idx%len(ColorIndex)
                exec('self.%sLine = self.plot(t, self.data["data"][:, idx], pen=pg.mkPen(color=ColorIndex[idx_color], width=1.2), name="%s")'%(self.DataLabel[idx], self.DataLabel[idx]))
                pass
            ## ---- plot order vertical line ---- ##
            if self.SpectrumPlot:
                ## plot cursor line ##
                self.Cursor = pg.InfiniteLine(angle=90, movable=True, pen=pg.mkPen(color=(0, 0, 0), width=2.5))
                self.Cursor.setPos(self.CursorPos)
                self.Cursor.sigPositionChanged.connect(self.upd_pos_cursor)
                self.addItem(self.Cursor)

                ## plot 1X line ##
                self.Order1X = pg.InfiniteLine(angle=90, movable=True, pen=pg.mkPen(color=(180, 180, 180), width=3.0))
                self.Order1X.setPos(self.OrderPos)
                self.Order1X.sigPositionChanged.connect(self.upd_pos_order)
                self.addItem(self.Order1X)

                ## plot order line ##
                PosMax = 0
                for i in range(len(self.Orders)):
                    exec('self.Order%sX = pg.InfiniteLine(angle=90, movable=False, pen=pg.mkPen(color=(100, 100, 100), width=2.0, dash=[2, 4]))'%(str(self.Orders[i])))
                    if self.OrderPos * self.Orders[i] <= self.OrderPosMax:
                        exec('self.Order%sX.setPos(self.OrderPos*self.Orders[i])'%(str(self.Orders[i])))
                        PosMax = self.OrderPos*self.Orders[i]
                    else:
                        exec('self.Order%sX.setPos(PosMax)'%(str(self.Orders[i])))
                    exec('self.addItem(self.Order%sX)'%(str(self.Orders[i])))

                pass
            self.InitialStatus = True
            # self.setLabel("left", self.YLabel, **{"font-size": "16px"})
            pass
        pass  

    def updateFigure(self):
        if self.data is not None:
            if not self.InitialStatus:
                self.initialFigure()
            else:
                ## self.update_data()
                t = self.data["t"]
                for idx in range(self.data["data"].shape[1]):
                    exec('self.%sLine.setData(t, self.data["data"][:, idx])'%(self.DataLabel[idx]))
                pass
            pass
        
        if self.SpectrumPlot:
            ## ---- update cursor vertical line ---- ##
            self.Cursor.setPos(self.CursorPos)

            ## ---- update 1X vertical line ---- ##
            self.Order1X.setPos(self.OrderPos)

            ## ---- update Order vertical line ---- ##
            PosMax = 0
            for i in range(len(self.Orders)):
                if self.OrderPos*self.Orders[i] <= self.OrderPosMax:
                    exec('self.Order%sX.setPos(self.OrderPos*self.Orders[i])'%(str(self.Orders[i])))
                    PosMax = self.OrderPos*self.Orders[i]
                else:
                    # exec('self.Order%sX.setPos(self.OrderPos*self.Orders[i])'%(str(self.Orders[i])))
                    exec('self.Order%sX.setPos(PosMax)'%(str(self.Orders[i])))
                pass
            pass

        self.setLabel("left", self.YLabel, **{"font-size": "14px"})   ## update y label name
        ## ---- update cursor position ##
        # # # self.upd_pos
        pass

    def upd_pos_cursor(self, line):
        self.CursorPos = line.pos()[0]
        # if self.CursorPos < 0:
        #     self.CursorPos = 0
        # if self.CursorPos < self.CursorPosMin:
        #     self.CursorPos = self.CursorPosMin
        # if self.CursorPos > self.CursorPosMax:
        #     self.CursorPos = self.CursorPosMax
        print("CursorPos = ", self.CursorPos)
        pass

    def upd_pos_order(self, line):
        self.OrderPos = line.pos()[0]
        if self.OrderPos < 0:
            self.OrderPos = 0
        if self.OrderPos < self.OrderPosMin:
            self.OrderPos = self.OrderPosMin
        if self.OrderPos > self.OrderPosMax:
            self.OrderPos = self.OrderPosMax
        print("OrderPos = ", self.CursorPos)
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
            self.pyqtwidget.YLabel = "YLabel"

        def update_data(self, dataSize=100):
            self.pyqtwidget.data = \
            {"t": list(range(dataSize)),
             "data": np.array([[randint(0, dataSize) for _ in range(dataSize)], [randint(0, dataSize) for _ in range(dataSize)], [randint(0, dataSize) for _ in range(dataSize)]]).T}

            ## get cursor position information ##
            data = [self.pyqtwidget.data["t"], self.pyqtwidget.data["data"][:, 0]]
            x, y = self.pyqtwidget.getXY(self.pyqtwidget.OrderPos, data)
            print("Cursor Position = ".upper(), x, y)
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