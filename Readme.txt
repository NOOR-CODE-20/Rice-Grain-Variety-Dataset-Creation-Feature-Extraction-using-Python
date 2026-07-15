Folder Structure

Your project directory should look like this:
MainFolder/
RawImages/ → Input images (JPEG/JPG)
ProcessedImages/ → Output grain images (auto-created)
RiceSheet.csv → Output CSV file (auto-generated)
main.py → Python script (this code)
Readme.txt → This file

Note:
The folders RawImages and ProcessedImages are created automatically if they do not exist.

Input Files :
Place all raw rice images inside the RawImages folder.
Supported formats: .jpg, .jpeg


Output Files:
Processed Grain Images:
Location: ProcessedImages/
Each grain is saved as a separate image




How to Run the Project

Step 1: Install Required Libraries
Make sure Python 3 is installed, then run:
pip install numpy pandas scikit-image pillow matplotlib
Step 2: Place Images
Copy your rice images into the RawImages folder.
Step 3: Run the Script
Open terminal/command prompt in the project directory and run:
python main.py
Command Line Parameters
This project does NOT require any command-line arguments.
All configuration parameters are defined inside the script, such as:
cap diameter (28 mm)
minimum grain area
threshold scaling
crop size
Output Confirmation
After successful execution:
Grain images will appear in ProcessedImages
RiceSheet.csv will be created/updated
Console will display:
"Processed X grains from image_name.jpg"
"processing completed successfully"

