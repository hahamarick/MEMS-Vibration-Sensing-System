from scipy import signal
from random import randint
import numpy as np


def gene_signal(sampling_rate=2048, amp=1, freq=15, phase=0):
    t = np.arange(0, 1.0, 1.0 / sampling_rate)
    return amp * np.sin(2 * np.pi * freq * t + (phase / 180 * np.pi))

def gene_acq_data(sampling_rate=1024, amp=None, freq=None, num=1):
    if amp is None:
        amp = 1.0 + (0.1 * np.random.random())
    if freq is None:
        freq = randint(5, 25)
    sig = 0.1 * np.random.random(sampling_rate)
    for idx in range(num):
        # amp = amp * ((num-idx) / num) * np.random.random()
        # amp = np.random.random()
        sig += gene_signal(sampling_rate=sampling_rate, amp=amp, freq=freq*(idx+1))
    return sig

def fft_cal(xs, fft_size):
    xf = np.fft.rfft(xs) / fft_size
    freqs = np.linspace(0, fft_size / 2, int(fft_size / 2 + 1))
    #xfp = 20 * np.log10(np.clip(np.abs(xf), 1e-20, 1e100))
    xfp = 2 * np.abs(xf)
    return freqs, xfp

## 低通訊號濾波
def butter_lowpass(cutoff, fs, order=5):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = signal.butter(order, normal_cutoff, btype='low', analog=False)
    return b, a

def butter_lowpass_filter(data, cutoff, fs, order=5):
    b, a = butter_lowpass(cutoff, fs, order=order)
    y = signal.lfilter(b, a, data)
    return y

## 高通訊號濾波
def butter_highpass(cutoff, fs, order=5):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = signal.butter(order, normal_cutoff, btype='high', analog=False)
    return b, a

def butter_highpass_filter(data, cutoff, fs, order=5):
    b, a = butter_highpass(cutoff, fs, order=order)
    y = signal.lfilter(b, a, data)
    return y
    
## 計算速度頻譜
def Acc2Vel(freqs, spectrum_acc):
    spectrum_vel = np.zeros_like(spectrum_acc)
    spectrum_vel[1:] = spectrum_acc[1:] * 9800 / (2 * np.pi * freqs[1:])
    # spectrum_vel = np.zeros((len(spectrum_acc), ), dtype=np.float32)
    # for i in range(1, len(spectrum_acc)):
    #     spectrum_vel[i] = spectrum_acc[i] * 9800 / (2 * np.pi * freqs[i])
    return spectrum_vel

## 計算位移頻譜
def Vel2Disp(freqs, spectrum_vel):
    spectrum_disp = np.zeros_like(spectrum_vel)
    spectrum_disp[1:] = spectrum_vel[1:] * 1000 / (2 * np.pi * freqs[1:])
    return spectrum_disp

## 計算位移頻譜
def Acc2Disp(freqs, spectrum_acc):
    spectrum_disp = np.zeros_like(spectrum_acc)
    spectrum_vel = Vel2Disp(freqs, spectrum_acc)
    spectrum_disp[1:] = spectrum_vel[1:] * 1000 / (2 * np.pi * freqs[1:])
    return spectrum_disp

def butter_highpass_filter(data, cutoff, fs, order=5):
    b, a = butter_highpass(cutoff, fs, order=order)
    y = signal.lfilter(b, a, data)
    return y

def calOA(Freq, FreqLower=10, FreqUpper=1000, type=0):
    if len(Freq[FreqLower:FreqUpper]) == 0:
        print("ZeroDivisionError: division by zero".upper())
        return 0

    if type == 0:
        Value = np.power((sum(np.power(Freq[FreqLower:FreqUpper], 2))), 0.5)
    elif type == 1:
        Value = np.power((sum(np.power(Freq[FreqLower:FreqUpper], 2))), 0.5) * 0.707    
    return Value

def calOA2(Amp, Freq, FreqLower=10, FreqUpper=1000, type=0):
    Value = 0
    for i in range(len(Freq)):
        if FreqLower <= Freq[i] and Freq[i] <= FreqUpper:
            Value += Amp[i]*Amp[i]
            pass
        pass
    Value = np.power(Value, 0.5)
    if type == 1:
        Value *= 0.707
        pass
    return Value           

## 計算OA值
# # # def calOA(freqs, spectrum):
# # #     freqs_min = 10
# # #     freqs_max = 1000
# # #     OA = 0.0
# # #     for i in range(len(spectrum)):
# # #         if freqs[i] >= freqs_min and freqs[i] <= freqs_max:
# # #             OA += np.power(spectrum[i], 2)
# # #     return OA


def OAMonitor(OAValue, OVLimit):
    if OAValue > OVLimit:
        return True
    else:
        return False
    pass

def BandMonitor(BandAmp, BandFreq, BandOALimit):
    BandOAValue = calOA2(BandAmp, BandFreq, FreqLower=0, FreqUpper=len(BandFreq))
    if BandOAValue > BandOALimit:
        return BandOAValue, True
    else:
        return BandOAValue, False
    pass

def acqDataMonitor():
    
    pass

if __name__ == '__main__':
    freq = range(0, 10, 1)
    amp = range(0, 10, 1)
    limit = 5

    ret = BandMonitor(amp[0:11], freq[0:11], limit)


    # # # import matplotlib.pyplot as plt
    # # # sig = gene_signal(sampling_rate=2048, amp=1, freq=159.2)
    # # # print(sig)
    # # # f, a = fft_cal(sig, fft_size=2048)
    # # # print(f, a)

    # # # vel = acc2vel(f, a)
    # # # print(vel)

    # # # rms = calRMS(vel, FreqLower=50)
    # # # print(rms)

    # # # plt.figure()
    # # # plt.subplot(2, 1, 1)
    # # # plt.plot(sig)
    # # # plt.subplot(2, 1, 2)
    # # # plt.plot(f, a)
    # # # plt.plot(vel)
    # # # plt.show()