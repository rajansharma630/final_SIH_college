import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from streamlit_plotly_events import plotly_events
import time
from datetime import datetime, date
import hashlib
from database import StudentDatabase

# Page configuration
st.set_page_config(
    page_title="Advanced Student Risk Management System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize database
db = StudentDatabase()

# Authentication functions
def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    if not any(c.isalpha() for c in password):
        return False, "Password must contain at least one letter"
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number"
    return True, "Password is valid"

def validate_username(username):
    """Validate username"""
    if len(username) < 3:
        return False, "Username must be at least 3 characters long"
    if not username.isalnum():
        return False, "Username can only contain letters and numbers"
    return True, "Username is valid"

def validate_email(email):
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True, "Email is valid"
    return False, "Please enter a valid email address"

# Main app
def main():
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    
    # Sidebar for authentication and navigation
    if not st.session_state.authenticated:
        st.sidebar.title("🔐 Authentication")
        
        # Tabs for login and signup
        auth_tab1, auth_tab2 = st.sidebar.tabs(["Login", "Sign Up"])
        
        with auth_tab1:
            st.subheader("Login")
            username = st.text_input("Username", key="login_username")
            password = st.text_input("Password", type="password", key="login_password")
            
            if st.button("Login", key="login_btn"):
                if username and password:
                    success, result = db.authenticate_user(username, password)
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.current_user = result
                        st.sidebar.success(f"Welcome, {result['username']}!")
                        st.rerun()
                    else:
                        st.sidebar.error(result)
                else:
                    st.sidebar.error("Please enter both username and password")
        
        with auth_tab2:
            st.subheader("Create Account")
            new_username = st.text_input("Username", key="signup_username")
            new_email = st.text_input("Email", key="signup_email")
            new_password = st.text_input("Password", type="password", key="signup_password")
            confirm_password = st.text_input("Confirm Password", type="password", key="confirm_password")
            role = st.selectbox("Role", ["user", "admin"], key="signup_role")
            
            if st.button("Sign Up", key="signup_btn"):
                # Validate inputs
                if not new_username or not new_password or not new_email:
                    st.sidebar.error("Please fill in all required fields")
                elif new_password != confirm_password:
                    st.sidebar.error("Passwords do not match")
                else:
                    # Validate username
                    valid_username, username_msg = validate_username(new_username)
                    if not valid_username:
                        st.sidebar.error(username_msg)
                    else:
                        # Validate email
                        valid_email, email_msg = validate_email(new_email)
                        if not valid_email:
                            st.sidebar.error(email_msg)
                        else:
                            # Validate password
                            valid_password, password_msg = validate_password(new_password)
                            if not valid_password:
                                st.sidebar.error(password_msg)
                            else:
                                # Create user
                                success, result = db.create_user(new_username, new_password, new_email, role)
                                if success:
                                    st.sidebar.success("Account created successfully! Please login.")
                                else:
                                    st.sidebar.error(result)
        
        # Show login page
        st.title("🎓 Advanced Student Risk Management System")
        st.info("Please login or create an account using the sidebar to access the system.")
        
        # Show features
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown("### 👥 Student Management")
            st.markdown("- Add new students")
            st.markdown("- Update student information")
            st.markdown("- Delete students")
            st.markdown("- View all students")
        
        with col2:
            st.markdown("### 📈 Activity Tracking")
            st.markdown("- Log student activities")
            st.markdown("- Track progress over time")
            st.markdown("- Points system")
            st.markdown("- Timeline visualization")
        
        with col3:
            st.markdown("### 📊 Real-Time Dashboard")
            st.markdown("- Live risk monitoring")
            st.markdown("- Interactive charts")
            st.markdown("- Auto-refresh data")
            st.markdown("- Advanced filtering")
        
        return
    
    # Navigation
    current_user = st.session_state.current_user
    st.sidebar.success(f"Welcome, {current_user['username']}!")
    st.sidebar.info(f"Role: {current_user['role'].title()}")
    
    if st.sidebar.button("Logout"):
        st.session_state.authenticated = False
        st.session_state.current_user = None
        st.rerun()
    
    # Navigation menu
    menu_options = ["📊 Dashboard", "👥 Student Management", "📈 Activity Tracking", "⚙️ Settings"]
    
    # Add user management for admins
    if current_user['role'] == 'admin':
        menu_options.append("👤 User Management")
        menu_options.append("📊 Academic Management")
    
    page = st.sidebar.selectbox("Navigate", menu_options)
    
    if page == "📊 Dashboard":
        show_dashboard()
    elif page == "👥 Student Management":
        show_student_management()
    elif page == "📈 Activity Tracking":
        show_activity_tracking()
    elif page == "⚙️ Settings":
        show_settings()
    elif page == "👤 User Management":
        show_user_management()
    elif page == "📊 Academic Management":
        show_academic_management()

def show_dashboard():
    """Enhanced dashboard with real-time updates"""
    st.title("📊 Real-Time Student Risk Dashboard")
    
    # Auto-refresh toggle
    col1, col2 = st.columns([1, 4])
    with col1:
        auto_refresh = st.checkbox("🔄 Auto Refresh", value=True)
    with col2:
        if auto_refresh:
            refresh_interval = st.slider("Refresh Interval (seconds)", 5, 60, 10)
            time.sleep(refresh_interval)
            st.rerun()
    
    # Load data
    try:
        df = db.get_consolidated_data()
        if df.empty:
            st.warning("No student data found. Please add students first.")
            return
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return
    
    # KPIs
    st.subheader("📈 Campus-Wide Overview")
    total_students = len(df)
    high_risk_count = (df['risk_levels'] == 'High').sum()
    medium_risk_count = (df['risk_levels'] == 'Medium').sum()
    low_risk_count = (df['risk_levels'] == 'Low').sum()
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Total Students", total_students)
    with col2:
        st.metric("High Risk", high_risk_count, delta=f"{high_risk_count/total_students*100:.1f}%" if total_students > 0 else "0%")
    with col3:
        st.metric("Medium Risk", medium_risk_count, delta=f"{medium_risk_count/total_students*100:.1f}%" if total_students > 0 else "0%")
    with col4:
        st.metric("Low Risk", low_risk_count, delta=f"{low_risk_count/total_students*100:.1f}%" if total_students > 0 else "0%")
    with col5:
        avg_attendance = df['attendance_percentage'].mean() if not df.empty else 0
        st.metric("Avg Attendance", f"{avg_attendance:.1f}%")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Risk Level Distribution
        risk_counts = df['risk_levels'].value_counts().reset_index()
        risk_counts.columns = ['Risk Level', 'Count']
        
        fig_pie = px.pie(
            risk_counts,
            names='Risk Level',
            values='Count',
            hole=0.4,
            color='Risk Level',
            color_discrete_map={"High": "red", "Medium": "orange", "Low": "green"},
            title="Risk Level Distribution"
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, width='stretch')
    
    with col2:
        # Attendance vs Grades Scatter
        # Clean data for plotting - replace None values with 0
        df_plot = df.copy()
        df_plot['behavior_incidents'] = df_plot['behavior_incidents'].fillna(0)
        df_plot['attendance_percentage'] = df_plot['attendance_percentage'].fillna(0)
        df_plot['average_grade'] = df_plot['average_grade'].fillna(0)
        
        fig_scatter = px.scatter(
            df_plot,
            x='attendance_percentage',
            y='average_grade',
            color='risk_levels',
            size='behavior_incidents',
            hover_data=['student_name', 'student_id'],
            color_discrete_map={"High": "red", "Medium": "orange", "Low": "green"},
            title="Attendance vs Grades Analysis"
        )
        fig_scatter.update_layout(
            xaxis_title="Attendance %",
            yaxis_title="Average Grade %"
        )
        st.plotly_chart(fig_scatter, width='stretch')
    
    # Student List with Risk Filtering
    st.subheader("👥 Student Risk Analysis")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    with col1:
        risk_filter = st.selectbox("Filter by Risk Level", ["All", "High", "Medium", "Low"])
    with col2:
        attendance_filter = st.slider("Min Attendance %", 0, 100, 0)
    with col3:
        grade_filter = st.slider("Min Average Grade %", 0, 100, 0)
    
    # Apply filters
    filtered_df = df.copy()
    if risk_filter != "All":
        filtered_df = filtered_df[filtered_df['risk_levels'] == risk_filter]
    filtered_df = filtered_df[filtered_df['attendance_percentage'] >= attendance_filter]
    filtered_df = filtered_df[filtered_df['average_grade'] >= grade_filter]
    
    # Display filtered results
    if not filtered_df.empty:
        st.write(f"Showing {len(filtered_df)} students")
        
        # Risk badges
        def risk_badge(val):
            if val == "High":
                color = "red"
            elif val == "Medium":
                color = "orange"
            else:
                color = "green"
            return f"<span style='padding:4px 8px; border-radius:6px; background-color:{color}; color:white; font-weight:bold;'>{val}</span>"
        
        display_df = filtered_df.copy()
        display_df['risk_levels'] = display_df['risk_levels'].apply(risk_badge)
        
        # Select columns to display
        columns_to_show = ['student_id', 'student_name', 'attendance_percentage', 
                          'average_grade', 'behavior_incidents', 'risk_levels']
        st.write(display_df[columns_to_show].to_html(escape=False, index=False), unsafe_allow_html=True)
    else:
        st.info("No students match the selected criteria.")

def show_student_management():
    """Student management interface"""
    st.title("👥 Student Management")
    
    # Tabs for different operations
    tab1, tab2, tab3, tab4 = st.tabs(["➕ Add Student", "✏️ Update Student", "🗑️ Delete Student", "📋 View All Students"])
    
    with tab1:
        st.subheader("Add New Student")
        with st.form("add_student_form"):
            col1, col2 = st.columns(2)
            with col1:
                student_id = st.number_input("Student ID", min_value=1, step=1)
                student_name = st.text_input("Student Name")
            with col2:
                email = st.text_input("Email (optional)")
                phone = st.text_input("Phone (optional)")
            
            enrollment_date = st.date_input("Enrollment Date", value=date.today())
            
            if st.form_submit_button("Add Student"):
                if student_id and student_name:
                    success = db.add_student(student_id, student_name, email, phone, enrollment_date)
                    if success:
                        st.success(f"Student {student_name} added successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to add student. Student ID might already exist.")
                else:
                    st.error("Please fill in required fields (Student ID and Name)")
    
    with tab2:
        st.subheader("Update Student Information")
        
        # Get all students for selection
        students_df = db.get_all_students()
        if not students_df.empty:
            student_options = {f"{row['student_id']} - {row['student_name']}": row['student_id'] 
                             for _, row in students_df.iterrows()}
            selected_student = st.selectbox("Select Student to Update", list(student_options.keys()))
            
            if selected_student:
                student_id = student_options[selected_student]
                student_info = db.get_student(student_id)
                
                if student_info:
                    with st.form("update_student_form"):
                        col1, col2 = st.columns(2)
                        with col1:
                            new_name = st.text_input("Student Name", value=student_info['student_name'])
                            new_email = st.text_input("Email", value=student_info['email'] or "")
                        with col2:
                            new_phone = st.text_input("Phone", value=student_info['phone'] or "")
                            new_status = st.selectbox("Status", ["Active", "Inactive"], 
                                                    index=0 if student_info['status'] == 'Active' else 1)
                        
                        if st.form_submit_button("Update Student"):
                            update_data = {
                                'student_name': new_name,
                                'email': new_email if new_email else None,
                                'phone': new_phone if new_phone else None,
                                'status': new_status
                            }
                            
                            success = db.update_student(student_id, **update_data)
                            if success:
                                st.success("Student updated successfully!")
                                st.rerun()
                            else:
                                st.error("Failed to update student.")
        else:
            st.info("No students found. Please add students first.")
    
    with tab3:
        st.subheader("Delete Student")
        
        students_df = db.get_all_students()
        if not students_df.empty:
            student_options = {f"{row['student_id']} - {row['student_name']}": row['student_id'] 
                             for _, row in students_df.iterrows()}
            selected_student = st.selectbox("Select Student to Delete", list(student_options.keys()))
            
            if selected_student:
                student_id = student_options[selected_student]
                student_info = db.get_student(student_id)
                
                if student_info:
                    st.warning(f"⚠️ Are you sure you want to delete student: {student_info['student_name']} (ID: {student_id})?")
                    st.write("This will also delete all related academic records, behavior records, and activities.")
                    
                    if st.button("🗑️ Delete Student", type="primary"):
                        success = db.delete_student(student_id)
                        if success:
                            st.success("Student deleted successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to delete student.")
        else:
            st.info("No students found.")
    
    with tab4:
        st.subheader("All Students")
        students_df = db.get_all_students()
        if not students_df.empty:
            st.dataframe(students_df, width='stretch')
        else:
            st.info("No students found.")

def show_activity_tracking():
    """Activity tracking interface"""
    st.title("📈 Student Activity Tracking")
    
    # Get all students
    students_df = db.get_all_students()
    if students_df.empty:
        st.info("No students found. Please add students first.")
        return
    
    # Student selection
    student_options = {f"{row['student_id']} - {row['student_name']}": row['student_id'] 
                      for _, row in students_df.iterrows()}
    selected_student = st.selectbox("Select Student", list(student_options.keys()))
    
    if selected_student:
        student_id = student_options[selected_student]
        student_info = db.get_student(student_id)
        
        st.subheader(f"Activity Tracking for {student_info['student_name']}")
        
        # Add new activity
        with st.expander("➕ Add New Activity"):
            with st.form("add_activity_form"):
                col1, col2 = st.columns(2)
                with col1:
                    activity_type = st.selectbox("Activity Type", 
                                               ["Academic", "Behavior", "Attendance", "Extra-curricular", "Other"])
                    activity_date = st.date_input("Activity Date", value=date.today())
                with col2:
                    points = st.number_input("Points", min_value=0, max_value=100, value=0)
                
                activity_description = st.text_area("Activity Description")
                
                if st.form_submit_button("Add Activity"):
                    if activity_description:
                        success = db.add_activity(student_id, activity_type, activity_description, activity_date, points)
                        if success:
                            st.success("Activity added successfully!")
                            st.rerun()
                        else:
                            st.error("Failed to add activity.")
                    else:
                        st.error("Please provide activity description.")
        
        # View activities
        activities_df = db.get_student_activities(student_id)
        if not activities_df.empty:
            st.subheader("Recent Activities")
            
            # Activity summary
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Activities", len(activities_df))
            with col2:
                st.metric("Total Points", activities_df['points'].sum())
            with col3:
                academic_activities = len(activities_df[activities_df['activity_type'] == 'Academic'])
                st.metric("Academic Activities", academic_activities)
            with col4:
                recent_activities = len(activities_df[activities_df['activity_date'] >= date.today().replace(day=1)])
                st.metric("This Month", recent_activities)
            
            # Activity timeline
            fig = px.timeline(
                activities_df,
                x_start='activity_date',
                x_end='activity_date',
                y='activity_type',
                color='activity_type',
                hover_data=['activity_description', 'points'],
                title="Activity Timeline"
            )
            st.plotly_chart(fig, width='stretch')
            
            # Activities table
            st.subheader("All Activities")
            st.dataframe(activities_df, width='stretch')
        else:
            st.info("No activities recorded for this student.")

def show_settings():
    """Settings and data management"""
    st.title("⚙️ Settings & Data Management")
    
    tab1, tab2, tab3 = st.tabs(["📊 Data Migration", "🔄 Refresh Data", "📈 System Status"])
    
    with tab1:
        st.subheader("Migrate Data from CSV Files")
        st.info("This will migrate data from your existing CSV files to the database.")
        
        if st.button("🔄 Migrate from CSV Files"):
            try:
                success = db.migrate_from_csv('data/attendance.csv', 'data/grades.csv', 'data/behavior.csv')
                if success:
                    st.success("Data migration completed successfully!")
                else:
                    st.error("Data migration failed. Please check your CSV files.")
            except Exception as e:
                st.error(f"Migration error: {e}")
    
    with tab2:
        st.subheader("Refresh Dashboard Data")
        st.info("Manually refresh the dashboard data from the database.")
        
        if st.button("🔄 Refresh Data"):
            st.rerun()
    
    with tab3:
        st.subheader("System Status")
        
        # Database status
        try:
            students_count = len(db.get_all_students())
            st.success(f"✅ Database connected - {students_count} students in system")
        except Exception as e:
            st.error(f"❌ Database error: {e}")
        
        # File status
        import os
        csv_files = ['data/attendance.csv', 'data/grades.csv', 'data/behavior.csv']
        for file in csv_files:
            if os.path.exists(file):
                st.success(f"✅ {file} exists")
            else:
                st.warning(f"⚠️ {file} not found")

def show_user_management():
    """User management interface for admins"""
    st.title("👤 User Management")
    
    # Check if user is admin
    current_user = st.session_state.current_user
    if current_user['role'] != 'admin':
        st.error("Access denied. Admin privileges required.")
        return
    
    # Tabs for different user operations
    tab1, tab2, tab3 = st.tabs(["👥 View All Users", "➕ Add User", "🔧 Manage Users"])
    
    with tab1:
        st.subheader("All Users")
        users_df = db.get_all_users()
        if not users_df.empty:
            st.dataframe(users_df, width='stretch')
        else:
            st.info("No users found.")
    
    with tab2:
        st.subheader("Add New User")
        with st.form("add_user_form"):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input("Username")
                new_email = st.text_input("Email")
            with col2:
                new_password = st.text_input("Password", type="password")
                new_role = st.selectbox("Role", ["user", "admin"])
            
            if st.form_submit_button("Add User"):
                if new_username and new_password and new_email:
                    # Validate inputs
                    valid_username, username_msg = validate_username(new_username)
                    if not valid_username:
                        st.error(username_msg)
                    else:
                        valid_email, email_msg = validate_email(new_email)
                        if not valid_email:
                            st.error(email_msg)
                        else:
                            valid_password, password_msg = validate_password(new_password)
                            if not valid_password:
                                st.error(password_msg)
                            else:
                                success, result = db.create_user(new_username, new_password, new_email, new_role)
                                if success:
                                    st.success("User created successfully!")
                                    st.rerun()
                                else:
                                    st.error(result)
                else:
                    st.error("Please fill in all required fields")
    
    with tab3:
        st.subheader("Manage Users")
        users_df = db.get_all_users()
        if not users_df.empty:
            # User selection
            user_options = {f"{row['username']} ({row['role']})": row['username'] 
                           for _, row in users_df.iterrows()}
            selected_user = st.selectbox("Select User to Manage", list(user_options.keys()))
            
            if selected_user:
                username = user_options[selected_user]
                user_info = db.get_user_by_username(username)
                
                if user_info:
                    st.write(f"**Managing User:** {user_info['username']}")
                    st.write(f"**Email:** {user_info['email']}")
                    st.write(f"**Role:** {user_info['role']}")
                    st.write(f"**Created:** {user_info['created_at']}")
                    
                    # Change password
                    with st.expander("Change Password"):
                        with st.form("change_password_form"):
                            new_password = st.text_input("New Password", type="password")
                            confirm_password = st.text_input("Confirm Password", type="password")
                            
                            if st.form_submit_button("Change Password"):
                                if new_password and confirm_password:
                                    if new_password == confirm_password:
                                        valid_password, password_msg = validate_password(new_password)
                                        if valid_password:
                                            success = db.update_user_password(username, new_password)
                                            if success:
                                                st.success("Password updated successfully!")
                                            else:
                                                st.error("Failed to update password")
                                        else:
                                            st.error(password_msg)
                                    else:
                                        st.error("Passwords do not match")
                                else:
                                    st.error("Please fill in both password fields")
                    
                    # Delete user
                    with st.expander("Delete User", expanded=False):
                        st.warning(f"⚠️ Are you sure you want to delete user: {username}?")
                        st.write("This action cannot be undone.")
                        
                        if st.button("🗑️ Delete User", type="primary"):
                            if username == current_user['username']:
                                st.error("You cannot delete your own account!")
                            else:
                                success = db.delete_user(username)
                                if success:
                                    st.success("User deleted successfully!")
                                    st.rerun()
                                else:
                                    st.error("Failed to delete user")
        else:
            st.info("No users found.")

def show_academic_management():
    """Academic management interface for admins"""
    st.title("📊 Academic Management")
    
    # Check if user is admin
    current_user = st.session_state.current_user
    if current_user['role'] != 'admin':
        st.error("Access denied. Admin privileges required.")
        return
    
    # Tabs for different academic management operations
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Update Academic Records", "🚨 Update Behavior Records", "📊 View Student History", "📋 Bulk Operations"])
    
    with tab1:
        st.subheader("Update Academic Records")
        
        # Get all students
        students_df = db.get_all_students()
        if students_df.empty:
            st.info("No students found. Please add students first.")
            return
        
        # Student selection
        student_options = {f"{row['student_id']} - {row['student_name']}": row['student_id'] 
                          for _, row in students_df.iterrows()}
        selected_student = st.selectbox("Select Student", list(student_options.keys()))
        
        if selected_student:
            student_id = student_options[selected_student]
            student_info = db.get_student(student_id)
            
            st.write(f"**Updating Academic Records for:** {student_info['student_name']} (ID: {student_id})")
            
            # Get current academic record
            current_record = db.get_latest_academic_record(student_id)
            
            with st.form("update_academic_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Current Values:**")
                    if current_record:
                        st.write(f"Attendance: {current_record.get('attendance_percentage', 'N/A')}%")
                        st.write(f"Average Grade: {current_record.get('average_grade', 'N/A')}%")
                        st.write(f"Failed Assignments: {current_record.get('failed_assignments', 'N/A')}")
                    else:
                        st.write("No academic records found")
                
                with col2:
                    st.write("**New Values:**")
                    attendance = st.number_input("Attendance %", min_value=0.0, max_value=100.0, value=current_record.get('attendance_percentage', 0.0) if current_record else 0.0, step=0.1)
                    average_grade = st.number_input("Average Grade %", min_value=0.0, max_value=100.0, value=current_record.get('average_grade', 0.0) if current_record else 0.0, step=0.1)
                    failed_assignments = st.number_input("Failed Assignments", min_value=0, value=current_record.get('failed_assignments', 0) if current_record else 0, step=1)
                
                semester = st.selectbox("Semester", ["Fall 2024", "Spring 2024", "Summer 2024", "Fall 2023", "Spring 2023"])
                academic_year = st.selectbox("Academic Year", ["2024", "2023", "2022"])
                
                if st.form_submit_button("Update Academic Record"):
                    success = db.update_academic_record(
                        student_id=student_id,
                        attendance_percentage=attendance,
                        average_grade=average_grade,
                        failed_assignments=failed_assignments,
                        semester=semester,
                        academic_year=academic_year
                    )
                    
                    if success:
                        st.success("Academic record updated successfully!")
                        # Recalculate risk assessment
                        db.calculate_risk_assessment(student_id)
                        st.rerun()
                    else:
                        st.error("Failed to update academic record")
    
    with tab2:
        st.subheader("Update Behavior Records")
        
        # Student selection
        student_options = {f"{row['student_id']} - {row['student_name']}": row['student_id'] 
                          for _, row in students_df.iterrows()}
        selected_student = st.selectbox("Select Student for Behavior Update", list(student_options.keys()), key="behavior_student")
        
        if selected_student:
            student_id = student_options[selected_student]
            student_info = db.get_student(student_id)
            
            st.write(f"**Updating Behavior Records for:** {student_info['student_name']} (ID: {student_id})")
            
            # Get current behavior record
            current_record = db.get_latest_behavior_record(student_id)
            
            with st.form("update_behavior_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Current Values:**")
                    if current_record:
                        st.write(f"Incidents: {current_record.get('incidents', 'N/A')}")
                        st.write(f"Incident Type: {current_record.get('incident_type', 'N/A')}")
                        st.write(f"Description: {current_record.get('description', 'N/A')}")
                    else:
                        st.write("No behavior records found")
                
                with col2:
                    st.write("**New Values:**")
                    incidents = st.number_input("Behavior Incidents", min_value=0, value=current_record.get('incidents', 0) if current_record else 0, step=1)
                    incident_type = st.selectbox("Incident Type", ["General", "Disciplinary", "Academic", "Attendance", "Other"])
                    description = st.text_area("Description", value=current_record.get('description', '') if current_record else '')
                
                semester = st.selectbox("Semester", ["Fall 2024", "Spring 2024", "Summer 2024", "Fall 2023", "Spring 2023"], key="behavior_semester")
                academic_year = st.selectbox("Academic Year", ["2024", "2023", "2022"], key="behavior_year")
                
                if st.form_submit_button("Update Behavior Record"):
                    success = db.update_behavior_record(
                        student_id=student_id,
                        incidents=incidents,
                        incident_type=incident_type,
                        description=description,
                        semester=semester,
                        academic_year=academic_year
                    )
                    
                    if success:
                        st.success("Behavior record updated successfully!")
                        # Recalculate risk assessment
                        db.calculate_risk_assessment(student_id)
                        st.rerun()
                    else:
                        st.error("Failed to update behavior record")
    
    with tab3:
        st.subheader("View Student Academic & Behavior History")
        
        # Student selection
        student_options = {f"{row['student_id']} - {row['student_name']}": row['student_id'] 
                          for _, row in students_df.iterrows()}
        selected_student = st.selectbox("Select Student to View History", list(student_options.keys()), key="history_student")
        
        if selected_student:
            student_id = student_options[selected_student]
            student_info = db.get_student(student_id)
            
            st.write(f"**Academic & Behavior History for:** {student_info['student_name']} (ID: {student_id})")
            
            # Academic history
            st.subheader("📚 Academic History")
            academic_history = db.get_student_academic_history(student_id)
            if not academic_history.empty:
                st.dataframe(academic_history, width='stretch')
            else:
                st.info("No academic records found for this student")
            
            # Behavior history
            st.subheader("🚨 Behavior History")
            behavior_history = db.get_student_behavior_history(student_id)
            if not behavior_history.empty:
                st.dataframe(behavior_history, width='stretch')
            else:
                st.info("No behavior records found for this student")
            
            # Risk assessment history
            st.subheader("⚠️ Risk Assessment History")
            risk_history = db.get_consolidated_data()
            student_risk = risk_history[risk_history['student_id'] == student_id]
            if not student_risk.empty:
                st.write(f"**Current Risk Level:** {student_risk.iloc[0]['risk_levels']}")
                st.write(f"**Current Attendance:** {student_risk.iloc[0]['attendance_percentage']}%")
                st.write(f"**Current Average Grade:** {student_risk.iloc[0]['average_grade']}%")
                st.write(f"**Current Behavior Incidents:** {student_risk.iloc[0]['behavior_incidents']}")
            else:
                st.info("No risk assessment data available")
    
    with tab4:
        st.subheader("Bulk Operations")
        
        st.write("**Bulk Update Academic Records**")
        st.info("This feature allows you to update multiple students' academic records at once.")
        
        # File upload for bulk operations
        uploaded_file = st.file_uploader("Upload CSV file for bulk update", type=['csv'])
        
        if uploaded_file is not None:
            try:
                import io
                df_bulk = pd.read_csv(io.StringIO(uploaded_file.getvalue().decode('utf-8')))
                
                st.write("**Preview of uploaded data:**")
                st.dataframe(df_bulk.head(), width='stretch')
                
                # Expected columns
                expected_columns = ['StudentID', 'Attendance_Percentage', 'Average_Grade', 'Failed_Assignments']
                if all(col in df_bulk.columns for col in expected_columns):
                    st.success("✅ File format is correct!")
                    
                    if st.button("Process Bulk Update"):
                        success_count = 0
                        error_count = 0
                        
                        for _, row in df_bulk.iterrows():
                            try:
                                success = db.update_academic_record(
                                    student_id=row['StudentID'],
                                    attendance_percentage=row['Attendance_Percentage'],
                                    average_grade=row['Average_Grade'],
                                    failed_assignments=row['Failed_Assignments']
                                )
                                if success:
                                    success_count += 1
                                else:
                                    error_count += 1
                            except Exception as e:
                                error_count += 1
                                st.error(f"Error processing student {row['StudentID']}: {e}")
                        
                        st.success(f"Bulk update completed! Success: {success_count}, Errors: {error_count}")
                        st.rerun()
                else:
                    st.error(f"❌ File must contain columns: {', '.join(expected_columns)}")
                    
            except Exception as e:
                st.error(f"Error reading file: {e}")
        
        # Sample CSV download
        st.write("**Download Sample CSV Template**")
        sample_data = {
            'StudentID': [101, 102, 103],
            'Attendance_Percentage': [85.5, 92.0, 78.5],
            'Average_Grade': [75.0, 88.5, 65.0],
            'Failed_Assignments': [2, 0, 4]
        }
        sample_df = pd.DataFrame(sample_data)
        csv = sample_df.to_csv(index=False)
        st.download_button(
            label="Download Sample CSV",
            data=csv,
            file_name="academic_bulk_update_template.csv",
            mime="text/csv"
        )

if __name__ == "__main__":
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'current_user' not in st.session_state:
        st.session_state.current_user = None
    
    main()
