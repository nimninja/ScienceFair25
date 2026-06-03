"""
Standalone Streamlit app for ECG digitization only (no MongoDB / diagnosis).
Run: streamlit run apps/digitization_app.py
"""

import os
import shutil
import tempfile
from pathlib import Path

import bootstrap  # noqa: F401 — adds src/ to sys.path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from pdf2image import convert_from_path
from PIL import Image

import paths  # noqa: F401
from digitization import main

st.set_page_config(page_title="ECG Digitization", page_icon="📈", layout="wide")


def digitization_page():
    st.title("ECG Digitization")
    st.caption("Upload a scanned 12-lead ECG to split leads and extract waveform coordinates.")

    uploaded = st.file_uploader(
        "Upload ECG scan",
        type=["png", "jpg", "jpeg", "pdf"],
    )

    if not st.button("Run digitization", type="primary", disabled=uploaded is None):
        return

    work_dir = tempfile.mkdtemp(prefix="ecg_digit_")
    orig_cwd = os.getcwd()

    try:
        suffix = Path(uploaded.name).suffix.lower()
        image_name = "upload.jpg"

        with st.spinner("Running digitization…"):
            if suffix == ".pdf":
                pdf_path = os.path.join(work_dir, "upload.pdf")
                with open(pdf_path, "wb") as f:
                    f.write(uploaded.getbuffer())
                pages = convert_from_path(pdf_path, first_page=1, last_page=1)
                pages[0].save(os.path.join(work_dir, image_name), "JPEG")
            else:
                image_path = os.path.join(work_dir, image_name)
                with open(image_path, "wb") as f:
                    f.write(uploaded.getbuffer())
                if suffix == ".png":
                    Image.open(image_path).convert("RGB").save(image_path, "JPEG")

            os.chdir(work_dir)
            csv_paths = main(image_name, display=False, show_streamlit=False)

        st.success(f"Extracted {len(csv_paths)} waveform(s).")

        tab_detection, tab_leads, tab_waveforms = st.tabs(
            ["Lead detection", "Split leads", "Waveforms"]
        )

        with tab_detection:
            annotated = Path(work_dir) / "annotated_image.png"
            if annotated.is_file():
                st.caption(
                    "**Blue** — every word Textract found. **Green** — token in the label allowlist "
                    "(used for row detection). **Red dashed** — horizontal row cuts. "
                    "**Orange dashed** — column cuts (4 per row). **Orange tags** — assigned lead name per cell."
                )
                st.image(str(annotated), use_container_width=True)
            else:
                st.warning("Annotated image was not created.")

        with tab_leads:
            split_folder = Path(work_dir) / f"{image_name}_split_images"
            if split_folder.is_dir():
                leads = sorted(split_folder.glob("*.jpg"))
                if leads:
                    cols = st.columns(min(4, len(leads)))
                    for i, path in enumerate(leads):
                        with cols[i % len(cols)]:
                            st.image(str(path), caption=path.stem, use_container_width=True)
                else:
                    st.info("No lead images found.")
            else:
                st.info("Split lead folder was not created.")

        with tab_waveforms:
            if not csv_paths:
                st.warning("No CSV waveforms returned.")
            else:
                for csv_rel in csv_paths:
                    csv_path = Path(work_dir) / csv_rel
                    if not csv_path.is_file():
                        csv_path = Path(csv_rel)
                    if not csv_path.is_file():
                        continue

                    lead = csv_path.stem.replace(".jpg", "").replace(".jpeg", "")
                    with st.expander(lead, expanded=(lead == "II10s")):
                        df = pd.read_csv(csv_path)
                        st.dataframe(df.head(20), use_container_width=True)

                        fig, ax = plt.subplots(figsize=(10, 3))
                        ax.plot(df.iloc[:, 0], df.iloc[:, 1], linewidth=0.8)
                        ax.set_title(f"{lead} — digitized trace")
                        ax.grid(True, alpha=0.3)
                        st.pyplot(fig)
                        plt.close(fig)

                        st.download_button(
                            f"Download {lead} CSV",
                            csv_path.read_bytes(),
                            file_name=csv_path.name,
                            mime="text/csv",
                            key=f"dl_{lead}",
                        )

    except Exception as exc:
        st.error(f"Digitization failed: {exc}")
        st.exception(exc)
    finally:
        os.chdir(orig_cwd)
        shutil.rmtree(work_dir, ignore_errors=True)


pg = st.navigation(
    [st.Page(digitization_page, title="Digitization", icon="📈", default=True)]
)
pg.run()
