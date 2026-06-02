import os

import streamlit as st
from digitization import main
from tempfile import NamedTemporaryFile
import statistics
from pantompkins import pan_tompkins
import numpy as np
import pandas as pd
from pathlib import Path
from pan import pan_tompkins
import matplotlib.pyplot as plt
import shutil
from stemidl import preprocess_ecg_data, predict_stemi
from pymongo_test_insert import collection_name
import datetime


st.set_page_config(
    page_title="Diagnosis"
)


st.sidebar.success("Select a page")

# Programmatically set the config to hide error details
st.set_option('client.showErrorDetails', False)

st.title(":red[Diagnosis]")

ECG = st.file_uploader("Upload Scanned ECG")

with st.form("my_form"):
    days = st.number_input("Days since last ECG (0 if first)", step=1)

    st.write("Fill out patient details")
    name = st.text_input("Patient Name", placeholder="Doe, John")
    age = st.number_input("Age", step=1)
    gender = st.selectbox("Gender", placeholder="Choose an Option", options = ("Male", "Female"))
    ethnicity = st.selectbox("Ethnicity", ("African American", "Asian", "Caucasian", "Native American", "Hispanic", "White"), placeholder="Choose an Option")
    weight = st.number_input("Weight (Kg)", step=1.00)

    # Every form must have a submit button.
    submitted = st.form_submit_button("Submit")

if ECG is not None and submitted:
    bytes_data = ECG.read()

    st.image(bytes_data)

    data = []

    with NamedTemporaryFile(dir='.',delete=False) as f:
        f.write(ECG.getbuffer())

        subdirs = main(f.name, False)

        my_file = Path(r"C:\Users\nimay\PycharmProjects\ScienceFair25\input\II10s.jpg.csv")
        if my_file.is_file():
            os.remove(my_file)

        shutil.move(subdirs[5], r"input")

        for file in Path(r"input").rglob('*'):
            if file.is_file():
                with file.open('r') as f:

                    peaks, new_ecg, old_ecg = pan_tompkins(False, file, 250)

                    rr_ints = []

                    for i in range(1, len(peaks)):
                        rr_ints.append(peaks[i] - peaks[i - 1])

                    for i in range(len(rr_ints)):
                        rr_ints[i] = rr_ints[i] * 2

                    rr_mean = statistics.mean(rr_ints)

                    rr_stdev = (round(np.std(rr_ints, ddof=1)))

                    rr_20 = 0
                    for i in range(1, len(rr_ints)):
                        if abs(rr_ints[i] - rr_ints[i - 1]) > 20:
                            rr_20 += 1

                    prr_20 = 100 * (rr_20 / (len(rr_ints) - 1))

                    rr_30 = 0
                    for i in range(1, len(rr_ints)):
                        if abs(rr_ints[i] - rr_ints[i - 1]) > 30:
                            rr_30 += 1
                    prr_30 = 100 * (rr_30 / (len(rr_ints) - 1))

                    rr_6_25 = 0
                    for i in range(1, len(rr_ints)):
                        if abs(rr_ints[i] - rr_ints[i - 1]) > 6.25:
                            rr_6_25 += 1
                    prr_6_25 = 100 * (rr_6_25 / (len(rr_ints) - 1))

                    rr_50 = 0
                    for i in range(1, len(rr_ints)):
                        if abs(rr_ints[i] - rr_ints[i - 1]) > 50:
                            rr_50 += 1
                    prr_50 = 100 * (rr_50 / (len(rr_ints) - 1))

                    data.append([rr_mean, rr_stdev, prr_20, prr_30, prr_6_25, prr_50])
                    print(rr_ints)
                    plt.figure(figsize=(12, 5))
                    plt.plot(new_ecg, label='ECG Signal', linewidth=1)
                    plt.scatter(peaks, [new_ecg[i] for i in peaks], color='red', label='Detected Peaks', s=20, zorder=3)
                    plt.xlabel('Sample')
                    plt.ylabel('Amplitude')
                    plt.grid(True, linestyle='--', alpha=0.7)
                    plt.legend(loc='upper right')
                    plt.show()
                    st.write(data)
                    st.pyplot(plt.show())
                    plt.plot(old_ecg)
                    st.pyplot(plt.show())

        df = pd.DataFrame(data, columns=['mean', 'stdev', 'prr20', 'prr_30', 'prr_6.25', 'prr_50'])  # Create DataFrame in one step
        df.to_csv('FINAL/MLINPUT.csv', index=False)


        import numpy as np
        from sklearn.linear_model import SGDClassifier
        from sklearn.preprocessing import StandardScaler
        from sklearn.pipeline import make_pipeline
        import pandas as pd
        from sklearn.metrics import accuracy_score, precision_score, f1_score
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.ensemble import ExtraTreesClassifier
        from sklearn.ensemble import AdaBoostClassifier
        from sklearn.ensemble import GradientBoostingClassifier
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.tree import plot_tree
        from sklearn.metrics import classification_report
        from sklearn.metrics import confusion_matrix
        from sklearn.metrics import det_curve
        import matplotlib.pyplot as plt
        from sklearn.ensemble import StackingClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import ConfusionMatrixDisplay
        from sklearn.svm import SVC
        from sklearn import metrics
        from sklearn.metrics import DetCurveDisplay
        from sklearn.tree import DecisionTreeClassifier
        from sklearn.metrics import PredictionErrorDisplay

        AFIB_df = pd.read_csv("bradycardia_data.csv")
        AFIB_test = AFIB_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
        AFIB_X = AFIB_df.drop(AFIB_test.index)

        Sinus_df = pd.read_csv("sinus_data3.csv")
        Sinus_test = Sinus_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
        Sinus_X = Sinus_df.drop(Sinus_test.index)

        tachycardia_df = pd.read_csv("tachycardia_data.csv")
        tachycardia_test = tachycardia_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
        tachycardia_X = tachycardia_df.drop(tachycardia_test.index)

        bradycardia_df = pd.read_csv("bradycardia_data.csv")
        bradycardia_test = bradycardia_df.sample(frac=0.2, random_state=42)  # random_state for reproducibility
        bradycardia_X = bradycardia_df.drop(bradycardia_test.index)

        X = pd.concat([AFIB_X, Sinus_X, tachycardia_X, bradycardia_X], ignore_index=True)

        test_X = pd.concat([Sinus_test, AFIB_test, tachycardia_test, bradycardia_test], ignore_index=True)
        test_y = test_X['label']
        test_X = test_X.drop(columns=['label'])

        Y = X[['label']]

        X = X.drop(columns=['label'])

        Y_real = Y.to_numpy()
        X_real = X.to_numpy()

        clf = RandomForestClassifier(
            n_estimators=10,  # Increase the number of trees
            max_depth=20,  # Limit depth to prevent overfitting
            min_samples_split=5,  # Prevent too-small splits
            min_samples_leaf=2,  # Prevent too-small leaf nodes
            max_features='sqrt',  # Randomly selcect a subset of features
            random_state=42,
            class_weight='balanced'  # Handle class imbalance if present
        )

        df = pd.read_csv("Final/MLINPUT.csv")

        clf.fit(X, Y)

        y_pred = clf.predict(df)

        print(y_pred)
        st.write(y_pred[0])

        shutil.move(subdirs[8], r"C:\Users\nimay\PycharmProjects\ScienceFair25\FINAL\DLINPUT.csv")

        label = predict_stemi(r"C:\Users\nimay\PycharmProjects\ScienceFair25\FINAL\DLINPUT.csv")

        patient_data = {
            "date": days,
            "name": name,
            "age": age,
            "gender": gender,
            "ethnicity": ethnicity,
            "weight": weight,
            "diagnosis_rhythm": y_pred[0],
            "diagnosis_STEMI": label,
            "rr_mean": rr_mean.item(),
            "rr_stdev": rr_stdev,
            "prr_20": prr_20,
            "prr_30": prr_30,
            "prr_6.25": prr_6_25,
            "prr_50": prr_50,
            "heart_rate": (len(rr_ints) + 1) * 6,
        }
        print(patient_data)
        collection_name.insert_one(patient_data)




