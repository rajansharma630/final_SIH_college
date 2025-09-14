# 🎓 Advanced Student Risk Management System

A comprehensive web-based application for managing student data, tracking activities, and assessing risk levels in real-time.

## ✨ Features

### 🔐 Authentication & Security
- User login system with role-based access
- Secure session management
- Protected routes and data access

### 👥 Student Management
- **Add Students**: Create new student profiles with contact information
- **Update Students**: Modify student details, contact info, and status
- **Delete Students**: Remove students and all associated data
- **View All Students**: Comprehensive student listing with search and filters

### 📈 Activity Tracking
- **Activity Logging**: Track various student activities (Academic, Behavior, Attendance, Extra-curricular)
- **Points System**: Assign points to activities for gamification
- **Timeline View**: Visual timeline of student activities
- **Activity Analytics**: Summary statistics and trends

### 📊 Real-Time Dashboard
- **Auto-Refresh**: Configurable auto-refresh intervals (5-60 seconds)
- **Risk Assessment**: Real-time risk level calculation and updates
- **Interactive Charts**: Pie charts, scatter plots, and timeline visualizations
- **KPI Metrics**: Key performance indicators with trend analysis
- **Advanced Filtering**: Filter by risk level, attendance, grades, and more

### 🗄️ Database Management
- **SQLite Database**: Robust data persistence with relational structure
- **Data Migration**: Import from existing CSV files
- **Data Export**: Export data to CSV for compatibility
- **Automatic Risk Calculation**: Continuous risk assessment updates

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project files**

2. **Run the setup script**:
   ```bash
   python setup.py
   ```
   This will:
   - Install all required packages
   - Initialize the database
   - Migrate existing CSV data (if available)
   - Create necessary directories

3. **Start the application**:
   ```bash
   streamlit run enhanced_dashboard.py
   ```

4. **Access the application**:
   - Open your browser to `http://localhost:8501`
   - Login with default credentials:
     - Username: `admin`
     - Password: `admin123`

## 📁 Project Structure

```
SIH-trial/
├── enhanced_dashboard.py          # Main Streamlit application
├── database.py                    # Database management and operations
├── enhanced_data_processor.py     # Data processing and migration
├── setup.py                      # Setup and installation script
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── data/                         # Original CSV data files
│   ├── attendance.csv
│   ├── grades.csv
│   └── behavior.csv
├── student_management.db         # SQLite database (created automatically)
└── consolidated_student_data.csv # Exported data (created automatically)
```

## 🔧 Configuration

### Database
The system uses SQLite for data storage. The database file (`student_management.db`) is created automatically and contains the following tables:
- `students`: Student basic information
- `academic_records`: Academic performance data
- `behavior_records`: Behavior incident tracking
- `student_activities`: Activity logging
- `risk_assessments`: Risk level calculations
- `users`: User authentication

### Risk Assessment Algorithm
Students are classified into risk levels based on:
- **High Risk**: Attendance < 80% OR Average Grade < 65% OR Behavior Incidents > 2
- **Medium Risk**: Attendance < 90% OR Average Grade < 75%
- **Low Risk**: All other students

## 📊 Usage Guide

### Dashboard
1. **Overview**: View campus-wide statistics and KPIs
2. **Charts**: Interactive visualizations of risk distribution and academic performance
3. **Student List**: Filterable list of students with risk indicators
4. **Auto-Refresh**: Enable automatic data updates

### Student Management
1. **Add Student**: Fill in student details and enrollment information
2. **Update Student**: Modify existing student information
3. **Delete Student**: Remove student and all associated records
4. **View Students**: Browse all students with search capabilities

### Activity Tracking
1. **Select Student**: Choose a student from the dropdown
2. **Add Activity**: Log new activities with descriptions and points
3. **View Timeline**: See chronological activity history
4. **Analytics**: View activity summaries and statistics

### Settings
1. **Data Migration**: Import data from CSV files
2. **Refresh Data**: Manually update dashboard data
3. **System Status**: Check database and file system status

## 🔄 Data Migration

If you have existing CSV files, the system can automatically migrate them:

1. Place your CSV files in the `data/` directory:
   - `attendance.csv`: StudentID, StudentName, Attendance_Percentage
   - `grades.csv`: StudentID, Average_Grade, Failed_Assignments
   - `behavior.csv`: StudentID, Behavior_Incidents

2. Run the migration from the Settings page or use:
   ```bash
   python enhanced_data_processor.py
   ```

## 🛠️ Development

### Adding New Features
1. **Database Changes**: Modify `database.py` for new tables/fields
2. **UI Changes**: Update `enhanced_dashboard.py` for new interface elements
3. **Data Processing**: Extend `enhanced_data_processor.py` for new algorithms

### Customization
- **Risk Algorithm**: Modify the risk calculation logic in `database.py`
- **UI Theme**: Customize Streamlit theme in the dashboard
- **Authentication**: Implement proper user management in `database.py`

## 📈 Performance

- **Real-time Updates**: Dashboard refreshes automatically
- **Efficient Queries**: Optimized database queries for fast loading
- **Scalable Architecture**: Supports hundreds of students
- **Memory Efficient**: Streamlit's efficient data handling

## 🔒 Security Features

- **User Authentication**: Login system with session management
- **Data Validation**: Input validation and sanitization
- **SQL Injection Protection**: Parameterized queries
- **Session Security**: Secure session handling

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**:
   - Check if `student_management.db` exists
   - Run `python setup.py` to reinitialize

2. **Import Errors**:
   - Install requirements: `pip install -r requirements.txt`
   - Check Python version (3.8+ required)

3. **Data Not Loading**:
   - Check CSV file formats and column names
   - Run data migration from Settings page

4. **Login Issues**:
   - Use default credentials: admin/admin123
   - Check browser console for errors

### Support
For issues or questions:
1. Check the console output for error messages
2. Verify all files are in the correct locations
3. Ensure all dependencies are installed
4. Check database file permissions

## 🚀 Future Enhancements

- **Email Notifications**: Automated alerts for high-risk students
- **Advanced Analytics**: Machine learning-based risk prediction
- **Mobile App**: Mobile interface for on-the-go access
- **API Integration**: REST API for external system integration
- **Advanced Reporting**: PDF report generation
- **Multi-tenant Support**: Support for multiple institutions

## 📄 License

This project is developed for educational purposes. Please ensure compliance with your institution's data privacy policies when handling student information.

---

**Note**: This system handles sensitive student data. Ensure proper security measures and compliance with data protection regulations in your jurisdiction.

