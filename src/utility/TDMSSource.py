from nptdms import TdmsFile, TdmsWriter, ChannelObject, GroupObject, RootObject
from random import randint
import numpy as np
import datetime
import time


class TDMSSource(object):
    def __init__(self, FileName=None, GroupName=None, ChannelName=None) -> None:
        self.FileName = FileName
        self.GroupName = GroupName
        self.ChannelName = ChannelName
        self.tdms = None
        self.GroupName = "acq_data"
        self.root_properity = {}
        self.group_properity = {}
        pass
    
    def set_file_name(self, FileName):
        self.FileName = FileName
        pass
    
    def set_gropu_name(self, GroupName):
        self.GroupName = GroupName
        pass

    def set_channel_name(self, ChannelName):
        self.ChannelName = ChannelName
        pass

    def set_root_properity(self, root_properity=None):
        self.root_properity = root_properity
        pass

    def set_group_properity(self, group_properity):
        self.group_properity = group_properity

    def write_all_tdms_data(self, datas=None):
        pass

    def get_group_name(self):
        return self.tdms.groups()

    def get_channel_name(self):
        return self.group._channels

    def load_tdms(self):
        if self.FileName is None:
            print("".upper())
            return
        self.tdms = TdmsFile.read(self.FileName)
        pass

    def read_tdms(self):
        if self.tdms is None:
            self.load_tdms_data()
        if self.tdms is None:
            print("TDMS is none!".upper())
            return None
        return self.tdms[self.GroupName][self.ChannelName]

    def read_all_tdms(self):
        pass

    def write_tmds_data(self, acq_data, mode="a"):        
        tdms_writer = TdmsWriter(self.FileName, mode)
        tdms_writer.open()
        dt_str = str(datetime.datetime.now())
        root_object = RootObject(properties={"timestamp": dt_str})
        group_object = GroupObject(dt_str, properties=self.group_properity)
        channel_object_x = ChannelObject(dt_str, "x", acq_data["Data"][:,0], properties={})
        channel_object_y = ChannelObject(dt_str, "y", acq_data["Data"][:,1], properties={})
        channel_object_z = ChannelObject(dt_str, "z", acq_data["Data"][:,2], properties={})
        tdms_writer.write_segment([root_object, group_object, channel_object_x, channel_object_y, channel_object_z])        
        tdms_writer.close()

    
def test_write(file_name="demo.tdms"):
    root_object = RootObject(properties={"timestamp": datetime.datetime.now()})
    group_object = GroupObject("acq_data", properties={})
    data_x = np.random.random(100)
    data_y = np.random.random(100)
    data_z = np.random.random(100)
    channel_object_x = ChannelObject("acq_data", "channel_x", data_x, properties={})
    channel_object_y = ChannelObject("acq_data", "channel_y", data_y, properties={})
    channel_object_z = ChannelObject("acq_data", "channel_z", data_z, properties={})

    tdms_writer = TdmsWriter(file_name)
    tdms_writer.open()
    tdms_writer.write_segment([root_object, group_object, channel_object_x, channel_object_y, channel_object_z])

    
    more_data_x = np.random.random(100)
    channel_object_x = ChannelObject("acq_data", "channel_x", data_x, properties={})
    tdms_writer.write_segment([root_object, group_object, channel_object_x])

    tdms_writer.close()


    # with TdmsWriter("my_file.tdms") as tdms_writer:
    #     # Write first segment
    #     tdms_writer.write_segment([
    #         root_object,
    #         group_object,
    #         channel_object_x, channel_object_y, channel_object_z])



    #     # # Write another segment with more data for the same channel
    #     more_data_x = np.random.random(100)
    #     # more_data_y = np.random.random(100)
    #     channel_object_x = ChannelObject("acq_data", "channel_x", more_data_x, properties={})
    #     # tdms_writer.write_segment([channel_object_x])
    #     tdms_writer.write_segment([
    #         root_object,
    #         group_object,
    #         channel_object_x])

        # channel_object = ChannelObject("acq_data", "channel_y", more_data, properties={})
        # tdms_writer.write_segment([channel_object])

        # # Write another segment with more data for the anthoer group
        # group_object2 = GroupObject("group_2", properties={
        #     "prop1": 1.2345,
        #     "prop2": False,
        # })
        # channel_object = ChannelObject("group_2", "channel_1", more_data, properties={})
        # tdms_writer.write_segment([group_object2, channel_object])



if __name__ == "__main__":
    from Vibration import *

    acqData = {"Data": None, "SampleSize": 800, "TimeStamp": None, "Amp":None, "Freq": 30}

    tdms = TDMSSource()
    tdms.FileName = "demo.tdms"
    acqData["TimeStamp"] = datetime.datetime.now()
    acqData["Data"] = np.array(
    [gene_acq_data(acqData["SampleSize"], acqData["Amp"], acqData["Freq"], num=20),
     gene_acq_data(acqData["SampleSize"], acqData["Amp"], acqData["Freq"], num=20),
     gene_acq_data(acqData["SampleSize"], acqData["Amp"], acqData["Freq"], num=20)]).T

    tdms.write_tmds_data(acqData)

    # for i in range(10):
    #     acq_data = gene_acq_data()
    #     tdms.write_tmds_data(acq_data)
    #     print(i)
    # pass



    



    # tdms_file_name = "demo2.tdms"
    # tdms_group_name = "all channels"
    # tdms_channel_name = "X"
    # tdms = TDMSSource(tdms_file_name, tdms_group_name, tdms_channel_name)

    # data = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0])
    # tdms.write_tmds_data(data)


    # print(tdms.get_group_name())
    # print(tdms.get_channel_name())
    # raw_data = tdms.read_raw_data()
    # pass



# # from nptdms import TdmsFile

# # tdms_file = TdmsFile.read("demo.tdms")
# # group = tdms_file['各通道數據']
# # channel = group['CH0']
# # channel_data = channel[:]
# # channel_properties = channel.properties


# # with TdmsFile.open("demo.tdms") as tdms_file:
# #     group = tdms_file['group']
# #     channel = group['channel']
# #     channel_data = channel[:]

# # pass

