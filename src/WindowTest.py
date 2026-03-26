from PyQt5 import QtWidgets, QtCore
from ui.Ui_Demo_Window3 import Ui_MainWindow as MainWindow
from ui.Ui_DeviceSearch import Ui_Form as Ui_DeviceSearch
from utility.SMWireSource import SMWireSource


acqDevice = SMWireSource()
acqDevice.COM = "COM2"
acqDevice.SampleSize = 12800

class MainWindow(Ui_DeviceSearch):    
    def __init__(self, window):
        self.setupUi(window)
        self.pushButton_Search.clicked.connect(self.SearchCOMPort)
        # self.comboBox_COMPort.currentTextChanged.connect()
        self.pushButton_OK.clicked.connect(self.WindowClose)
        ## ---- setting timer ---- ##
        self.MainTimer = QtCore.QTimer()
        self.MainTimer.timeout.connect(self.MainLoop)
        self.MainTimer.start(1000)

        self.OneFlag = False

    def SearchCOMPort(self):
        try:
            acqDevice.COM = self.comboBox_COMPort.currentText()
            acqDevice.AcqConnect()
        except:
            print("Connect sensor failure!".upper()) 
            acqDevice.AcqConnectStatus = False          
        pass
    
    def DisplayText(self):
        pass

    def MainLoop(self):
        if acqDevice.AcqConnectStatus:
            devices = acqDevice.getAcqInfo()
            self.listWidget_COMList.clear()
            for device in devices:
                self.listWidget_COMList.addItem(device)
                pass
            
            ## setting led ##
            self.pushButton_Led.setStyleSheet('QPushButton {\nbackground-color: rgb(0, 255, 0);\
                \nborder-style: outset;\
                \nborder-width: 0.1;\
                \nborder-radius: 25;\
                \nborder-color: rgb(0, 255, 0);}')
            pass
        else:
            self.pushButton_Led.setStyleSheet('QPushButton {\nbackground-color: rgb(255, 0, 0);\
                \nborder-style: outset;\
                \nborder-width: 0.1;\
                \nborder-radius: 25;\
                \nborder-color: rgb(255, 0, 0);}')                
            pass            





                    
            # num  = self.listWidget_COMList.currentIndex().row()  ## get index of item
            # text = self.listWidget_COMList.currentItem().text()  ## get item text
            # print(num, text)

            # self.listWidget.clear()
            # self.listWidget.addItem("Items 1")
            # self.listWidget.addItem("Items 2")
            # self.listWidget.addItem("Items 3")            

        # if not self.OneFlag:
        #     try:
        #         acqDevice.AcqConnect()
        #         devices = acqDevice.getAcqInfo()
        #         for device in devices:
        #             self.listWidget.addItem(device)
        #         # self.listWidget.clear()
        #         # self.listWidget.addItem("Items 1")
        #         # self.listWidget.addItem("Items 2")
        #         # self.listWidget.addItem("Items 3")
        #         self.OneFlag = True
        #     except:
                # print("Connect sensor failure!".upper())
        

    def WindowClose(self):
        Window.close()
        pass

if __name__ == '__main__':
    import sys
    app = QtWidgets.QApplication(sys.argv)
    Window = QtWidgets.QMainWindow()
    oWindow = MainWindow(Window)
    Window.show()
    sys.exit(app.exec_())
# okay decompiling Windows.pyc