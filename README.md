# ScienceFair25 — CardioSense ECG

ECG digitization (AWS Textract), rhythm classification, and STEMI detection via Streamlit.

## Project layout

```
ScienceFair25/
├── apps/                    # Streamlit applications
│   ├── digitization_app.py  # Digitization only (no MongoDB)
│   ├── diagnosis_app.py     # Full diagnosis pipeline
│   └── pages/               # Extra pages for diagnosis app
├── src/                     # Core Python modules
│   ├── digitization.py
│   ├── pan.py, pantompkins.py
│   ├── stemidl.py           # CNN-LSTM STEMI model
│   ├── ML.py                # Rhythm ML training script
│   └── pymongo_*.py
├── data/
│   ├── input/               # Per-run ECG CSV inputs
│   ├── final/               # MLINPUT.csv, DLINPUT.csv
│   └── training/            # Rhythm training CSVs
├── models/                  # Place stemi_model.h5 here (optional)
├── requirements.txt
└── README.md
```

## Setup

```powershell
cd c:\Users\nimay\PycharmProjects\ScienceFair25
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**STEMI model:** copy your `.h5` file to `models/stemi_model.h5`, or set:

```powershell
$env:STEMI_MODEL_PATH = "C:\path\to\your\model.h5"
```

**MongoDB:** configure the connection string in `src/pymongo_get_database.py`.

**PDF uploads:** install [Poppler](https://github.com/oschwartz10612/poppler-windows/releases) and add it to PATH.

## Run apps

Digitization only:

```powershell
streamlit run apps/digitization_app.py
```

Full diagnosis (+ Patient History / Diagnosis Bot in sidebar):

```powershell
streamlit run apps/diagnosis_app.py
```

## Cleanup

Digitization creates `tmp*` folders and `*_split_images/` in the working directory. They are gitignored. To remove clutter at the repo root:

```powershell
Remove-Item -Recurse -Force tmp*, *_split_images, tmpecgs -ErrorAction SilentlyContinue
```
