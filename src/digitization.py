from matplotlib import pyplot as plt
from matplotlib import image
from matplotlib import pyplot as plt
import numpy as np
from PIL import Image
import os
import shutil
import pandas as pd
import matplotlib.patches as patches
from PIL import Image, ImageDraw

import sys
import boto3
from paths import require_env
import time
start_time = time.perf_counter()
import streamlit as st
from pdf2image import convert_from_path

LEAD_GRID = [
    ["I", "aVR", "V1", "V4"],
    ["II", "aVL", "V2", "V5"],
    ["III", "aVF", "V3", "V6"],
    ["II10s", "", "", ""],
]


def _save_detection_and_split_overlay(image, width, height, word_boxes, row_bounds, rows=4, cols=4):
    """Save one image with Textract boxes, matched labels (green), and split grid."""
    fig, ax = plt.subplots(1, figsize=(12, 8))
    ax.imshow(image)
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)

    for text, left, top, box_w, box_h, matched in word_boxes:
        color = "lime" if matched else "dodgerblue"
        lw = 2.5 if matched else 1.5
        ax.add_patch(patches.Rectangle(
            (left, top), box_w, box_h,
            linewidth=lw, edgecolor=color, facecolor="none",
        ))
        if matched:
            ax.plot(left + box_w / 2, top + box_h / 2, marker="o", markersize=6, color="lime")

    for y in row_bounds:
        ax.axhline(y, color="red", linewidth=2, linestyle="--", alpha=0.85)

    for i in range(1, cols):
        x = i * width / cols
        ax.axvline(x, color="darkorange", linewidth=2, linestyle="--", alpha=0.85)

    for row in range(rows):
        y0, y1 = row_bounds[row], row_bounds[row + 1]
        y_mid = (y0 + y1) / 2
        if row == 3:
            ax.text(
                width / 2, y_mid, "II10s (rhythm strip)",
                color="white", fontsize=11, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.3", facecolor="red", alpha=0.65),
            )
            continue
        for col in range(cols):
            x_mid = (col + 0.5) * width / cols
            label = LEAD_GRID[row][col]
            ax.text(
                x_mid, y_mid, label,
                color="white", fontsize=10, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.25", facecolor="darkorange", alpha=0.65),
            )

    ax.set_title("Blue=all Textract words | Green=matched label list | Red=row splits | Orange=column splits")
    ax.axis("off")
    plt.savefig("annotated_image.png", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)


def main(image_path, display, show_streamlit=False):
    image_path = image_path


    access_key = require_env('AWS_ACCESS_KEY_ID')
    secret_access_key = require_env('AWS_SECRET_ACCESS_KEY')

    textract_client = boto3.client(
        'textract',
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_access_key,
        region_name=os.environ.get('AWS_REGION', 'us-west-2')
    )

    with open(image_path, 'rb') as im:
        response = textract_client.detect_document_text(Document={'Bytes': im.read()})

    image = Image.open(image_path)
    width, height = image.size

    ECG_Labels = ['1', '2', '3', 'aVR', 'aVL', 'aVF', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6', 'VI', 'II', 'I', 'III', '111',
                  '11', '|', '||', '|||', 'VA', 'VS', 'aV', 'VF', 'VL', 'VR']

    x_values = []
    y_values = []
    box = []
    word_boxes = []

    for item in response['Blocks']:
        if item['BlockType'] != 'WORD':
            continue
        text = item.get('Text', '')
        bbox = item['Geometry']['BoundingBox']

        left = bbox['Left'] * width
        top = bbox['Top'] * height
        box_width = bbox['Width'] * width
        box_height = bbox['Height'] * height
        word_boxes.append((text, left, top, box_width, box_height, text in ECG_Labels))

        if text in ECG_Labels:
            x_values.append(left)
            y_values.append(top)
            box.append([left, top])
            if display:
                print(f"Matched label '{text}' at topleft: ({left}, {top})")

    y_values.sort()  # Ensure the values are sorted
    groups = []
    if len(y_values) > 2:
        current_group = [y_values[0]]

        for val in y_values[1:]:
            if val - current_group[-1] <= height / 15:
                current_group.append(val)
            else:
                groups.append(current_group)
                current_group = [val]

        groups.append(current_group)  # Add the last group
        if display == True:
            print(groups, "                    groups")
        groups_avg = []
    else:
        if display == True:
            print("not enough y-values")
        groups_avg = []



    for i in range(len(groups)):

        group = groups[i]
        if display == True:
            print(group)
        values = []

        for value in group:
            values.append(value)
        avg = sum(values) / len(group)
        if display == True:
            print(group, avg)
            print(avg, "   avgavg")

        groups_avg.append(avg)
    if display == True:
        print(groups_avg, "          ", len(groups_avg))

    if len(groups_avg) < 2:
        groups_avg = []
        one = 0
        two = height - (3 / 4) * height
        three = height - (2 / 4) * height
        four = height - (1 / 4) * height
        groups_avg.append(one)
        groups_avg.append(two)
        groups_avg.append(three)
        groups_avg.append(four)
    elif 2 < len(groups_avg) <= 4:


        # Define the expected row positions
        one = 0
        two = height - (3 / 4) * height
        three = height - (2 / 4) * height
        four = height - (1 / 4) * height
        expected_rows = [one, two, three, four]  # These are the predetermined row values

        tmp = []
        found_rows = set()  # Track which rows we actually detected
        if display == True:
            print("group:   ", group)
        for group in groups_avg:

            print("group:   ", group)
            group = group - height/15

            print("group_updated:   ", group)
            if one < group < two:
                tmp.append(group)
                found_rows.add(one)
            elif two < group < three:
                tmp.append(group)
                found_rows.add(two)
            elif three < group < four:
                tmp.append(group)
                found_rows.add(three)
            elif four < group < height:
                print(group)
                tmp.append(group)
                found_rows.add(four)
            else:
                tmp.append(group)  # If it's out of range, just add it

        # Now fill in missing rows with the expected values
        for row in expected_rows:
            if row not in found_rows:
                tmp.append(row)  # Insert missing row

        # Sort to maintain order
        tmp.sort()
        if display == True:
            print("     Final groups_avg:", tmp)
        groups_avg = tmp
    if display == True:
        print(groups_avg, "groups avg")

    image = Image.open(image_path).convert("RGB")

    width, height = image.size

    columns = 4
    rows = 4
    heights = []
    for i in range(len(groups_avg)-1):
        heights.append(groups_avg[i+1]-groups_avg[i])

    heights_avg= sum(heights)/len(heights)
    groups_avg.append(groups_avg[-1] + heights_avg)
    if display == True:
        print(groups_avg)

    _save_detection_and_split_overlay(
        image, width, height, word_boxes, groups_avg, rows=4, cols=4
    )

    output_folder = f"{os.path.basename(image_path)}_split_images"

    # Ensure output folder exists
    os.makedirs(output_folder, exist_ok=True)

    ECG_Labels = [['I', 'aVR', 'V1', 'V4'], ['II', 'aVL', 'V2', 'V5'], ['III', 'aVF', 'V3', 'V6'], ["II10s"]]
    tmp = 'tmpecgs'

    if not os.path.exists(tmp):
        os.makedirs(tmp)
    else:
        shutil.rmtree(tmp)
        os.makedirs(tmp)

    # Splitting rows
    for row in range(rows):
        print(groups_avg)
        left, upper, right, lower = 0, groups_avg[row], width, groups_avg[row + 1]
        print(left, upper, right, lower)
        cell_image = image.crop((left, upper, right, lower))
        cell_filename = f"{tmp}/{row}.jpg"
        cell_image.save(cell_filename)
        if display == True:
            print(f"Saved: {cell_filename}")

    # Splitting columns
    for file in sorted(os.listdir(tmp)):
        image_path = os.path.join(tmp, file)
        img = Image.open(image_path)
        width, height = img.size
        number = int(file.split(".")[0])

        if number == 3:
            img.save(f"{output_folder}/II10s.jpg")
        else:
            for col in range(columns):
                left, right = col * (width / columns), (col + 1) * (width / columns)
                cell2_image = img.crop((left, 0, right, height))
                cell2_filename = f"{output_folder}/{ECG_Labels[number][col]}.jpg"
                cell2_image.save(cell2_filename)
                if display == True:
                    print(f"Saved: {cell2_filename}")

    time.sleep(1)
    bbox = ""
    text = ""
    counter = 0
    box = []
    for subdir, dirs, files in os.walk(output_folder):
        for file in files:

            image_path = (subdir + '/' + file)
            access_key = require_env('AWS_ACCESS_KEY_ID')
            secret_access_key = require_env('AWS_SECRET_ACCESS_KEY')

            textract_client = boto3.client(
                'textract',
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_access_key,
                region_name=os.environ.get('AWS_REGION', 'us-west-2')
            )

            with open(image_path, 'rb') as im:
                response = textract_client.detect_document_text(Document={'Bytes': im.read()})

            image = Image.open(image_path)
            width, height = image.size

            fig, ax = plt.subplots(1, figsize=(12, 8))
            if display == True:
                ax.imshow(image)

            ECG_Labels = ['I', 'aVR', 'V1', 'V4', 'II', 'aVL', 'V2', 'V5', 'III', 'aVF', 'V3', 'V6']

            for item in response['Blocks']:
                if item['BlockType'] == 'WORD':
                    text = item.get('Text', '')
                    if display == True:
                        print(text)
                    bbox = item['Geometry']['BoundingBox']

                    left = bbox['Left'] * width
                    top = bbox['Top'] * height
                    box_width = bbox['Width'] * width
                    box_height = bbox['Height'] * height
                    # print(text, file.split(".")[0], ECG_Labels[counter])
                    if file.split(".")[0] == text:
                        box.append([[text], [min(box_width, left), min(box_height, top), max(box_width, left),
                                             max(box_height, top)]])
                        if display == True:
                            print(box)
                            print("matches")

            counter += 1
    if display == True:
        print(box)
    ECG_Labels = [['I', 'aVR', 'V1', 'V4'], ['II', 'aVL', 'V2', 'V5'], ['III', 'aVF', 'V3', 'V6'], ['II', 'II', 'II','II']]
    row1 = []
    row2 = []
    row3 = []
    row4 = []
    for entry in box:
        print(entry)
        for labelrow in range(len(ECG_Labels)):
            for label in ECG_Labels[labelrow]:
                print(entry[0][0], label, ECG_Labels[labelrow], labelrow, "               test")
                if entry[0][0] == label:
                    if labelrow == 0:
                        row1.append(entry[-1])
                    if labelrow == 1:
                        row2.append(entry[-1])
                    if labelrow == 2:
                        row3.append(entry[-1])
                    if labelrow == 3:
                        row4.append(entry[-1])
    print(row4, "                                                 first row 4")
    if len(row1) > 0:
        row1avg = row1[0]
    else:
        row1avg = [0, 0, 30, 30]
    if len(row2) > 0:
        row2avg = row2[0]
    else:
        row2avg = [0, 0, 30, 30]
    if len(row3) > 0:
        row3avg = row3[0]
    else:
        row3avg = [0, 0, 30, 30]
    if len(row4) > 0:
        row4avg = row4[0]
    else:
        row4avg = [0, 0, 30, 30]
    if display == True:
        print(row1avg)
        print(row2avg)
    print(row3avg, "          row3")
    print(row4avg, "          row4")
    folder_path = output_folder
    if display == True:
        print(folder_path)
    for subdir, dirs, files in os.walk(folder_path):
        subdirs = []
        for file in files:
            image_path = (os.path.join(subdir, file))

            # Load the image
            image = Image.open(image_path).convert("RGB")

            width, height = image.size

            # Create a drawing object
            draw = ImageDraw.Draw(image)
            if file.split(".")[0] == "I" or file.split(".")[0] == "aVR" or file.split(".")[0] == "V1" or \
                    file.split(".")[0] == "V4":
                x1, y1, x2, y2 = row1avg[0], row1avg[1], row1avg[2], row1avg[3]
            elif file.split(".")[0] == "II" or file.split(".")[0] == "aVL" or file.split(".")[0] == "V2" or \
                    file.split(".")[0] == "V5":
                x1, y1, x2, y2 = row2avg[0], row2avg[1], row2avg[2], row2avg[3]
            elif file.split(".")[0] == "III" or file.split(".")[0] == "aVF" or file.split(".")[0] == "V3" or \
                    file.split(".")[0] == "V6":
                x1, y1, x2, y2 = row1avg[0], row1avg[1], row1avg[2], row1avg[3]
            elif file.split(".")[0] == "II10s":
                x1, y1, x2, y2 = row4avg[0], row4avg[1], row4avg[2], row4avg[3]
            rectangle = (x1, y1, x2 + width / 16, y2 + height / 16)
            if display == True:
                print(rectangle)
            rectangle2 = ((width * 0.95), 0, width, height)
            rectangle2 = (0, 0, (width * 0.05), height)

            # Fill the rectangle with white color
            draw.rectangle(rectangle, fill="white")
            draw.rectangle(rectangle2, fill="white")

            # Save or show the image
            image.save(image_path)
            image = Image.open(image_path).convert("RGB")
            # Display the image
            plt.imshow(image)
            plt.axis("off")
            if display == True:
                plt.show()
            else:
                plt.close()

            # Convert image to numpy array
            im = np.array(image)
            width, height = image.width, image.height

            # Define a threshold for detecting dark (black-like) pixels
            dark_threshold = 120  # Adjust this value as needed based on the image

            # Identify dark pixels based on the threshold
            dark_pixels = np.all(im < dark_threshold, axis=2)

            # Get X and Y coordinates of all dark pixels
            Y, X = np.where(dark_pixels)
            """
            # Create a DataFrame with X and Y coordinates
            df = pd.DataFrame({'X': X, 'Y': Y})

            csv_path = f'{image_path}_coordinates.csv'
            print(csv_path)
            # Save the coordinates to a CSV file
            df.to_csv(csv_path, index=False)







            """
            # Plot the data with connected points

            """





            """
            # Sort data by X coordinates
            sorted_indices = np.argsort(X)
            X_sorted = X[sorted_indices]
            Y_sorted = Y[sorted_indices]

            x_data = X_sorted
            y_data = Y_sorted

            y_min = min(y_data)
            new_y_data = []
            for value in y_data:
                new_value = y_min - value
                new_y_data.append(new_value)

            new_y_min = abs(min(new_y_data))

            new_y_data2 = []

            for value in new_y_data:
                new_value2 = value + new_y_min
                new_y_data2.append(new_value2)
            if image_path.split(".")[0] == "II10s":
                min_x, max_x = np.min(x_data), np.max(x_data)

                # Step 2: Scale the x_values to the range [0, 5000]
                scaled_x_values = np.interp(x_data, [min_x, max_x], [0, 5000])
                full_x = list(range(0, 5001)) # Ensure step size of 1

                full_y = np.interp(full_x, scaled_x_values, new_y_data2)

            else:
                min_x, max_x = np.min(x_data), np.max(x_data)

                # Step 2: Scale the x_values to the range [0, 5000]
                scaled_x_values = np.interp(x_data, [min_x, max_x], [0, 1250])
                full_x = list(range(0, 1251))  # Ensure step size of 1

                full_y = np.interp(full_x, scaled_x_values, new_y_data2)

            print(full_y, "                                                     yyyyyyyyyyyyyyyyyyyyyyyyyyyyyy")

            # Save extracted coordinates
            coordinates = np.column_stack((full_x, full_y))
            np.savetxt(f"{subdir}/{file}.csv", coordinates, delimiter=",", header="X,Y", comments="", fmt='%0.2f')
            plt.plot(full_x, full_y, linestyle='-',)
            plt.xlabel("X-axis")
            plt.ylabel("Y-axis")
            plt.title("Plot of X and Y Coordinates")
            plt.grid(False)
            # Display the plot





            if show_streamlit:
                st.pyplot(plt.gcf())
            plt.close()

            subdirs.append(os.path.join(subdir, f"{file}.csv"))

    return subdirs


