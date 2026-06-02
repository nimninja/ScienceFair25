import wfdb
import numpy as np
import scipy.signal as signal
import statistics
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
import streamlit as st

def bandpass_filter(image, ecg_signal, fs=250, lowcut=5, highcut=15, order=1):
  if image:
    rd_record = wfdb.rdrecord(ecg_signal)
    rd_rdsamp = wfdb.rdsamp(ecg_signal)
    new_array = []

    for i in rd_rdsamp[0]:
      new_array.append(i[1])
  else:
    print(ecg_signal)
    df2 = pd.read_csv(ecg_signal, index_col=False)
    df2.drop(df2.columns[0], axis=1, inplace = True)
    new_array = df2[df2.columns[0]].tolist()
    plt.plot(new_array)



  lead2 = new_array
  nyquist = 0.5 * fs  # Nyquist frequency
  low = lowcut / nyquist
  high = highcut / nyquist

  # Design a Butterworth bandpass filter
  b, a = signal.butter(order, [low, high], btype="band")

  # Apply zero-phase filtering to avoid phase distortion
  filtered_signal = signal.filtfilt(b, a, lead2)

  return filtered_signal, lead2

def pan_tompkins(image, ecg_signal, fs=250):
  #Calls bandpass filter function, returning filtered ecg
  new_ecg, old_ecg = bandpass_filter(image, ecg_signal, 500)

  #Differentiates signal
  diff_signal = np.diff(new_ecg)

  #Square Signal
  squared_signal = diff_signal ** 2

  #Moving Window Integration (MWI)
  window_size = int(0.150 * fs)  # 150ms window
  mwi_signal = np.convolve(squared_signal, np.ones(window_size)/window_size, mode='same')

  #find peaks for RR-interval
  peaks, _ = signal.find_peaks(mwi_signal, height=np.mean(mwi_signal), distance=50)

  return peaks, mwi_signal, old_ecg

directory = r"/content/drive/MyDrive/testng"
data = []


for file in Path(directory).rglob('*'):
        if file.is_file():
            with file.open('r') as f:

              peaks, new_ecg, old_ecg = pan_tompkins(False, file, 250)

              rr_ints = []

              for i in range(1, len(peaks)):
                rr_ints.append(peaks[i] - peaks[i-1])

              for i in range(len(rr_ints)):
                rr_ints[i] = rr_ints[i]*2



              rr_mean = statistics.mean(rr_ints)

              rr_stdev = (round(np.std(rr_ints, ddof=1)))

              rr_20 = 0
              for i in range(1,len(rr_ints)):
                if abs(rr_ints[i] - rr_ints[i-1]) > 20:
                  rr_20 += 1

              prr_20 = 100*(rr_20/(len(rr_ints) - 1))

              rr_30 = 0
              for i in range(1,len(rr_ints)):
                if abs(rr_ints[i] - rr_ints[i-1]) > 30:
                  rr_30 += 1
              prr_30 = 100*(rr_30/(len(rr_ints) - 1))

              rr_6_25 = 0
              for i in range(1,len(rr_ints)):
                if abs(rr_ints[i] - rr_ints[i-1]) > 6.25:
                  rr_6_25 += 1
              prr_6_25 = 100*(rr_6_25/(len(rr_ints) - 1))

              rr_50 = 0
              for i in range(1,len(rr_ints)):
                if abs(rr_ints[i] - rr_ints[i-1]) > 50:
                  rr_50 += 1
              prr_50 = 100*(rr_50/(len(rr_ints) - 1))

              data.append([rr_mean, rr_stdev, prr_20, prr_30, prr_6_25, prr_50, "Bradycardia"])
              print(rr_ints)
              plt.figure(figsize=(12, 5))
              plt.plot(new_ecg, label='ECG Signal', linewidth=1)
              plt.scatter(peaks, [new_ecg[i] for i in peaks], color='red', label='Detected Peaks', s=20, zorder=3)
              plt.xlabel('Sample')
              plt.ylabel('Amplitude')
              plt.grid(True, linestyle='--', alpha=0.7)
              plt.legend(loc='upper right')
              plt.show()
              st.pyplot(plt.show())





