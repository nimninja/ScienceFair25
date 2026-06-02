import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bootstrap  # noqa: F401

import streamlit as st
import time
import numpy as np
from pymongo_test_insert import collection_name
from pandas import DataFrame
import base64
from PIL import Image
from io import BytesIO

st.set_page_config(page_title="Patient History")

st.title(":grey[Patient History]")

st.sidebar.success("Select a page")

st.write("Fill out patient name to see history")
name = st.text_input("Patient Name", placeholder="Doe, John")
if name != "":
    item_details = collection_name.find({"name" : name})

    if item_details == "":
        st.write("No History For This Patient \n Verify Name is Valid")
    else:    # convert the dictionary objects to dataframe
        items_df = DataFrame(item_details)

        heart_rates = items_df["heart_rate"]
        # see the magic
        st.write(items_df)

        import numpy as np
        from scipy.stats import linregress

        # Example HR data with days since last reading
        days_since_last = items_df["date"]  # Time gaps between readings (e.g., 1 year, then 35 days)

        # Convert days_since_last into cumulative days for regression
        cumulative_days = np.cumsum(days_since_last)  # [0, 365, 765]

        # Fit a linear regression model
        slope, intercept, r_value, p_value, std_err = linregress(cumulative_days, heart_rates)

        # Convert slope to change per year
        slope_per_year = slope * 365

        # Define thresholds for concern
        if slope_per_year > 3:  # HR increasing significantly
            st.write("⚠️ Warning: Heart rate is increasing abnormally over time (Possible Tachycardia risk).")
        elif slope_per_year < -3:  # HR decreasing significantly
            st.write("⚠️ Warning: Heart rate is decreasing abnormally over time (Possible Bradycardia risk).")
        elif abs(slope_per_year) > 1:  # Mild concern
            st.write("⚠️ Caution: Heart rate is gradually changing.")
        else:
            st.write("✅ Heart Rate trend looks normal.")


