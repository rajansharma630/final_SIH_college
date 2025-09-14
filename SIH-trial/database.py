import sqlite3
import pandas as pd
from datetime import datetime, date
import os
import hashlib

class StudentDatabase:
    def __init__(self, db_path="student_management.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                student_id INTEGER PRIMARY KEY,
                student_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                enrollment_date DATE,
                status TEXT DEFAULT 'Active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Academic records table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS academic_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                attendance_percentage REAL,
                average_grade REAL,
                failed_assignments INTEGER,
                semester TEXT,
                academic_year TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        
        # Behavior records table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS behavior_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                incidents INTEGER,
                incident_type TEXT,
                description TEXT,
                semester TEXT,
                academic_year TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        
        # Student activities table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS student_activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                activity_type TEXT NOT NULL,
                activity_description TEXT,
                activity_date DATE,
                points INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        
        # Risk assessments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS risk_assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                risk_level TEXT,
                risk_factors TEXT,
                assessment_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students (student_id)
            )
        ''')
        
        # Users table for authentication
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'admin',
                email TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_student(self, student_id, student_name, email=None, phone=None, enrollment_date=None):
        """Add a new student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO students (student_id, student_name, email, phone, enrollment_date)
                VALUES (?, ?, ?, ?, ?)
            ''', (student_id, student_name, email, phone, enrollment_date))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
        finally:
            conn.close()
    
    def update_student(self, student_id, **kwargs):
        """Update student information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build dynamic update query
        update_fields = []
        values = []
        
        for field, value in kwargs.items():
            if field in ['student_name', 'email', 'phone', 'status']:
                update_fields.append(f"{field} = ?")
                values.append(value)
        
        if not update_fields:
            return False
        
        update_fields.append("updated_at = CURRENT_TIMESTAMP")
        values.append(student_id)
        
        query = f"UPDATE students SET {', '.join(update_fields)} WHERE student_id = ?"
        
        try:
            cursor.execute(query, values)
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()
    
    def delete_student(self, student_id):
        """Delete a student and all related records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Delete related records first
            cursor.execute("DELETE FROM academic_records WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM behavior_records WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM student_activities WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM risk_assessments WHERE student_id = ?", (student_id,))
            
            # Delete student
            cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()
    
    def get_student(self, student_id):
        """Get student information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            columns = [description[0] for description in cursor.description]
            return dict(zip(columns, result))
        return None
    
    def get_all_students(self):
        """Get all students"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT * FROM students ORDER BY student_id", conn)
        conn.close()
        return df
    
    def add_academic_record(self, student_id, attendance_percentage, average_grade, 
                           failed_assignments, semester="Fall 2024", academic_year="2024"):
        """Add academic record for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO academic_records 
                (student_id, attendance_percentage, average_grade, failed_assignments, semester, academic_year)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (student_id, attendance_percentage, average_grade, failed_assignments, semester, academic_year))
            conn.commit()
            return True
        finally:
            conn.close()
    
    def add_behavior_record(self, student_id, incidents, incident_type="General", 
                           description="", semester="Fall 2024", academic_year="2024"):
        """Add behavior record for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO behavior_records 
                (student_id, incidents, incident_type, description, semester, academic_year)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (student_id, incidents, incident_type, description, semester, academic_year))
            conn.commit()
            return True
        finally:
            conn.close()
    
    def add_activity(self, student_id, activity_type, activity_description, 
                    activity_date=None, points=0):
        """Add a student activity"""
        if activity_date is None:
            activity_date = date.today()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO student_activities 
                (student_id, activity_type, activity_description, activity_date, points)
                VALUES (?, ?, ?, ?, ?)
            ''', (student_id, activity_type, activity_description, activity_date, points))
            conn.commit()
            return True
        finally:
            conn.close()
    
    def get_student_activities(self, student_id):
        """Get all activities for a student"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('''
            SELECT * FROM student_activities 
            WHERE student_id = ? 
            ORDER BY activity_date DESC
        ''', conn, params=(student_id,))
        conn.close()
        return df
    
    def calculate_risk_assessment(self, student_id):
        """Calculate risk level for a student based on latest records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get latest academic record
        cursor.execute('''
            SELECT attendance_percentage, average_grade, failed_assignments
            FROM academic_records 
            WHERE student_id = ? 
            ORDER BY created_at DESC 
            LIMIT 1
        ''', (student_id,))
        academic = cursor.fetchone()
        
        # Get latest behavior record
        cursor.execute('''
            SELECT incidents
            FROM behavior_records 
            WHERE student_id = ? 
            ORDER BY created_at DESC 
            LIMIT 1
        ''', (student_id,))
        behavior = cursor.fetchone()
        
        conn.close()
        
        if not academic or not behavior:
            return "Unknown"
        
        attendance, avg_grade, failed_assignments = academic
        incidents = behavior[0]
        
        # Risk calculation logic
        high_risk_conditions = (
            attendance < 80 or avg_grade < 65 or incidents > 2
        )
        medium_risk_conditions = (
            attendance < 90 or avg_grade < 75
        )
        
        if high_risk_conditions:
            risk_level = "High"
        elif medium_risk_conditions:
            risk_level = "Medium"
        else:
            risk_level = "Low"
        
        # Store risk assessment
        self.store_risk_assessment(student_id, risk_level, {
            'attendance': attendance,
            'average_grade': avg_grade,
            'failed_assignments': failed_assignments,
            'incidents': incidents
        })
        
        return risk_level
    
    def store_risk_assessment(self, student_id, risk_level, risk_factors):
        """Store risk assessment in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO risk_assessments (student_id, risk_level, risk_factors, assessment_date)
                VALUES (?, ?, ?, ?)
            ''', (student_id, risk_level, str(risk_factors), date.today()))
            conn.commit()
        finally:
            conn.close()
    
    def create_user(self, username, password, email=None, role='user'):
        """Create a new user account"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Check if username already exists
            cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
            if cursor.fetchone():
                return False, "Username already exists"
            
            # Hash the password
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            # Insert new user
            cursor.execute('''
                INSERT INTO users (username, password_hash, email, role)
                VALUES (?, ?, ?, ?)
            ''', (username, password_hash, email, role))
            conn.commit()
            return True, "User created successfully"
        except Exception as e:
            return False, f"Error creating user: {str(e)}"
        finally:
            conn.close()
    
    def authenticate_user(self, username, password):
        """Authenticate user login"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            cursor.execute('''
                SELECT id, username, role, email FROM users 
                WHERE username = ? AND password_hash = ?
            ''', (username, password_hash))
            result = cursor.fetchone()
            
            if result:
                return True, {
                    'id': result[0],
                    'username': result[1],
                    'role': result[2],
                    'email': result[3]
                }
            else:
                return False, "Invalid username or password"
        except Exception as e:
            return False, f"Authentication error: {str(e)}"
        finally:
            conn.close()
    
    def get_user_by_username(self, username):
        """Get user information by username"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            result = cursor.fetchone()
            if result:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, result))
            return None
        finally:
            conn.close()
    
    def update_user_password(self, username, new_password):
        """Update user password"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            password_hash = hashlib.sha256(new_password.encode()).hexdigest()
            cursor.execute('''
                UPDATE users SET password_hash = ? WHERE username = ?
            ''', (password_hash, username))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()
    
    def delete_user(self, username):
        """Delete a user account"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute("DELETE FROM users WHERE username = ?", (username,))
            conn.commit()
            return cursor.rowcount > 0
        finally:
            conn.close()
    
    def get_all_users(self):
        """Get all users (admin only)"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query("SELECT id, username, email, role, created_at FROM users ORDER BY created_at", conn)
        conn.close()
        return df
    
    def update_academic_record(self, student_id, attendance_percentage=None, average_grade=None, 
                              failed_assignments=None, semester="Fall 2024", academic_year="2024"):
        """Update academic record for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Check if record exists
            cursor.execute('''
                SELECT id FROM academic_records 
                WHERE student_id = ? AND semester = ? AND academic_year = ?
            ''', (student_id, semester, academic_year))
            
            if cursor.fetchone():
                # Update existing record
                update_fields = []
                values = []
                
                if attendance_percentage is not None:
                    update_fields.append("attendance_percentage = ?")
                    values.append(attendance_percentage)
                if average_grade is not None:
                    update_fields.append("average_grade = ?")
                    values.append(average_grade)
                if failed_assignments is not None:
                    update_fields.append("failed_assignments = ?")
                    values.append(failed_assignments)
                
                if update_fields:
                    update_fields.append("updated_at = CURRENT_TIMESTAMP")
                    values.extend([student_id, semester, academic_year])
                    
                    query = f"UPDATE academic_records SET {', '.join(update_fields)} WHERE student_id = ? AND semester = ? AND academic_year = ?"
                    cursor.execute(query, values)
            else:
                # Create new record
                cursor.execute('''
                    INSERT INTO academic_records 
                    (student_id, attendance_percentage, average_grade, failed_assignments, semester, academic_year)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (student_id, 
                      attendance_percentage if attendance_percentage is not None else 0,
                      average_grade if average_grade is not None else 0,
                      failed_assignments if failed_assignments is not None else 0,
                      semester, academic_year))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating academic record: {e}")
            return False
        finally:
            conn.close()
    
    def update_behavior_record(self, student_id, incidents=None, incident_type="General", 
                              description="", semester="Fall 2024", academic_year="2024"):
        """Update behavior record for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Check if record exists
            cursor.execute('''
                SELECT id FROM behavior_records 
                WHERE student_id = ? AND semester = ? AND academic_year = ?
            ''', (student_id, semester, academic_year))
            
            if cursor.fetchone():
                # Update existing record
                if incidents is not None:
                    cursor.execute('''
                        UPDATE behavior_records 
                        SET incidents = ?, incident_type = ?, description = ?
                        WHERE student_id = ? AND semester = ? AND academic_year = ?
                    ''', (incidents, incident_type, description, student_id, semester, academic_year))
            else:
                # Create new record
                cursor.execute('''
                    INSERT INTO behavior_records 
                    (student_id, incidents, incident_type, description, semester, academic_year)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (student_id, 
                      incidents if incidents is not None else 0,
                      incident_type, description, semester, academic_year))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating behavior record: {e}")
            return False
        finally:
            conn.close()
    
    def get_student_academic_history(self, student_id):
        """Get academic history for a student"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('''
            SELECT * FROM academic_records 
            WHERE student_id = ? 
            ORDER BY created_at DESC
        ''', conn, params=(student_id,))
        conn.close()
        return df
    
    def get_student_behavior_history(self, student_id):
        """Get behavior history for a student"""
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql_query('''
            SELECT * FROM behavior_records 
            WHERE student_id = ? 
            ORDER BY created_at DESC
        ''', conn, params=(student_id,))
        conn.close()
        return df
    
    def get_latest_academic_record(self, student_id):
        """Get latest academic record for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM academic_records 
                WHERE student_id = ? 
                ORDER BY created_at DESC 
                LIMIT 1
            ''', (student_id,))
            result = cursor.fetchone()
            
            if result:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, result))
            return None
        finally:
            conn.close()
    
    def get_latest_behavior_record(self, student_id):
        """Get latest behavior record for a student"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT * FROM behavior_records 
                WHERE student_id = ? 
                ORDER BY created_at DESC 
                LIMIT 1
            ''', (student_id,))
            result = cursor.fetchone()
            
            if result:
                columns = [description[0] for description in cursor.description]
                return dict(zip(columns, result))
            return None
        finally:
            conn.close()
    
    def get_consolidated_data(self):
        """Get consolidated data for dashboard"""
        conn = sqlite3.connect(self.db_path)
        
        query = '''
            SELECT 
                s.student_id,
                s.student_name,
                s.email,
                s.status,
                COALESCE(ar.attendance_percentage, 0) as attendance_percentage,
                COALESCE(ar.average_grade, 0) as average_grade,
                COALESCE(ar.failed_assignments, 0) as failed_assignments,
                COALESCE(br.incidents, 0) as behavior_incidents,
                ra.risk_level as risk_levels
            FROM students s
            LEFT JOIN (
                SELECT student_id, attendance_percentage, average_grade, failed_assignments,
                       ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY created_at DESC) as rn
                FROM academic_records
            ) ar ON s.student_id = ar.student_id AND ar.rn = 1
            LEFT JOIN (
                SELECT student_id, incidents,
                       ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY created_at DESC) as rn
                FROM behavior_records
            ) br ON s.student_id = br.student_id AND br.rn = 1
            LEFT JOIN (
                SELECT student_id, risk_level,
                       ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY assessment_date DESC) as rn
                FROM risk_assessments
            ) ra ON s.student_id = ra.student_id AND ra.rn = 1
            WHERE s.status = 'Active'
        '''
        
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Fill any remaining NaN values with defaults
        df['attendance_percentage'] = df['attendance_percentage'].fillna(0)
        df['average_grade'] = df['average_grade'].fillna(0)
        df['failed_assignments'] = df['failed_assignments'].fillna(0)
        df['behavior_incidents'] = df['behavior_incidents'].fillna(0)
        
        # Calculate risk levels for students without assessments
        for idx, row in df.iterrows():
            if pd.isna(row['risk_levels']):
                risk_level = self.calculate_risk_assessment(row['student_id'])
                df.at[idx, 'risk_levels'] = risk_level
        
        return df
    
    def migrate_from_csv(self, attendance_file, grades_file, behavior_file):
        """Migrate data from CSV files to database"""
        try:
            # Read CSV files
            attendance_df = pd.read_csv(attendance_file)
            grades_df = pd.read_csv(grades_file)
            behavior_df = pd.read_csv(behavior_file)
            
            # Add students
            for _, row in attendance_df.iterrows():
                self.add_student(
                    student_id=row['StudentID'],
                    student_name=row['StudentName']
                )
            
            # Add academic records
            for _, row in grades_df.iterrows():
                self.add_academic_record(
                    student_id=row['StudentID'],
                    attendance_percentage=attendance_df[attendance_df['StudentID'] == row['StudentID']]['Attendance_Percentage'].iloc[0],
                    average_grade=row['Average_Grade'],
                    failed_assignments=row['Failed_Assignments']
                )
            
            # Add behavior records
            for _, row in behavior_df.iterrows():
                self.add_behavior_record(
                    student_id=row['StudentID'],
                    incidents=row['Behavior_Incidents']
                )
            
            print("Migration completed successfully!")
            return True
            
        except Exception as e:
            print(f"Migration failed: {e}")
            return False

# Initialize database
db = StudentDatabase()
