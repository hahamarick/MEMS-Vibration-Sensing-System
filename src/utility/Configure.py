# uncompyle6 version 3.8.0
# Python bytecode 3.7.0 (3394)
# Decompiled from: Python 3.7.7 (tags/v3.7.7:d7c567b08f, Mar 10 2020, 10:41:24) [MSC v.1900 64 bit (AMD64)]
# Embedded file name: utility\Configure.py
# Compiled at: 2022-06-22 13:23:57
# Size of source mod 2**32: 537675575 bytes
import xml.etree.ElementTree as ET

class Configure(object):
    @staticmethod
    def getRootContent(RootName, XmlFileName='config.xml'):
        tree = ET.parse(XmlFileName)
        root = tree.getroot()
        result = root.find(RootName)
        return result

    def __init__(self, XmlFileName='config.xml'):
        self.XmlFileName = XmlFileName
        RootContent = self.getRootContent('SensorConnection', XmlFileName)
        self.SensorConnection = {'COM':RootContent.find('COM').text, 
                                 'MAC':RootContent.find('MAC').text, 
                                 'Accelerometer_Range':RootContent.find('Accelerometer_Range').text,
                                 'Sampling_Frequency':RootContent.find('Sampling_Frequency').text}
        RootContent = self.getRootContent('Record', XmlFileName)
        self.Record = {'RecodeFolderPath':RootContent.find('RecodeFolderPath').text}


if __name__ == '__main__':
    from Configure import Configure
    config = Configure(XmlFileName=r'D:\demo\main\config.xml')
    print(config)
    pass
# okay decompiling utility.Configure.pyc
