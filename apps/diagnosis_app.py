import os
import statistics
import datetime
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile

import bootstrap  # noqa: F401 — adds src/ to sys.path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier

import paths  # noqa: F401
from paths import PROJECT_ROOT, INPUT_DIR, FINAL_DIR, TRAINING_DIR
from digitization import main
from pantompkins import pan_tompkins
from stemidl import predict_stemi
from pymongo_test_insert import collection_name

os.chdir(PROJECT_ROOT)

st.set_page_config(page_title="Diagnosis")
st.sidebar.success("Select a page")
st.set_option("client.showErrorDetails", False)
st.title(":red[Diagnosis]")

ECG = st.file_uploader("Upload Scanned ECG")

with st.form("my_form"):
    days = st.number_input("Days since last ECG (0 if first)", step=1)
    st.write("Fill out patient details")
    name = st.text_input("Patient Name", placeholder="Doe, John")
    age = st.number_input("Age", step=1)
    gender = st.selectbox("Gender", placeholder="Choose an Option", options=("Male", "Female"))
    ethnicity = st.selectbox(
        "Ethnicity",
        ("African American", "Asian", "Caucasian", "Native American", "Hispanic", "White"),
        placeholder="Choose an Option",
    )
    weight = st.number_input("Weight (Kg)", step=1.00)
    submitted = st.form_submit_button("Submit")

if ECG is not None and submitted:
    ecg_bytes = ECG.getvalue()
    st.image(ecg_bytes)

    data = []
    rr_mean = rr_stdev = prr_20 = prr_30 = prr_6_25 = prr_50 = 0

    with NamedTemporaryFile(dir=PROJECT_ROOT, delete=False, suffix=".jpg") as f:
        f.write(ecg_bytes)
        temp_path = f.name

    subdirs = main(temp_path, False)
    os.remove(temp_path)

    ii10s_csv = INPUT_DIR / "II10s.jpg.csv"
    if ii10s_csv.is_file():
        ii10s_csv.unlink()

    shutil.move(subdirs[5], str(INPUT_DIR))

    for file in INPUT_DIR.rglob("*"):
        if not file.is_file():
            continue
        with file.open("r") as fh:
            peaks, new_ecg, old_ecg = pan_tompkins(False, file, 250)

            rr_ints = []
            for i in range(1, len(peaks)):
                rr_ints.append(peaks[i] - peaks[i - 1])
            for i in range(len(rr_ints)):
                rr_ints[i] = rr_ints[i] * 2

            rr_mean = statistics.mean(rr_ints)
            rr_stdev = round(np.std(rr_ints, ddof=1))

            rr_20 = sum(1 for i in range(1, len(rr_ints)) if abs(rr_ints[i] - rr_ints[i - 1]) > 20)
            prr_20 = 100 * (rr_20 / (len(rr_ints) - 1)) if len(rr_ints) > 1 else 0

            rr_30 = sum(1 for i in range(1, len(rr_ints)) if abs(rr_ints[i] - rr_ints[i - 1]) > 30)
            prr_30 = 100 * (rr_30 / (len(rr_ints) - 1)) if len(rr_ints) > 1 else 0

            rr_6_25 = sum(1 for i in range(1, len(rr_ints)) if abs(rr_ints[i] - rr_ints[i - 1]) > 6.25)
            prr_6_25 = 100 * (rr_6_25 / (len(rr_ints) - 1)) if len(rr_ints) > 1 else 0

            rr_50 = sum(1 for i in range(1, len(rr_ints)) if abs(rr_ints[i] - rr_ints[i - 1]) > 50)
            prr_50 = 100 * (rr_50 / (len(rr_ints) - 1)) if len(rr_ints) > 1 else 0

            data.append([rr_mean, rr_stdev, prr_20, prr_30, prr_6_25, prr_50])

            fig, ax = plt.subplots(figsize=(12, 5))
            ax.plot(new_ecg, label="ECG Signal", linewidth=1)
            ax.scatter(peaks, [new_ecg[i] for i in peaks], color="red", label="Detected Peaks", s=20, zorder=3)
            ax.set_xlabel("Sample")
            ax.set_ylabel("Amplitude")
            ax.grid(True, linestyle="--", alpha=0.7)
            ax.legend(loc="upper right")
            st.pyplot(fig)
            plt.close(fig)

    ml_input = FINAL_DIR / "MLINPUT.csv"
    pd.DataFrame(data, columns=["mean", "stdev", "prr20", "prr_30", "prr_6.25", "prr_50"]).to_csv(ml_input, index=False)

    AFIB_df = pd.read_csv(TRAINING_DIR / "bradycardia_data.csv")
    AFIB_test = AFIB_df.sample(frac=0.2, random_state=42)
    AFIB_X = AFIB_df.drop(AFIB_test.index)

    Sinus_df = pd.read_csv(TRAINING_DIR / "sinus_data3.csv")
    Sinus_test = Sinus_df.sample(frac=0.2, random_state=42)
    Sinus_X = Sinus_df.drop(Sinus_test.index)

    tachycardia_df = pd.read_csv(TRAINING_DIR / "tachycardia_data.csv")
    tachycardia_test = tachycardia_df.sample(frac=0.2, random_state=42)
    tachycardia_X = tachycardia_df.drop(tachycardia_test.index)

    bradycardia_df = pd.read_csv(TRAINING_DIR / "bradycardia_data.csv")
    bradycardia_test = bradycardia_df.sample(frac=0.2, random_state=42)
    bradycardia_X = bradycardia_df.drop(bradycardia_test.index)

    X = pd.concat([AFIB_X, Sinus_X, tachycardia_X, bradycardia_X], ignore_index=True)
    test_X = pd.concat([Sinus_test, AFIB_test, tachycardia_test, bradycardia_test], ignore_index=True)
    Y = X[["label"]]
    X = X.drop(columns=["label"])

    clf = RandomForestClassifier(
        n_estimators=10,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        max_features="sqrt",
        random_state=42,
        class_weight="balanced",
    )
    clf.fit(X, Y)

    features = pd.read_csv(ml_input)
    y_pred = clf.predict(features)
    st.write(y_pred[0])

    dl_input = FINAL_DIR / "DLINPUT.csv"
    shutil.move(subdirs[8], dl_input)
    label = predict_stemi(dl_input)

    patient_data = {
        "date": days,
        "name": name,
        "age": age,
        "gender": gender,
        "ethnicity": ethnicity,
        "weight": weight,
        "diagnosis_rhythm": y_pred[0],
        "diagnosis_STEMI": label,
        "rr_mean": float(rr_mean),
        "rr_stdev": rr_stdev,
        "prr_20": prr_20,
        "prr_30": prr_30,
        "prr_6.25": prr_6_25,
        "prr_50": prr_50,
        "heart_rate": (len(rr_ints) + 1) * 6,
    }
    collection_name.insert_one(patient_data)
