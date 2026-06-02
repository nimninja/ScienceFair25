import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model
import streamlit as st

from paths import stemi_model_path

# Set a fixed maximum length for the ECG signals (adjust based on your data)
max_length = 1251  # Adjust this value based on your data

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = load_model(str(stemi_model_path()))
    return _model

# Function to preprocess ECG data
def preprocess_ecg_data(file_path):
    """
    Load and preprocess an ECG signal from a CSV file.

    Steps:
    1. Load the CSV file (skip the header row).
    2. Convert the data to a 1D NumPy array of floats.
    3. Pad or truncate the signal to match `max_length`.
    4. Normalize the signal (0 to 1250 scale).
    5. Reshape the signal for model prediction.
    """
    # Load the CSV file containing the ECG signal, skipping the header row
    df = pd.read_csv(file_path, header=0)  # Skips the first row, assuming headers are X, Y
    signal = df['Y'].values  # Assuming 'Y' column contains the ECG data (adjust if different)

    # Convert all values to float (fix TypeError)
    signal = signal.astype(float)

    # Ensure the signal has a fixed length
    if len(signal) < max_length:
        # Pad with zeros if too short
        signal = np.pad(signal, (0, max_length - len(signal)), mode='constant')
    else:
        # Truncate if too long
        signal = signal[:max_length]

    # Normalize the ECG signal (scale from 0 to 1250 -> range [0,1])
    signal = signal / 1250.0

    # Reshape for model input (samples, time steps, features)
    signal = signal.reshape(1, max_length, 1)

    return signal



# Function to predict whether the ECG signal indicates STEMI or Non-STEMI
def predict_stemi(file_path):
    """
    Predict whether an ECG signal indicates STEMI or Non-STEMI.

    Steps:
    1. Preprocess the ECG data.
    2. Use the trained model to make a prediction.
    3. Convert the model's output into a human-readable label.
    """
    # Preprocess the ECG data
    signal = preprocess_ecg_data(file_path)

    # Predict using the trained model
    prediction = _get_model().predict(signal)

    # Convert prediction to label (0 = Non-STEMI, 1 = STEMI)
    label = 'STEMI' if prediction > 0.5 else 'Non-STEMI'
    st.write((f"Prediction: {label}"))
    return label
