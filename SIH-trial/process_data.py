import pandas as pd
import numpy as np
import os

def process_student_data():
    """
    Extracts data from source CSVs, applies risk rules, 
    and saves a consolidated file.
    """
    print("--- Script starting ---")

    # --- VERIFY FILE PATHS ---
    data_folder = 'data'
    attendance_file = os.path.join(data_folder, 'attendance.csv')
    grades_file = os.path.join(data_folder, 'grades.csv')
    behavior_file = os.path.join(data_folder, 'behavior.csv')

    print(f"Looking for attendance file at: {attendance_file}")
    print(f"Looking for grades file at: {grades_file}")
    print(f"Looking for behavior file at: {behavior_file}")

    if not os.path.exists(attendance_file) or not os.path.exists(grades_file) or not os.path.exists(behavior_file):
        print("\nERROR: One or more data files were not found. Please check your 'data' folder and filenames.")
        print("--- Script stopped due to error ---")
        return

    print("\nAll source data files found successfully.")

    # --- EXTRACT ---
    try:
        print("Step 1: Reading CSV files into pandas...")
        attendance_df = pd.read_csv(attendance_file)
        grades_df = pd.read_csv(grades_file)
        behavior_df = pd.read_csv(behavior_file)
        print("...CSV files read successfully.")
    except Exception as e:
        print(f"\nERROR: Failed to read the CSV files. The error was: {e}")
        print("--- Script stopped due to error ---")
        return

    # --- TRANSFORM (Part 1: Merge) ---
    print("Step 2: Merging dataframes...")
    master_df = pd.merge(attendance_df, grades_df, on='StudentID')
    master_df = pd.merge(master_df, behavior_df, on='StudentID')
    print("...Dataframes merged successfully.")

    # --- TRANSFORM (Part 2: Apply Risk Rules) ---
    print("Step 3: Applying risk rules...")
    conditions = [
        (
            (master_df['Attendance_Percentage'] < 80) |
            (master_df['Average_Grade'] < 65) |
            (master_df['Behavior_Incidents'] > 2)
        ),
        (
            (master_df['Attendance_Percentage'] < 90) |
            (master_df['Average_Grade'] < 75)
        )
    ]
    risk_levels = ['High', 'Medium']

    # THIS IS THE FIX: Create a NEW column 'Risk_Level' instead of overwriting master_df
    master_df['risk_levels'] = np.select(conditions, risk_levels, default='Low')
    print("...Risk rules applied successfully.")

    # --- LOAD ---
    print("Step 4: Saving consolidated data to 'consolidated_student_data.csv'...")
    output_file = 'consolidated_student_data.csv'
    master_df.to_csv(output_file, index=False) # This will now work because master_df is still a DataFrame
    print(f"...Successfully saved to {output_file}.")
    
    print("\n--- Script finished successfully! ---")

if __name__ == "__main__":
    process_student_data()