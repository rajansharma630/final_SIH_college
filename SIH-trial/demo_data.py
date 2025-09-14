#!/usr/bin/env python3
"""
Demo data generator for Advanced Student Risk Management System
This script creates sample data to demonstrate the system's capabilities
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
import random
from database import StudentDatabase

def generate_demo_data():
    """Generate comprehensive demo data"""
    print("🎓 Generating Demo Data for Student Risk Management System")
    print("=" * 60)
    
    # Initialize database
    db = StudentDatabase()
    
    # Sample student names
    first_names = ["John", "Jane", "Michael", "Sarah", "David", "Emily", "James", "Jessica", 
                   "Robert", "Ashley", "William", "Amanda", "Richard", "Jennifer", "Joseph", 
                   "Lisa", "Thomas", "Michelle", "Christopher", "Kimberly", "Charles", "Donna",
                   "Daniel", "Carol", "Matthew", "Sandra", "Anthony", "Ruth", "Mark", "Sharon"]
    
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
                  "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson",
                  "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee", "Perez", "Thompson",
                  "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson"]
    
    # Generate 50 students
    students_data = []
    for i in range(50):
        student_id = 1000 + i
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        student_name = f"{first_name} {last_name}"
        
        # Generate email
        email = f"{first_name.lower()}.{last_name.lower()}@university.edu"
        
        # Generate phone
        phone = f"555-{random.randint(100, 999)}-{random.randint(1000, 9999)}"
        
        # Generate enrollment date (last 2 years)
        days_ago = random.randint(30, 730)
        enrollment_date = date.today() - timedelta(days=days_ago)
        
        students_data.append({
            'student_id': student_id,
            'student_name': student_name,
            'email': email,
            'phone': phone,
            'enrollment_date': enrollment_date,
            'status': 'Active'
        })
    
    print(f"✅ Generated {len(students_data)} students")
    
    # Add students to database
    for student in students_data:
        db.add_student(
            student_id=student['student_id'],
            student_name=student['student_name'],
            email=student['email'],
            phone=student['phone'],
            enrollment_date=student['enrollment_date']
        )
    
    # Generate academic records
    print("📚 Generating academic records...")
    academic_data = []
    for student in students_data:
        student_id = student['student_id']
        
        # Generate realistic academic data with some correlation
        base_attendance = random.uniform(70, 100)
        base_grade = random.uniform(50, 95)
        
        # Add some correlation between attendance and grades
        if base_attendance > 90:
            base_grade += random.uniform(0, 10)
        elif base_attendance < 80:
            base_grade -= random.uniform(0, 15)
        
        # Ensure grades are within reasonable bounds
        base_grade = max(30, min(100, base_grade))
        
        # Generate failed assignments based on grade
        if base_grade < 60:
            failed_assignments = random.randint(3, 8)
        elif base_grade < 75:
            failed_assignments = random.randint(1, 4)
        else:
            failed_assignments = random.randint(0, 2)
        
        academic_data.append({
            'student_id': student_id,
            'attendance_percentage': round(base_attendance, 1),
            'average_grade': round(base_grade, 1),
            'failed_assignments': failed_assignments
        })
        
        # Add to database
        db.add_academic_record(
            student_id=student_id,
            attendance_percentage=round(base_attendance, 1),
            average_grade=round(base_grade, 1),
            failed_assignments=failed_assignments
        )
    
    print(f"✅ Generated {len(academic_data)} academic records")
    
    # Generate behavior records
    print("🚨 Generating behavior records...")
    behavior_data = []
    for student in students_data:
        student_id = student['student_id']
        
        # Generate behavior incidents (most students have 0-2 incidents)
        if random.random() < 0.3:  # 30% chance of having incidents
            incidents = random.randint(1, 5)
        else:
            incidents = 0
        
        behavior_data.append({
            'student_id': student_id,
            'incidents': incidents
        })
        
        # Add to database
        db.add_behavior_record(
            student_id=student_id,
            incidents=incidents
        )
    
    print(f"✅ Generated {len(behavior_data)} behavior records")
    
    # Generate student activities
    print("📈 Generating student activities...")
    activity_types = ["Academic", "Behavior", "Attendance", "Extra-curricular", "Other"]
    activity_descriptions = {
        "Academic": [
            "Completed homework assignment",
            "Attended study group",
            "Submitted project on time",
            "Participated in class discussion",
            "Completed extra credit assignment",
            "Attended tutoring session",
            "Submitted late assignment",
            "Missed important lecture"
        ],
        "Behavior": [
            "Helped fellow student",
            "Participated in class activity",
            "Showed leadership in group work",
            "Disrupted class",
            "Late to class",
            "Positive attitude in class",
            "Inappropriate behavior",
            "Volunteered for school event"
        ],
        "Attendance": [
            "Perfect attendance this week",
            "Late arrival to class",
            "Early departure from class",
            "Missed class due to illness",
            "Attended all classes this month",
            "Frequent absences noted",
            "Improved attendance pattern",
            "Consistent attendance"
        ],
        "Extra-curricular": [
            "Joined student club",
            "Participated in sports",
            "Attended school event",
            "Volunteered for community service",
            "Participated in debate team",
            "Joined study group",
            "Attended career fair",
            "Participated in cultural event"
        ],
        "Other": [
            "Library visit",
            "Computer lab session",
            "Meeting with advisor",
            "Counseling session",
            "Financial aid meeting",
            "Health center visit",
            "Career counseling",
            "Academic planning session"
        ]
    }
    
    total_activities = 0
    for student in students_data[:30]:  # Generate activities for first 30 students
        student_id = student['student_id']
        
        # Generate 3-10 activities per student
        num_activities = random.randint(3, 10)
        
        for _ in range(num_activities):
            activity_type = random.choice(activity_types)
            description = random.choice(activity_descriptions[activity_type])
            
            # Generate activity date (last 6 months)
            days_ago = random.randint(1, 180)
            activity_date = date.today() - timedelta(days=days_ago)
            
            # Generate points based on activity type
            if activity_type == "Academic":
                points = random.randint(5, 15)
            elif activity_type == "Extra-curricular":
                points = random.randint(3, 12)
            elif activity_type == "Behavior":
                if "positive" in description.lower() or "helped" in description.lower():
                    points = random.randint(5, 10)
                else:
                    points = random.randint(-5, 0)
            else:
                points = random.randint(1, 8)
            
            db.add_activity(
                student_id=student_id,
                activity_type=activity_type,
                activity_description=description,
                activity_date=activity_date,
                points=points
            )
            total_activities += 1
    
    print(f"✅ Generated {total_activities} student activities")
    
    # Calculate risk assessments for all students
    print("🔍 Calculating risk assessments...")
    risk_count = 0
    for student in students_data:
        risk_level = db.calculate_risk_assessment(student['student_id'])
        risk_count += 1
    
    print(f"✅ Calculated risk assessments for {risk_count} students")
    
    # Generate summary report
    print("\n📊 Demo Data Summary")
    print("=" * 30)
    
    # Get consolidated data
    df = db.get_consolidated_data()
    
    total_students = len(df)
    high_risk = len(df[df['risk_levels'] == 'High'])
    medium_risk = len(df[df['risk_levels'] == 'Medium'])
    low_risk = len(df[df['risk_levels'] == 'Low'])
    
    print(f"Total Students: {total_students}")
    print(f"High Risk: {high_risk} ({high_risk/total_students*100:.1f}%)")
    print(f"Medium Risk: {medium_risk} ({medium_risk/total_students*100:.1f}%)")
    print(f"Low Risk: {low_risk} ({low_risk/total_students*100:.1f}%)")
    
    avg_attendance = df['attendance_percentage'].mean()
    avg_grade = df['average_grade'].mean()
    total_incidents = df['behavior_incidents'].sum()
    
    print(f"Average Attendance: {avg_attendance:.1f}%")
    print(f"Average Grade: {avg_grade:.1f}%")
    print(f"Total Behavior Incidents: {total_incidents}")
    
    print("\n🎉 Demo data generation completed successfully!")
    print("🚀 You can now run the application with: streamlit run enhanced_dashboard.py")
    print("🔐 Login with: admin / admin123")
    
    return True

if __name__ == "__main__":
    generate_demo_data()

