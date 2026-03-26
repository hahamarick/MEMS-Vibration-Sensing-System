from PyQt5 import QtWidgets, QtCore
from ui.Ui_Demo_Window4 import Ui_MainWindow as MainWindow
from ui.Ui_SettingParameter import Ui_SettingParameter
from ui.Ui_Test import Ui_MainWindow as Test
from Win import *
from utility.Vibration import *
from utility.SMWireSource import SMWireSource
from utility.TDMSSource import TDMSSource
from utility.Configure import Configure
from Setting import *
import queue
import datetime
import time
import os

from Win import *

acqDevice = SMWireSource()
tdms = TDMSSource()


class DataWorkThread(QtCore.QThread):
    global acqData
    def __init__(self):
        super().__init__()
        self._isRunning = False
        self._isAcqing = False

    def run(self):
        self._isAcqing = True    ## 上鎖acq key
        acqData["TimeStamp"] = datetime.datetime.now()
        if not self._isRunning:
            print("Threading is not ready!".upper())
            return None
        try:
            # print("Start threading!".upper())
            if acqDevice.SimulatorFlag:
                acqData["Data"] = np.array(
                    [gene_acq_data(acqData["SampleSize"], acqData["Amp"], acqData["Freq"], num=1),
                     gene_acq_data(acqData["SampleSize"], acqData["Amp"], acqData["Freq"], num=1),
                     gene_acq_data(acqData["SampleSize"], acqData["Amp"], acqData["Freq"], num=1)]).T
                acqData["Data"] *= acqParas["ConvertUnit"]
                acqParas["isFilter"] = False 
                time.sleep(acqParas["SampleTime"])        
                pass  
            else:
                acqData["Data"] = acqDevice.getAccData().T
                acqData["Data"] *= acqParas["ConvertUnit"]
                acqParas["isFilter"] = False 
                pass   
            ## ---- Save vibration data ---- ##
            if True:
                self.SaveRecord()
                pass
            self._isAcqing = False    ## 解開acq key
            pass
        except:
                print("Acq data failure!".upper())
                self._isAcqing = False
                self._isRunning = False
        pass

    def SaveRecord(self):
        if tdms.FileName is not None:
            if acqData["Data"] is not None:   
                try: 
                    tdms.write_tmds_data(acqData)
                except:
                    print("Save data failure!".upper())
            pass
        pass

    def Stop(self):
        self._isAcqing = False
        self._isRunning = False


class MainWindow(MainWindow):    
    global acqData
    def __init__(self, window):
        self.setupUi(window)    
        ## ---- setting parameters ---- ##
        self.HzConvertFlag = False
        self.RPMConvertFlag = False
        self.FrequencyUnit = {"Hz": 1, "RPM": 60}
        self.FilterParameters = FilterParameters
        self.Data = None

        ## ---- setting button signal function ---- ##
        self.pushButton_Start.clicked.connect(self.acqStart)
        self.pushButton_Stop.clicked.connect(self.acqStop)
        # self.pushButton_Save.clicked.connect(self.OutputMessage)
        # self.pushButton_SpectrumAnalysis.clicked.connect(self.OutputMessage)
        self.pushButton_OAMonitorSetting.clicked.connect(self.ShowSettingOAParameter)
        self.comboBox_WindowSetting.currentIndexChanged.connect(self.OutputMessage)
        self.comboBox_ResolutionRange.currentIndexChanged.connect(self.OutputMessage)
        self.pushButton_PosAdd.clicked.connect(self.PosChangeAdd)
        self.pushButton_PosSub.clicked.connect(self.PosChangeSub)
        self.pushButton_BandMonitorSetting.clicked.connect(self.ShwoSettingBandParameter)
        # self.comboBox_FilterRange.currentIndexChanged.connect(self.OutputMessage2)

        ## ---- setting queue ---- ##
        self.q = queue.Queue()

        ## ---- read xml ---- ##
        self.config = Configure(XmlFileName="config.xml")

        ## ---- setting acq thread ---- ##
        self.acqDataThread = DataWorkThread()        
        
        ## ---- setting OA monitor parameter window and signal connection ---- ##
        self.SettingOA = QtWidgets.QMainWindow()
        self.ui_SettingOA = SettingOA(self.SettingOA, self.FilterParameters, acqData)
        
        ## ---- setting band monitor parameter window and signal connection ---- ##
        self.SettingBand = QtWidgets.QMainWindow()
        self.ui_SettingBand = SettingBand(self.SettingBand, acqData)

        ## ---- setting spectume window and signal connection ---- ##
        # # # self.SettingSpectrum = QtWidgets.QMainWindow()
        # # # self.ui_SettingSpectrum = SettingSpectrum(self.SettingSpectrum)
        # # # self.ui_SettingSpectrum.orderNum = 1
        # # # self.ui_SettingSpectrum.SpectrumMin = SpectrumParameter["Min"]
        # # # self.ui_SettingSpectrum.SpectrumMax = SpectrumParameter["Max"]
        # self.ui_SettingSpectrum.pushButton_OK.clicked.connect(self.setSettingSpectgrumParameter)
        
        ## ---- setting senormore and signal connection ---- ##
        self.DeviceSearch = QtWidgets.QMainWindow()
        self.ui_DeviceSearch = DeviceSearch(self.DeviceSearch, acqDevice)
        
        ## ---- menubar and signal ---- ##
        self.actionSerach.triggered.connect(self.acqConnection)        
        
        ## ---- setting timer and signal ---- ##
        self.MainTimer = QtCore.QTimer()
        self.MainTimer.timeout.connect(self.MainLoop)
        
        self.PosInitial = False
        # if not SensorConnectParameter["Simulator"]:
        #     acqDevice.COM = "COM2"
        #     acqDevice.SampleSize = 800
        #     try:
        #         acqDevice.AcqConnect()
        #     except:
        #         print("Connect device failure!".upper())
        #         self.textEdit.append("Connect device failure!".upper())
        #         pass
        #     if acqDevice.AcqConnectStatus:
        #         acqDevice.getAcqInfo()
        ## -------------------------------------------------------------------------------##

        ## ---- initial pyqt setting ##
        ## setting y label ##
        self.widget_TimeWaveform.YLabel = "g"
        self.widget_Spectrum.YLabel = SpectrumUnit[str(self.comboBox_SensorUnit.currentIndex())]        

    def acqStart(self):
        self.textEdit.append("開始擷取振動訊號")
        self.acqDataThread._isRunning = True
        tdms.FileName = os.path.join(self.config.Record['RecodeFolderPath'], datetime.datetime.now().strftime('%Y%m%d%H%M%S') + '.tdms')
        self.MainTimer.start(100)
        pass

    def acqStop(self):
        self.textEdit.append("結束擷取振動訊號") 
        self.acqDataThread.Stop()
        self.MainTimer.stop()
        tdms.FileName = None
        pass

    def ShowSettingOAParameter(self):
        # self.ui_SettingParameter.comboBox_Acc.setCurrentIndex(int(FilterParameters["Acc"]["CurrentOptionIndex"]))
        # self.ui_SettingParameter.comboBox_AccUnit.setCurrentIndex(int(FilterParameters["Acc"]["CurrentUnitIndex"]))
        # self.ui_SettingParameter.comboBox_Vel.setCurrentIndex(int(FilterParameters["Vel"]["CurrentOptionIndex"]))
        # self.ui_SettingParameter.comboBox_VelUnit.setCurrentIndex(int(FilterParameters["Vel"]["CurrentUnitIndex"]))
        # self.ui_SettingParameter.comboBox_Disp.setCurrentIndex(int(FilterParameters["Disp"]["CurrentOptionIndex"]))
        # self.ui_SettingParameter.comboBox_DispUnit.setCurrentIndex(int(FilterParameters["Disp"]["CurrentUnitIndex"]))
        self.SettingOA.show()
        pass

    def ShwoSettingBandParameter(self):
        self.SettingBand.show()
        pass
    
    # # # def ShowSettingSpectrumParameter(self):
    # # #     self.ui_SettingSpectrum.setSpectrumRange(SpectrumParameter["OrderNum"]-1, SpectrumParameter["Min"], SpectrumParameter["Max"])
    # # #     self.ui_SettingSpectrum.orderNum = int(SpectrumParameter["OrderNum"])
    # # #     self.ui_SettingSpectrum.setFreqItem()
    # # #     self.SettingSpectrum.show()

    # # # def setSettingSpectgrumParameter(self):
    # # #     ret = self.ui_SettingSpectrum.getSpectrumRange()
    # # #     SpectrumParameter["OrderNum"] = ret[0]
    # # #     SpectrumParameter["Min"] = self.widget_Spectrum.posMin = ret[1]
    # # #     SpectrumParameter["Max"] = self.widget_Spectrum.posMax = ret[2]
    # # #     self.widget_Spectrum.InitialStatus = False
    # # #     self.widget_Spectrum.orders = [i+2 for i in range(SpectrumParameter["OrderNum"])]
    # # #     self.SettingSpectrum.close()

    def acqConnection(self):
        if self.MainTimer.isActive():
            QtWidgets.QMessageBox.about(None, '警告', '請先停止振動擷取')
        else:
            self.DeviceSearch.show()
            self.ui_DeviceSearch.pushButton_Exit.clicked.connect(self.DeviceSearch.close)
        pass

    def acqDisConnecgtion(self):
        pass
    
    def acqCheckConnection(self):
        if not (acqDevice.AcqConnectStatus or acqDevice.SimulatorFlag):
            self.ui_DeviceSearch.ShowLEDStatus(self.pushButton_ConnectLed, False)
            self.textEdit.append(str(datetime.datetime.now())+":感測器未連線，請先停止擷取")
            time.sleep(0.5)
            return None 
        else:
            self.ui_DeviceSearch.ShowLEDStatus(self.pushButton_ConnectLed, True)
            self.lineEdit_MAC.setText(acqDevice.Mac)
            pass
        pass
    
    def updateData(self):
        global acqData
        if acqData["Data"] is None:
            print("Acq data is empty!".upper())
            self.textEdit.append(str(datetime.datetime.now())+"目前尚未產生振動數據!".upper())            
            time.sleep(0.1)
        else:            
            ## ----- signal move to zeor(substract average) ---- ##
            for i in range(3):
                acqData["Data"][:, i] = acqData["Data"][:, i] - np.mean(acqData["Data"][:, i])

            ## ---- calculate signal filter ---- ##
            xs = acqData["Data"][:, 0]
            ys = acqData["Data"][:, 1]
            zs = acqData["Data"][:, 2]

            order = 5           
            ## setting filter range ##   
            if self.comboBox_FilterRange.currentIndex() != 0:
                if self.comboBox_FilterRange.currentIndex() == 1:
                    self.lineEdit_FilterRangeMin.setEnabled(True)
                    self.lineEdit_FilterRangeMax.setEnabled(True)
                    try:
                        LPassCutOff = int(self.lineEdit_FilterRangeMax.text())
                    except:
                        LPassCutOff = int(acqData["SampleSize"] / 2) - 1
                    try:
                        HPassCutOff = int(self.lineEdit_FilterRangeMin.text())
                    except:
                        HPassCutOff = 1
                    
                    pass
                if self.comboBox_FilterRange.currentIndex() == 2:
                    LPassCutOff = 1000
                    HPassCutOff = 10
                    self.lineEdit_FilterRangeMin.setDisabled(True)
                    self.lineEdit_FilterRangeMax.setDisabled(True)
                    pass
                if self.comboBox_FilterRange.currentIndex() == 3:
                    LPassCutOff = 500
                    HPassCutOff = 10       
                    self.lineEdit_FilterRangeMin.setDisabled(True)
                    self.lineEdit_FilterRangeMax.setDisabled(True)              
                    pass                    
                if self.comboBox_FilterRange.currentIndex() == 4:
                    LPassCutOff = 500
                    HPassCutOff = None
                    self.lineEdit_FilterRangeMin.setDisabled(True)
                    self.lineEdit_FilterRangeMax.setDisabled(True)
                    pass        
                if self.comboBox_FilterRange.currentIndex() == 5:
                    LPassCutOff = None
                    HPassCutOff = 1000
                    self.lineEdit_FilterRangeMin.setDisabled(True)
                    self.lineEdit_FilterRangeMax.setDisabled(True)
                    pass  
                
                ## check LPassCutOff and HPassCutOff range ##
                self.FilterFlag = True
                if LPassCutOff is not None and LPassCutOff > int(acqData["SampleSize"] / 2):
                    LPassCutOff = int(acqData["SampleSize"] / 2) - 1
                    pass

                if HPassCutOff is not None and HPassCutOff > int(acqData["SampleSize"] / 2):
                    self.textEdit.append("High Pass setting value wrong!".upper())
                    self.FilterFlag = False
                    pass
                
                ## ---- start filter process ---- ##
                try:
                    if self.FilterFlag:
                        ## Low pass calculation ##  
                        if LPassCutOff is not None and LPassCutOff >= 0:
                            xs = butter_lowpass_filter(xs, LPassCutOff, acqData["SampleSize"], order=order)
                            ys = butter_lowpass_filter(ys, LPassCutOff, acqData["SampleSize"], order=order)
                            zs = butter_lowpass_filter(zs, LPassCutOff, acqData["SampleSize"], order=order)
                            pass
                        pass
                        
                        ## High pass caluclation ##
                        if HPassCutOff is not None and HPassCutOff >= 0:
                            xs = butter_highpass_filter(xs, HPassCutOff, acqData["SampleSize"], order=order)
                            ys = butter_highpass_filter(ys, HPassCutOff, acqData["SampleSize"], order=order)
                            zs = butter_highpass_filter(zs, HPassCutOff, acqData["SampleSize"], order=order)
                            pass
                        pass
                    pass 
                except:
                    self.FilterFlag = False
                    self.textEdit.append("signal fiter Failure!".upper())
                    pass
                
                ## setting window lineedit ##  
                if LPassCutOff is not None:
                    self.lineEdit_FilterRangeMax.setText(str(LPassCutOff))
                else:
                    self.lineEdit_FilterRangeMax.setText("")
                if HPassCutOff is not None:
                    self.lineEdit_FilterRangeMin.setText(str(LPassCutOff))
                else:
                    self.lineEdit_FilterRangeMin.setText("")                        
                self.lineEdit_FilterRangeMin.setText(str(HPassCutOff))                       
                pass
            else:
                self.FilterFlag = False
                self.lineEdit_FilterRangeMin.setText("")
                self.lineEdit_FilterRangeMax.setText("")
                self.lineEdit_FilterRangeMin.setDisabled(True)
                self.lineEdit_FilterRangeMax.setDisabled(True)                    
                pass
                            
            ## ---- calculate spectrum  ---- ##
            fftSize = acqData["Data"].shape[0]
            f, ax = fft_cal(xs, fftSize)
            f, ay = fft_cal(ys, fftSize)
            f, az = fft_cal(zs, fftSize)
            vx = Acc2Vel(f, ax)
            vy = Acc2Vel(f, ay)
            vz = Acc2Vel(f, az)
            dx = Vel2Disp(f, vx)
            dy = Vel2Disp(f, vy)
            dz = Vel2Disp(f, vz)   

            ## frequency unit convert ##
            freq = f.copy()
            if self.radioButton_Hz.isChecked():
                freq *= SpectrumParameter["Hz"]
            else:
                freq *= SpectrumParameter["RPM"]
                pass

            ## save data ##
            self.Data = {"Sig": np.array([xs, ys, zs]).T,
                         "Acc": np.array([ax, ay, az]).T,
                         "Vel": np.array([vx, vy, vz]).T,
                         "Disp": np.array([dx, dy, dz]).T}











            ## ---- update Timewave and spectrum data ---- ##
            ## TimeWave update ##
            self.widget_TimeWaveform.data = {"t": list(range(acqData["Data"].shape[0])), "data": np.array([xs, ys, zs]).T}                

            ## Spectrum update ##
            # freq = np.array(list(range(len(f))))


            if acqParas["SpectrumType"] == "Vel":
                self.widget_Spectrum.data = {"t": freq, "data": np.array([vx, vy, vz]).T}
            elif acqParas["SpectrumType"] == "Disp":
                self.widget_Spectrum.data = {"t": freq, "data": np.array([dx, dy, dz]).T}
            else:
                 self.widget_Spectrum.data = {"t": freq, "data": np.array([ax, ay, az]).T} 
                

    def calOAIndex(self):        
        ## ---- calculate OA index ---- ##
        ## cal index frequency range ##
        ChannelName = MonitoringChannel[str(self.comboBox_MonitoringChannel.currentIndex())]
        xRange = self.FilterParameters["Acc"]["FilterRange"]
        
        vRange = self.FilterParameters["Vel"]["FilterRange"]
        dRange = self.FilterParameters["Disp"]["FilterRange"]

        ## Acc ##
        UnitScale = self.FilterParameters["Acc"]["Unit"][self.FilterParameters["Acc"]["CurrentUnitIndex"]][1]
        aRms = eval("calOA2(a%s, f, FreqLower=%s, FreqUpper=%s)"%(ChannelName, xRange[0], xRange[1])) * UnitScale
        acqData["Monitor"]["OA"]["MonitorIndex"]["Acc"]["Value"] = aRms

        ## Vel ##
        UnitScale = self.FilterParameters["Vel"]["Unit"][self.FilterParameters["Vel"]["CurrentUnitIndex"]][1]
        vRms = eval("calOA2(v%s, f, FreqLower=%s, FreqUpper=%s)"%(ChannelName, vRange[0], vRange[1])) * UnitScale
        acqData["Monitor"]["OA"]["MonitorIndex"]["Vel"]["Value"] = vRms

        ## Disp ##        
        UnitScale = self.FilterParameters["Disp"]["Unit"][self.FilterParameters["Disp"]["CurrentUnitIndex"]][1]                
        dRms = eval("calOA2(d%s, f, FreqLower=%s, FreqUpper=%s)"%(ChannelName, dRange[0], dRange[1])) * UnitScale
        acqData["Monitor"]["OA"]["MonitorIndex"]["Disp"]["Value"] = dRms



# # # # # #                 ## update lineEdit ##
# # # # # #                 self.lineEdit_Acc.setText(str(np.around(aRms, 3)))
# # # # # #                 self.lineEdit_Vel.setText(str(np.around(vRms, 3)))
# # # # # #                 self.lineEdit_Disp.setText(str(np.around(dRms, 3)))




# # # # # # UnitStr = FilterParameters["Acc"]["Unit"][FilterParameters["Acc"]["CurrentUnitIndex"]][0]
# # # # # # UnitStr = FilterParameters["Vel"]["Unit"][FilterParameters["Vel"]["CurrentUnitIndex"]][0]
# # # # # # UnitStr = FilterParameters["Disp"]["Unit"][FilterParameters["Disp"]["CurrentUnitIndex"]][0]
# # # # # # self.label_AccUnit.setText(UnitStr)    ## update panel's unit
# # # # # # self.label_VelUnit.setText(UnitStr)    ## update panel's unit
# # # # # #  self.label_DispUnit.setText(UnitStr)    ## update panel's unit           









# # # # # # # #                 ## ---- plot spectrum cursor and order line ---- ##
# # # # # # # #                 self.widget_Spectrum.SpectrumPlot = True

# # # # # # # #                 ## get 1X line data ##
# # # # # # # #                 self.Y = []
# # # # # # # #                 for i in range(3):
# # # # # # # #                     data = [self.widget_Spectrum.data["t"], self.widget_Spectrum.data["data"][:, i]]
# # # # # # # #                     x, y = self.widget_Spectrum.getXY(self.widget_Spectrum.CursorPos, data)
# # # # # # # #                     self.Y.append(y)

# # # # # # # #                 self.lineEdit_CursorFreq.setText(str(np.around(x, 3)))
# # # # # # # #                 self.lineEdit_CursorXValue.setText(str(np.around(Y[0], 6)))
# # # # # # # #                 self.lineEdit_CursorYValue.setText(str(np.around(Y[1], 6)))
# # # # # # # #                 self.lineEdit_CursorZValue.setText(str(np.around(Y[2], 6)))
# # # # # # # #                 pass

# # # # # # # #                 ## ---- OA monitor for type(Acc, Vel, Disp) ---- ##
# # # # # # # #                 for OAType in ["Acc", "Vel", "Disp"]:
# # # # # # # #                     if acqData["Monitor"]["OA"]["IsMonitor"][OAType]:
# # # # # # # #                         OAValue = acqData["Monitor"]["OA"]["MonitorIndex"][OAType]["Value"]
# # # # # # # #                         OVLimit = acqData["Monitor"]["OA"]["MonitorIndex"][OAType]["Limit"]
# # # # # # # #                         acqData["Monitor"]["OA"]["MonitorIndex"][OAType]["Status"] = OAMonitor(OAValue, OVLimit)
# # # # # # # #                         pass
# # # # # # # #                     else:
# # # # # # # #                         acqData["Monitor"]["OA"]["MonitorIndex"][OAType]["Status"] = None
# # # # # # # #                     pass
                
# # # # # # # #                 ## ---- Band monitor calcuate ---- ##
# # # # # # # #                 if acqData["Monitor"]["Band"]["isMonitor"]:
# # # # # # # #                     print("\n")
# # # # # # # #                     for BandCh in ["0X", "1X", "2X", "3X", "4X", "5X", "6X", "7X", "8X"]:
# # # # # # # #                         BandRangeLower = acqData["Monitor"]["Band"][BandCh]["Range"][0]
# # # # # # # #                         BandRangeUpper = acqData["Monitor"]["Band"][BandCh]["Range"][1]
# # # # # # # #                         print(BandRangeLower, BandRangeUpper)
# # # # # # # #                         for Ch in ["X", "Y", "Z"]:
# # # # # # # #                             Limit = acqData["Monitor"]["Band"][BandCh]["OA"][Ch]["Limit"]
# # # # # # # #                             exec('BandValue, BandStatus = BandMonitor(v%s[BandRangeLower:BandRangeUpper], f[BandRangeLower:BandRangeUpper], Limit)'%(Ch.lower()))
# # # # # # # #                             exec('acqData["Monitor"]["Band"][BandCh]["OA"][Ch]["Value"] = BandValue')
# # # # # # # #                             exec('acqData["Monitor"]["Band"][BandCh]["OA"][Ch]["Status"] = BandStatus')
# # # # # # # #                             pass
# # # # # # # #                         pass
# # # # # # # #                     pass
# # # # # # # #                 pass
# # # # # # # #             except:
# # # # # # # #                 self.textEdit.append("資料更新失敗!")
# # # # # # # #                 print("updata failure!".upper())
# # # # # # # #                 pass
# # # # # # # #         pass


    def updateAcqDataParameters(self):
        global acqData
        acqData["SampleSize"] = int(self.comboBox_SampleSize.currentText())
        acqData["Amp"] = int(self.comboBox_AccelerlometerRange.currentIndex()) + 1
        acqParas["ConvertUnit"] = SensorUnit[str(self.comboBox_SensorUnit.currentIndex())]        
        acqParas["SpectrumType"] = SpectrumType[str(self.comboBox_SpectrumType.currentIndex())]
        acqDevice.SampleSize = acqData["SampleSize"]
        acqDevice.AccelerometerRange = AccelerometerRange[str(self.comboBox_AccelerlometerRange.currentIndex())]        
        pass

    ## ---- update ui window ---- ##
    def updateUiWindow(self):
        pass

    def MainLoop(self):
        ## ---- check acq connection ---- ##
        self.acqCheckConnection()

        ## ---- update data ----##
        if not self.acqDataThread._isAcqing:
            self.acqDataThread.start()
            self.updateData()
            pass

        ## ---- update acq parameters and data ---- ##
        self.updateAcqDataParameters(acqData)





        # # # # # # # ## ---- update window's parameter setting ---- ##
        # # # # # # # self.lineEdit_FreqencyMax.setText(str(int(acqData["SampleSize"] / 2)))
        # # # # # # # # SpectrumParameter["OrderNum"] = int((acqData["SampleSize"] / 2) / self.widget_Spectrum.pos)
        # # # # # # # # if SpectrumParameter["OrderNum"] > 15:
        # # # # # # # #     SpectrumParameter["OrderNum"] = 15
        # # # # # # # # if SpectrumParameter["Min"] < 0:
        # # # # # # # #     SpectrumParameter["Min"] = 0
        # # # # # # # # if  SpectrumParameter["Min"] > int(acqData["SampleSize"] / 2):
        # # # # # # # #     SpectrumParameter["Max"] == int(acqData["SampleSize"] / 2)

        # # # # # # # ## ---- update cursor and order positon and range ---- ##    
        # # # # # # # if self.checkBox_CursorPosMax.isChecked() and self.widget_Spectrum.data is not None:
        # # # # # # #     idx = self.comboBox_MonitoringChannel.currentIndex()
        # # # # # # #     self.widget_Spectrum.CursorPos = self.widget_Spectrum.data["data"][:, idx].argmax()
        # # # # # # #     pass

        # # # # # # # CursorPos = self.widget_Spectrum.CursorPos
        # # # # # # # OrderPos = self.widget_Spectrum.OrderPos 
        # # # # # # # if self.radioButton_Hz.isChecked():     
        # # # # # # #     self.widget_Spectrum.CursorPosMin = 0
        # # # # # # #     self.widget_Spectrum.CursorPosMax = int(acqData["SampleSize"] / 2)
        # # # # # # #     self.widget_Spectrum.OrderPosMin = 0
        # # # # # # #     self.widget_Spectrum.OrderPosMax = int(acqData["SampleSize"] / 2)
        # # # # # # #     self.RPMConvertFlag = True 
        # # # # # # #     if self.HzConvertFlag:
        # # # # # # #         self.widget_Spectrum.CursorPos = CursorPos / SpectrumParameter["RPM"]
        # # # # # # #         self.widget_Spectrum.OrderPos = OrderPos / SpectrumParameter["RPM"]
        # # # # # # #         self.HzConvertFlag = False
        # # # # # # #         pass                  
        # # # # # # #     pass
        # # # # # # # if self.radioButton_RPM.isChecked():
        # # # # # # #     self.widget_Spectrum.CursorPosMin = 0 * SpectrumParameter["RPM"]
        # # # # # # #     self.widget_Spectrum.CursorPosMax = int(acqData["SampleSize"] / 2) * SpectrumParameter["RPM"]
        # # # # # # #     self.widget_Spectrum.OrderPosMin = 0 * SpectrumParameter["RPM"]
        # # # # # # #     self.widget_Spectrum.OrderPosMax = int(acqData["SampleSize"] / 2) * SpectrumParameter["RPM"]
        # # # # # # #     self.HzConvertFlag = True
        # # # # # # #     if self.RPMConvertFlag:
        # # # # # # #         self.widget_Spectrum.CursorPos = CursorPos * SpectrumParameter["RPM"]
        # # # # # # #         self.widget_Spectrum.OrderPos = OrderPos * SpectrumParameter["RPM"]
        # # # # # # #         self.RPMConvertFlag = False
        # # # # # # #         pass            
        # # # # # # #     pass




        # # # # ## set curosr limit range ##
        # # # # if self.widget_Spectrum.Cursor is not None:
        # # # #     self.widget_Spectrum.Cursor.setBounds([self.widget_Spectrum.CursorPosMin, self.widget_Spectrum.CursorPosMax])
        # # # # ## set curosr limit range ##
        # # # # if self.widget_Spectrum.Order is not None:
        # # # #     self.widget_Spectrum.Order1X.setBounds([self.widget_Spectrum.OrderPosMin, self.widget_Spectrum.OrderPosMax])




        # # # # # # # # if not self.checkBox_OrderEnable.isChecked():
        # # # # # # # #     self.widget_Spectrum.OrderPos = 0
        # # # # # # # #     self.PosInitial = False
        # # # # # # # # else:
        # # # # # # # #     if not self.PosInitial:
        # # # # # # # #         self.widget_Spectrum.OrderPos = self.widget_Spectrum.CursorPos
        # # # # # # # #         self.PosInitial = True
        # # # # # # # #     pass




        ## ---- update pyqt ---- ##
        if acqData["Data"] is not None:
            self.widget_TimeWaveform.updateFigure()
            self.widget_Spectrum.updateFigure()



            # # # ##################################################
            # # # if self.widget_Spectrum.Cursor is not None:
            # # #     self.widget_Spectrum.Cursor.setBounds([0, int(acqData["SampleSize"] / 2)])
            # # # if self.widget_Spectrum.Order is not None:
            # # #     self.widget_Spectrum.Order1X.setBounds([0, int(acqData["SampleSize"] / 2)])
            ## setting y label ##
            ###################################################

            self.widget_TimeWaveform.YLabel = "g"
            self.widget_Spectrum.YLabel = SpectrumUnit[str(self.comboBox_SpectrumType.currentIndex())]           
            
            ## update OA status ##
            for OAType in ["Acc", "Vel", "Disp"]:
                if acqData["Monitor"]["OA"]["MonitorIndex"][OAType]["Status"] is None:
                    exec('self.lineEdit_%s.setStyleSheet("background: white")'%(OAType))
                    continue
                if acqData["Monitor"]["OA"]["MonitorIndex"][OAType]["Status"]:
                    exec('self.lineEdit_%s.setStyleSheet("background: red")'%(OAType))
                else:
                    exec('self.lineEdit_%s.setStyleSheet("background: green")'%(OAType))
                    pass
                pass
            
            ## update Band status ##
            if acqData["Monitor"]["Band"]["isMonitor"]:
                self.ui_SettingBand.ShowTableData()
                pass
            pass
        pass

    def PosChangeAdd(self):
        if self.radioButton_Hz.isChecked():
            self.widget_Spectrum.CursorPos += 1
        else:
            self.widget_Spectrum.CursorPos += 60
        pass

    def PosChangeSub(self):
        if self.radioButton_Hz.isChecked():
            self.widget_Spectrum.CursorPos -= 1
        else:
            self.widget_Spectrum.CursorPos -= 60
        pass

    def OutputMessage(self):
        self.textEdit.append("功能建置中!")
        pass


if __name__ == '__main__':
    import sys
    app = QtWidgets.QApplication(sys.argv)
    Window = QtWidgets.QMainWindow()
    oWindow = MainWindow(Window)
    Window.show()
    sys.exit(app.exec_())
# okay decompiling Windows.pyc