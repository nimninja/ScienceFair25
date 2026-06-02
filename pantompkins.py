import wfdb
import numpy as np
import scipy.signal as signal
import statistics
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

def bandpass_filter(image, ecg_signal, fs=250, lowcut=5, highcut=15, order=1):
    if image:
        rd_record = wfdb.rdrecord(ecg_signal)
        rd_rdsamp = wfdb.rdsamp(ecg_signal)
        new_array = [i[1] for i in rd_rdsamp[0]]
    else:
        df2 = pd.read_csv(ecg_signal, index_col=False)
        df2.drop(df2.columns[0], axis=1, inplace=True)
        new_array = df2[df2.columns[0]].tolist()

    lead2 = new_array
    nyquist = 0.5 * fs
    low, high = lowcut / nyquist, highcut / nyquist

    # Bandpass filter
    b, a = signal.butter(order, [low, high], btype="band")
    filtered_signal = signal.filtfilt(b, a, lead2)

    return filtered_signal, lead2

def pan_tompkins(image, ecg_signal, fs=250):
    new_ecg, old_ecg = bandpass_filter(image, ecg_signal, fs)
    df2 = pd.read_csv(ecg_signal, index_col=False)
    df2.drop(df2.columns[0], axis=1, inplace=True)
    new_array = df2[df2.columns[0]].tolist()

    diff_signal = np.diff(new_array)
    squared_signal = diff_signal ** 2

    # Moving Window Integration (MWI)
    window_size = int(0.150 * fs)
    mwi_signal = np.convolve(squared_signal, np.ones(window_size)/window_size, mode='same')

    # Find peaks
    peaks, _ = signal.find_peaks(mwi_signal, distance=200, height=max(mwi_signal) * 0.5)

    return peaks, mwi_signal, new_ecg

directory = r"/content/drive/MyDrive/testng"
data = []
file_count = 0  # Counter for processed files

for file in Path(directory).rglob('*'):
    if file.is_file():
        with file.open('r'):
            if file_count >= 1000:  # Stop after 500 files
                break
            file_count += 1

            print(f"Processing file {file_count}: {file}")
            peaks, new_ecg, old_ecg = pan_tompkins(False, file, 250)

            rr_ints = [peaks[i] - peaks[i-1] for i in range(1, len(peaks))]
            rr_ints = [rr * 2 for rr in rr_ints]  # Scale

            rr_mean = statistics.mean(rr_ints)
            rr_stdev = round(np.std(rr_ints, ddof=1))

            def calc_prr(threshold):
                return 100 * sum(abs(rr_ints[i] - rr_ints[i-1]) > threshold for i in range(1, len(rr_ints))) / (len(rr_ints) - 1)

            data.append([rr_mean, rr_stdev, calc_prr(20), calc_prr(30), calc_prr(6.25), calc_prr(50), "Bradycardia"])

df = pd.DataFrame(data, columns=['mean', 'stdev', 'prr20', 'prr_30', 'prr_6.25', 'prr_50', 'label'])
