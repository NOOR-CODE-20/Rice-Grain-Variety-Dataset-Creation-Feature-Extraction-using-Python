import os
import numpy as np
import pandas as pd
from skimage import io, color, filters, morphology, measure, transform
from PIL import Image
import matplotlib.pyplot as plt

cap_mm = 28.0
min_obj_area = 200
hole_area_thrsh = 500
thrsh_scale = 0.95            
crop = 10                   
debug_sh = False              

base_dir = os.path.dirname(os.path.abspath(__file__))
raw_dir = os.path.join(base_dir, "RawImages")
grain_dir = os.path.join(base_dir, "ProcessedImages")
data_file = os.path.join(base_dir, "RiceSheet.csv")

os.makedirs(raw_dir, exist_ok=True)
os.makedirs(grain_dir, exist_ok=True)

def segmentation(image):
    gray = color.rgb2gray(image)
    thresh = filters.threshold_otsu(gray)
    binary = gray > (thresh * thrsh_scale) 

    if debug_sh:
        plt.imshow(binary, cmap='gray')
        plt.title("Binary Threshold")
        plt.show()

    binary = morphology.remove_small_objects(binary, min_obj_area)
    binary = morphology.binary_closing(binary, morphology.disk(3))
    binary = morphology.remove_small_holes(binary, area_threshold=hole_area_thrsh)

    if debug_sh:
        plt.imshow(binary, cmap='gray')
        plt.title("After Morphology")
        plt.show()

    return binary

def scale(regions):
   
    rfr = max(regions, key=lambda r: r.area if r.eccentricity < 0.8 else 0)
    if rfr.major_axis_length == 0:
        raise ValueError("Reference cap detected with zero size")
    mm_per_pixel = cap_mm / rfr.major_axis_length
    return mm_per_pixel, rfr.label

def processing(image_path, roll_no, variety_name, raw_index=1):
    image = io.imread(image_path)
    binary = segmentation(image)
    labels = measure.label(binary)
    regions = measure.regionprops(labels)

    mm_per_pixel, ref_label = scale(regions)

    rice_data = []
    grain_index = 1
    base_name = f"{roll_no}_{variety_name}_Raw_{raw_index:03d}"

    for region in regions:
        if region.label == ref_label:
            continue  
        if region.area < min_obj_area:
            continue  

        minr, minc, maxr, maxc = region.bbox
        minr, minc = max(minr - crop, 0), max(minc - crop, 0)
        maxr, maxc = min(maxr + crop, image.shape[0]), min(maxc + crop, image.shape[1])
        grain_crop = image[minr:maxr, minc:maxc]

        height_mm = region.major_axis_length * mm_per_pixel
        width_mm = region.minor_axis_length * mm_per_pixel
        orientation_deg = np.degrees(region.orientation) + 90  
        avg_color = grain_crop.mean(axis=(0,1))

        rotated = transform.rotate(
            grain_crop,
            orientation_deg,
            resize=True,
            preserve_range=True,
            mode='edge'
        ).astype(np.uint8)

        grain_name = f"{base_name}_Grain_{grain_index:04d}.jpg"
        grain_path = os.path.join(grain_dir, grain_name)
        Image.fromarray(rotated).save(grain_path)

        
        rice_data.append({
            "Grain Image Name": grain_name,
            "Variety Name": variety_name,
            "Height_mm": round(height_mm, 3),
            "Width_mm": round(width_mm, 3),
            "Orientation_deg": round(orientation_deg, 2),
            "AvgColor_R": round(avg_color[0], 2),
            "AvgColor_G": round(avg_color[1], 2),
            "AvgColor_B": round(avg_color[2], 2)
        })

        grain_index += 1

    print(f"Processed {grain_index - 1} grains from {os.path.basename(image_path)}")
    return rice_data

def main():
    all_rice = []
    raw_files = [f for f in os.listdir(raw_dir) if f.lower().endswith((".jpg", ".jpeg"))]

    if len(raw_files) == 0:
        print("No raw images found in RawImages folder")
        return

    for file in raw_files:
        parts = os.path.splitext(file)[0].split("_")
        roll_no = parts[0]
        variety_name = parts[1] if len(parts) > 1 else "Unknown"
        raw_index = int(parts[-1]) if parts[-1].isdigit() else 1

        image_path = os.path.join(raw_dir, file)
        ricedata = processing(image_path, roll_no, variety_name, raw_index)
        all_rice.extend(ricedata)
        
    df = pd.DataFrame(all_rice)
    df.to_csv(data_file, index=False)
    print("processing completed successfully")
 
if __name__ == "__main__":
    main()
