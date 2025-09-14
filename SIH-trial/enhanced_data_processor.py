import pandas as pd
import numpy as np
from datetime import datetime, date
from database import StudentDatabase
import os

class EnhancedDataProcessor:
    def __init__(self):
        self.db = StudentDatabase()
    
    def process_and_update_risk_assessments(self):
        """Process all students and update their risk assessments"""
        print("--- Starting Risk Assessment Update ---")
        
        try:
            # Get all active students
            students_df = self.db.get_all_students()
            active_students = students_df[students_df['status'] == 'Active']
            
            if active_students.empty:
                print("No active students found.")
                return
            
            print(f"Processing {len(active_students)} active students...")
            
            updated_count = 0
            for _, student in active_students.iterrows():
                student_id = student['student_id']
                
                # Calculate and store risk assessment
                risk_level = self.db.calculate_risk_assessment(student_id)
                print(f"Student {student_id} ({student['student_name']}): {risk_level} Risk")
                updated_count += 1
            
            print(f"--- Risk Assessment Update Complete: {updated_count} students processed ---")
            return True
            
        except Exception as e:
            print(f"Error during risk assessment update: {e}")
            return False
    
    def add_academic_data_batch(self, academic_data):
        """Add academic data for multiple students"""
        print("--- Adding Academic Data Batch ---")
        
        try:
            added_count = 0
            for _, row in academic_data.iterrows():
                success = self.db.add_academic_record(
                    student_id=row['StudentID'],
                    attendance_percentage=row['Attendance_Percentage'],
                    average_grade=row['Average_Grade'],
                    failed_assignments=row['Failed_Assignments']
                )
                if success:
                    added_count += 1
            
            print(f"Added academic data for {added_count} students")
            return True
            
        except Exception as e:
            print(f"Error adding academic data: {e}")
            return False
    
    def add_behavior_data_batch(self, behavior_data):
        """Add behavior data for multiple students"""
        print("--- Adding Behavior Data Batch ---")
        
        try:
            added_count = 0
            for _, row in behavior_data.iterrows():
                success = self.db.add_behavior_record(
                    student_id=row['StudentID'],
                    incidents=row['Behavior_Incidents']
                )
                if success:
                    added_count += 1
            
            print(f"Added behavior data for {added_count} students")
            return True
            
        except Exception as e:
            print(f"Error adding behavior data: {e}")
            return False
    
    def generate_risk_report(self):
        """Generate a comprehensive risk report"""
        print("--- Generating Risk Report ---")
        
        try:
            df = self.db.get_consolidated_data()
            
            if df.empty:
                print("No data available for report generation")
                return None
            
            # Calculate statistics
            total_students = len(df)
            high_risk = len(df[df['risk_levels'] == 'High'])
            medium_risk = len(df[df['risk_levels'] == 'Medium'])
            low_risk = len(df[df['risk_levels'] == 'Low'])
            
            avg_attendance = df['attendance_percentage'].mean()
            avg_grade = df['average_grade'].mean()
            total_incidents = df['behavior_incidents'].sum()
            
            # High-risk students details
            high_risk_students = df[df['risk_levels'] == 'High']
            
            report = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'summary': {
                    'total_students': total_students,
                    'high_risk_count': high_risk,
                    'medium_risk_count': medium_risk,
                    'low_risk_count': low_risk,
                    'high_risk_percentage': (high_risk / total_students * 100) if total_students > 0 else 0
                },
                'academic_metrics': {
                    'average_attendance': round(avg_attendance, 2),
                    'average_grade': round(avg_grade, 2),
                    'total_behavior_incidents': int(total_incidents)
                },
                'high_risk_students': high_risk_students[['student_id', 'student_name', 'attendance_percentage', 
                                                         'average_grade', 'behavior_incidents']].to_dict('records')
            }
            
            print(f"Report generated: {total_students} students, {high_risk} high-risk")
            return report
            
        except Exception as e:
            print(f"Error generating report: {e}")
            return None
    
    def export_data_to_csv(self, output_file='consolidated_student_data.csv'):
        """Export current database data to CSV for compatibility"""
        print(f"--- Exporting data to {output_file} ---")
        
        try:
            df = self.db.get_consolidated_data()
            
            if df.empty:
                print("No data to export")
                return False
            
            # Rename columns to match original format
            df_export = df.rename(columns={
                'student_id': 'StudentID',
                'student_name': 'StudentName',
                'attendance_percentage': 'Attendance_Percentage',
                'average_grade': 'Average_Grade',
                'behavior_incidents': 'Behavior_Incidents',
                'risk_levels': 'risk_levels'
            })
            
            # Select only the columns that match the original format
            export_columns = ['StudentID', 'StudentName', 'Attendance_Percentage', 
                            'Average_Grade', 'Failed_Assignments', 'Behavior_Incidents', 'risk_levels']
            
            # Add Failed_Assignments column if it doesn't exist
            if 'Failed_Assignments' not in df_export.columns:
                df_export['Failed_Assignments'] = 0
            
            df_export[export_columns].to_csv(output_file, index=False)
            print(f"Data exported successfully to {output_file}")
            return True
            
        except Exception as e:
            print(f"Error exporting data: {e}")
            return False
    
    def import_from_csv_files(self, attendance_file, grades_file, behavior_file):
        """Import data from CSV files and migrate to database"""
        print("--- Importing data from CSV files ---")
        
        try:
            # Check if files exist
            for file_path in [attendance_file, grades_file, behavior_file]:
                if not os.path.exists(file_path):
                    print(f"Error: {file_path} not found")
                    return False
            
            # Read CSV files
            attendance_df = pd.read_csv(attendance_file)
            grades_df = pd.read_csv(grades_file)
            behavior_df = pd.read_csv(behavior_file)
            
            print("CSV files read successfully")
            
            # Add students
            for _, row in attendance_df.iterrows():
                self.db.add_student(
                    student_id=row['StudentID'],
                    student_name=row['StudentName']
                )
            
            # Add academic records
            for _, row in grades_df.iterrows():
                attendance = attendance_df[attendance_df['StudentID'] == row['StudentID']]['Attendance_Percentage'].iloc[0]
                self.db.add_academic_record(
                    student_id=row['StudentID'],
                    attendance_percentage=attendance,
                    average_grade=row['Average_Grade'],
                    failed_assignments=row['Failed_Assignments']
                )
            
            # Add behavior records
            for _, row in behavior_df.iterrows():
                self.db.add_behavior_record(
                    student_id=row['StudentID'],
                    incidents=row['Behavior_Incidents']
                )
            
            print("Data import completed successfully")
            return True
            
        except Exception as e:
            print(f"Error importing data: {e}")
            return False
    
    def cleanup_old_data(self, days_old=365):
        """Clean up old data (optional maintenance function)"""
        print(f"--- Cleaning up data older than {days_old} days ---")
        # This would be implemented based on specific requirements
        # For now, just a placeholder
        print("Cleanup completed")
        return True

def main():
    """Main function for command-line usage"""
    processor = EnhancedDataProcessor()
    
    print("Enhanced Student Data Processor")
    print("===============================")
    
    # Check if CSV files exist and import if needed
    csv_files = ['data/attendance.csv', 'data/grades.csv', 'data/behavior.csv']
    if all(os.path.exists(f) for f in csv_files):
        print("CSV files found. Importing data...")
        if processor.import_from_csv_files(*csv_files):
            print("Data import successful!")
        else:
            print("Data import failed!")
            return
    
    # Process risk assessments
    print("\nProcessing risk assessments...")
    if processor.process_and_update_risk_assessments():
        print("Risk assessment processing completed!")
    else:
        print("Risk assessment processing failed!")
        return
    
    # Generate report
    print("\nGenerating risk report...")
    report = processor.generate_risk_report()
    if report:
        print(f"Report generated: {report['summary']['total_students']} students analyzed")
        print(f"High-risk students: {report['summary']['high_risk_count']}")
    
    # Export to CSV for compatibility
    print("\nExporting data to CSV...")
    if processor.export_data_to_csv():
        print("Data export completed!")
    
    print("\n=== Processing Complete ===")

if __name__ == "__main__":
    main()

