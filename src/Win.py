from PyQt5 import QtWidgets, QtCore
from ui.Ui_SettingOA import Ui_SettingParameter
from ui.Ui_SettingSpectrum import Ui_SettingSpectrum
from ui.Ui_DeviceSearch import Ui_Form as Ui_DeviceSearch
from ui.Ui_SettingBand import Ui_SettingBand
from Setting import *
import time

class DeviceSearch(Ui_DeviceSearch):    
    def __init__(self, window, acqDevice=None):
        self.setupUi(window)
        self.acqDevice = acqDevice
        self.pushButton_OK.setDisabled(True)
        ##---- setting pushbutton signals ----##
        self.pushButton_Search.clicked.connect(self.SearchCOMPort)
        self.pushButton_OK.clicked.connect(self.getConnectionMAC)        

    def SearchCOMPort(self):
        self.ShowLEDStatus(self.pushButton_Led, False)
        if self.comboBox_COMPort.currentIndex() == 0:
            try:
                self.acqDevice.SimulatorFlag = True
                self.listWidget_COMList.clear()
                self.listWidget_COMList.addItem("Simulator")
                # self.ShowLEDStatus(self.pushButton_Led, self.acqDevice.SimulatorFlag)
                self.pushButton_OK.setDisabled(False)
                QtWidgets.QMessageBox.about(None, '訊息', '模擬器連線成功，請選擇模擬器!')
            except:
                QtWidgets.QMessageBox.about(None, '警告', '此埠連線失敗，請重新選擇模擬器!')
        else:
            try:
                self.acqDevice.COM = self.comboBox_COMPort.currentText()
                self.acqDevice.AcqConnect()
                devices = self.acqDevice.getAcqInfo()
                self.listWidget_COMList.clear()
                for device in devices:
                    self.listWidget_COMList.addItem(device)
                    pass          
                self.pushButton_OK.setDisabled(False)
                QtWidgets.QMessageBox.about(None, '訊息', '此埠連線成功，請選擇MAC!')
            except:
                print("Connect sensor failure!".upper()) 
                self.listWidget_COMList.clear()
                self.acqDevice.AcqConnectStatus = False
                self.acqDevice.SimulatorFlag = False
                QtWidgets.QMessageBox.about(None, '警告', '此埠連線失敗，請重新選擇埠!')
                if self.acqDevice.WiredNetwork is not None:
                    try:
                        self.acqDevice.WiredNetwork._SMWired__ser.close()
                    except:
                        pass
            pass
        time.sleep(1)
        
    def ShowLEDStatus(self, led, status):
        if status:
            led.setStyleSheet('QPushButton {\nbackground-color: rgb(0, 255, 0);\
                \nborder-style: outset;\
                \nborder-width: 0.1;\
                \nborder-radius: 25;\
                \nborder-color: rgb(0, 255, 0);}')            
            pass
        else:
            led.setStyleSheet('QPushButton {\nbackground-color: rgb(200, 200, 200);\
                \nborder-style: outset;\
                \nborder-width: 0.1;\
                \nborder-radius: 25;\
                \nborder-color: rgb(255, 0, 0);}')             
            pass
        pass

    def getConnectionInfo(self):
        ## setting led ##
        self.ShowLEDStatus(self.pushButton_Led, self.acqDevice.AcqConnectStatus)   
        if self.acqDevice.AcqConnectStatus:
           ## get information ##
            devices = self.acqDevice.getAcqInfo()
            self.listWidget_COMList.clear()
            for device in devices:
                self.listWidget_COMList.addItem(device)
                pass   
            pass

    def getConnectionMAC(self):
        try:
            self.acqDevice.Mac = self.listWidget_COMList.currentItem().text()  ## get item text
            self.ShowLEDStatus(self.pushButton_Led, True)       
            QtWidgets.QMessageBox.about(None, '訊息', '連線成功!')
            pass
        except:
            self.ShowLEDStatus(self.pushButton_Led, False)       
            QtWidgets.QMessageBox.about(None, '警告', '請選擇MAC或模擬器!')
            pass
        return self.acqDevice


class SettingOA(Ui_SettingParameter):
    def __init__(self, window, FilterParameters=None, acqData=None):
        self.setupUi(window)
        self.FilterParameters = FilterParameters
        self.acqData = acqData

        ## pushbutton signal connect setting ##
        self.comboBox_Acc.currentIndexChanged.connect(self.AccParameterChange)
        self.comboBox_AccUnit.currentIndexChanged.connect(self.AccParameterChange)
        self.comboBox_Vel.currentIndexChanged.connect(self.VelParameterChange)
        self.comboBox_VelUnit.currentIndexChanged.connect(self.VelParameterChange)
        self.comboBox_Disp.currentIndexChanged.connect(self.DispParameterChange)
        self.comboBox_DispUnit.currentIndexChanged.connect(self.DispParameterChange)
        self.pushButton_Save.clicked.connect(self.SaveAction)

    def AccParameterChange(self):
        self.FilterParameters["Acc"]["CurrentOptionIndex"] = str(self.comboBox_Acc.currentIndex())
        self.FilterParameters["Acc"]["CurrentUnitIndex"] = str(self.comboBox_AccUnit.currentIndex())
        ret = self.FilterParameters["Acc"]["FilterOption"][self.FilterParameters["Acc"]["CurrentOptionIndex"]]
        self.lineEdit_AccMin.setText(str(ret[0]))
        self.lineEdit_AccMax.setText(str(ret[1]))
        pass

    def VelParameterChange(self):
        self.FilterParameters["Vel"]["CurrentOptionIndex"] = str(self.comboBox_Vel.currentIndex())
        self.FilterParameters["Vel"]["CurrentUnitIndex"] = str(self.comboBox_VelUnit.currentIndex())
        ret = self.FilterParameters["Vel"]["FilterOption"][self.FilterParameters["Vel"]["CurrentOptionIndex"]]
        self.lineEdit_VelMin.setText(str(ret[0]))
        self.lineEdit_VelMax.setText(str(ret[1]))        
        pass

    def DispParameterChange(self):
        self.FilterParameters["Disp"]["CurrentOptionIndex"] = str(self.comboBox_Disp.currentIndex())
        self.FilterParameters["Disp"]["CurrentUnitIndex"] = str(self.comboBox_DispUnit.currentIndex())
        ret = self.FilterParameters["Disp"]["FilterOption"][self.FilterParameters["Disp"]["CurrentOptionIndex"]]
        self.lineEdit_DispMin.setText(str(ret[0]))
        self.lineEdit_DispMax.setText(str(ret[1]))            
        pass

    def SaveAction(self):
        ## ---- set filter parameter ---- ##
        if self.FilterParameters is not None:
            ## Acc ##
            FilterParameters["Acc"]["FilterRange"][0] = float(self.lineEdit_AccMin.text())
            FilterParameters["Acc"]["FilterRange"][1] = float(self.lineEdit_AccMax.text())
            
            ## Vel ##
            FilterParameters["Vel"]["FilterRange"][0] = float(self.lineEdit_VelMin.text())
            FilterParameters["Vel"]["FilterRange"][1] = float(self.lineEdit_VelMax.text())

            ## Disp ##
            FilterParameters["Disp"]["FilterRange"][0] = float(self.lineEdit_DispMin.text())
            FilterParameters["Disp"]["FilterRange"][1] = float(self.lineEdit_DispMax.text())      

        ## ---- set monitor paramter ---- ##
        if self.acqData is not None:
            for OAType in ["Acc", "Vel", "Disp"]:
                ## set OA is monitor ##
                exec('self.acqData["Monitor"]["OA"]["IsMonitor"][OAType] = self.checkBox_isMonitor%s.isChecked()'%(OAType))
                ## set OA Limint value ##
                exec('self.acqData["Monitor"]["OA"]["MonitorIndex"][OAType]["Limit"] = float(self.lineEdit_LimitValue%s.text())'%(OAType))
            pass


class SettingBand(Ui_SettingBand):
    def __init__(self, window, acqData=None):
        self.setupUi(window, )
        self.BandNumber = 9
        self.BandRangeMin = 0
        self.BandRangeMax = 1000
        self.acqData = acqData
        self.pushButton_Save.clicked.connect(self.SaveAction)
        pass

    def SaveAction(self):
        self.acqData["Monitor"]["Band"]["isMonitor"] = self.checkBox_isMonitor.isChecked()
        for i in range(self.BandNumber):
            if i == 0:
                self.acqData["Monitor"]["Band"]["0X"]["Range"][0] = self.BandRangeMin
                self.acqData["Monitor"]["Band"]["0X"]["Range"][1] = self.BandRangeMax
                pass
            elif i == 1:
                self.acqData["Monitor"]["Band"]["1X"]["Range"][0] = self.BandRangeMin
                self.acqData["Monitor"]["Band"]["1X"]["Range"][1] = int(self.lineEdit_Band_1.text())
                pass
            elif i == self.BandNumber-1:
                self.acqData["Monitor"]["Band"]["8X"]["Range"][0] = int(self.lineEdit_Band_7.text())
                self.acqData["Monitor"]["Band"]["8X"]["Range"][1] = self.BandRangeMax
                pass
            else:
                exec('self.acqData["Monitor"]["Band"]["%sX"]["Range"][0] = int(self.lineEdit_Band_%s.text())'%(i, i-1))
                exec('self.acqData["Monitor"]["Band"]["%sX"]["Range"][1] = int(self.lineEdit_Band_%s.text())'%(i, i))
                pass
            for Ch in ["X", "Y", "Z"]:
                exec('acqData["Monitor"]["Band"]["%sX"]["OA"][Ch]["Limit"] = float(self.lineEdit_Band_%s%s_Limit.text())'%(i, Ch, i))
                pass
            pass      
        print("")      
        pass

    def ShowTableData(self):
        for i in range(len(["0X", "1X", "2X", "3X", "4X", "5X", "6X", "7X", "8X"])):
            for j in range(len(["X", "Y", "Z"])):
                print("")
                #  acqData["Monitor"]["Band"]["0X"]["OA"]["X"]
                pass
            pass 
        pass


class SettingSpectrum(Ui_SettingSpectrum):
    def __init__(self, window):
        self.setupUi(window)
        self.pushButton_OK.clicked.connect(self.getSpectrumRange)
        self.pushButton_OK.clicked.connect(self.delFreqItem)
        self.orderNum = 1
        self.SpectrumMin = 0
        self.SpectrumMax = 120
        self.lineEdit_Min.textChanged.connect(self.checkValue)

        # self.pushButton_b1.clicked.connect(self.delFreqItem)
        # self.pushButton_b2.clicked.connect(self.setFreqItem)

        pass

    def checkValue(self):
        pass

    def setSpectrumRange(self, orderNum, Min, Max):
        self.comboBox.setCurrentIndex(orderNum)
        self.lineEdit_Min.setText(str(Min))
        self.lineEdit_Max.setText(str(Max))     
        pass

    def getSpectrumRange(self):
        self.orderNum = self.comboBox.currentIndex() + 1
        self.SpectrumMin = float(self.lineEdit_Min.text())
        self.SpectrumMax = float(self.lineEdit_Max.text())
        res = [self.orderNum, self.SpectrumMin, self.SpectrumMax]
        # print(res)
        return  res

    def setFreqItem(self):
        self.delFreqItem()
        items = []
        for i in range(self.orderNum):
            items.append(str(i+1))
        self.comboBox.addItems(items)
        pass

    def delFreqItem(self):
        self.comboBox.clear()
        pass


if __name__ == '__main__':
    from utility.Vibration import *
    ## test DeviceSearch ##
    # # # from utility.SMWireSource import SMWireSource   
    # # # import sys
    # # # acqDevice = SMWireSource()
    # # # acqDevice.COM = "COM2"
    # # # acqDevice.SampleSize = 12800

    # # # app = QtWidgets.QApplication(sys.argv)
    # # # main_window = QtWidgets.QMainWindow()
    # # # ui_window= DeviceSearch(main_window, acqDevice)
    # # # main_window.show()
    # # # sys.exit(app.exec_())

    ## test SettingSpectrum ##
    # # # import sys
    # # # app = QtWidgets.QApplication(sys.argv)
    # # # main_window = QtWidgets.QMainWindow()
    # # # ui_window= SettingSpectrum(main_window)
    # # # main_window.show()
    # # # sys.exit(app.exec_())

    ## test SettingParameters ##
    import sys
    app = QtWidgets.QApplication(sys.argv)
    main_window = QtWidgets.QMainWindow()
    ui_window= SettingBand(main_window, acqData)
    main_window.show()
    sys.exit(app.exec_())