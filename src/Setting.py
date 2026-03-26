

acqData = {
    "Data": None, "SampleSize": 800, "TimeStamp": None, "Amp":0.1, "Freq": 159.2, 
}


acqParameters = {
    "ConvertUnit": 1.0, "SpectrumType": None, "SampleTime": 1, "isFilter": False
}


MonitorIndex = {"X": {"Status": None, "Value": None, "Limit": None},
                "Y": {"Status": None, "Value": None, "Limit": None},
                "Z": {"Status": None, "Value": None, "Limit": None},
}                

MonitorIndexChannel = {"Acc": {"Status": None, "Value": None, "Limit": None},
                       "Vel": {"Status": None, "Value": None, "Limit": None},
                       "Disp": {"Status": None, "Value": None, "Limit": None},
}    


MonitorParameters = {
    "Monitor": {"OA": {"IsMonitor": {"Acc": False, "Vel": False, "Disp": False}, "MonitorIndex": MonitorIndexChannel},
                "Band": {"0X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "1X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "2X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "3X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "4X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "5X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "6X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "7X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "8X": {"IsMonitor": False, "Range": [None, None],"OA": MonitorIndex},
                         "isMonitor": None},
                "AutoBand": None,
                "MonitorFlag": False, 
    }
}





SensorConnectParameter = {
    "COM": "CMO1", 
    "MAC": "CA:B8:31:00:00:59",
    "Simulator": True,
    "ConnectionStatus": False
}

SensorUnit = {
    "0": 1.0,
    "1": 9800.0
}

SpectrumType = {
    "0": None,
    "1": "Vel",
    "2": "Disp"
}

SpectrumUnit = {
    "0": "g",
    "1": "mm/s",
    "2": "um"
}

MonitoringChannel = {
    "0": "x",
    "1": "y",
    "2": "z"
}

AccelerometerRange = {
    "0": "2G",
    "1": "4G",
    "2": "8G",
    "3": "16G"
}

SpectrumParameter = {
    "Hz": 1,
    "RPM": 60,
    "OrderNum": 10,
    "Min": 0,
    "Max": 120
}

## --------------------------------------------------- ##
FilterParameters = {
    "Acc": {"FilterOption": {"0": [10, 10000], "1": [500, 10000], "2": [2000, 10000], "3": [10, 9999]}, 
            "Unit": {"0": ["g", 1.0], "1": ["mm/s^2", 9.8]},
            "CurrentOptionIndex": "0",
            "CurrentUnitIndex": "0",
            "FilterRange": [10, 10000]},

    "Vel": {"FilterOption": {"0": [10, 1000], "1": [10, 5000], "2": [10, 999]}, 
            "Unit": {"0": ["mm/s", 1.0], "1": ["inch/s", 0.03937007874]},
            "CurrentOptionIndex": "0",
            "CurrentUnitIndex": "0", 
            "FilterRange": [10, 1000]},

    "Disp": {"FilterOption": {"0": [10, 1000], "1": [10, 999]}, 
            "Unit": {"0": ["um", 1.0], "1": ["inch", 0.00000328]},
            "CurrentOptionIndex": "0",
            "CurrentUnitIndex": "0", 
            "FilterRange": [10, 1000]},
}
pass