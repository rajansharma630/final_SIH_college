import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_plotly_events import plotly_events

# --- Page Configuration ---
st.set_page_config(page_title="Student Success Dashboard", layout="wide")
st.title("🎓 Student Success Dashboard")

# --- Load Data ---
try:
    df = pd.read_csv('consolidated_student_data.csv')
except FileNotFoundError:
    st.error("Error: 'consolidated_student_data.csv' not found. Please run `process_data.py` first.")
    st.stop()

# --- Dashboard KPIs ---
st.subheader("Campus-Wide Overview")
total_students = len(df)
high_risk_count = (df['risk_levels'] == 'High').sum()
medium_risk_count = (df['risk_levels'] == 'Medium').sum()
low_risk_count = (df['risk_levels'] == 'Low').sum()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Students", total_students)
col2.metric("High Risk Students", high_risk_count)
col3.metric("Medium Risk Students", medium_risk_count)
col4.metric("Low Risk Students", low_risk_count)

# --- Risk Level Distribution Chart ---
risk_counts = df['risk_levels'].value_counts().reset_index()
risk_counts.columns = ['Risk Level', 'Count']

fig = px.pie(
    risk_counts,
    names='Risk Level',
    values='Count',
    hole=0.4,
    color='Risk Level',
    color_discrete_map={"High": "red", "Medium": "orange", "Low": "green"},
    custom_data=['Risk Level']  # attach Risk Level to each slice
)
fig.update_traces(textposition='inside', textinfo='percent+label')

st.subheader("Risk Level Distribution")
selected_points = plotly_events(fig, click_event=True, hover_event=False)

# --- At-Risk Student Roster ---
st.subheader("At-Risk Student Roster")

# Check if user clicked a slice
if selected_points:
    # safely read from custom_data
    clicked_risk = selected_points[0]["customdata"][0]
    df_filtered = df[df['risk_levels'] == clicked_risk]
    st.info(f"📌 Showing only **{clicked_risk} Risk** students")
else:
    df_filtered = df

# Function to return color badge for Risk Level
def risk_badge(val):
    if val == "High":
        color = "red"
    elif val == "Medium":
        color = "orange"
    else:
        color = "green"
    return f"<span style='padding:4px 8px; border-radius:6px; background-color:{color}; color:white; font-weight:bold;'>{val}</span>"

# Apply badges
df_display = df_filtered.copy()
df_display['risk_levels'] = df_display['risk_levels'].apply(risk_badge)

st.write(df_display.to_html(escape=False, index=False), unsafe_allow_html=True)

# --- Individual Student Drill-Down ---
st.subheader("Individual Student Analysis")
student_list = df_filtered['StudentName'].unique()
selected_student_name = st.selectbox("Select a Student to View Details", student_list)

if selected_student_name:
    student_data = df_filtered[df_filtered['StudentName'] == selected_student_name].iloc[0]

    # Clean heading
    st.markdown(f"### Details for StudentID {student_data['StudentID']} - {student_data['StudentName']}")

    # --- Risk Level with Color Badge ---
    risk_level = student_data['risk_levels']
    if risk_level == "High":
        risk_color = "red"
    elif risk_level == "Medium":
        risk_color = "orange"
    else:
        risk_color = "green"

    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(
        f"<div style='padding:8px; border-radius:10px; background-color:{risk_color}; color:white; text-align:center; font-weight:bold;'>"
        f"Risk Level<br>{risk_level}</div>",
        unsafe_allow_html=True
    )
    c2.metric("Average Grade", f"{student_data['Average_Grade']}%")
    c3.metric("Attendance", f"{student_data['Attendance_Percentage']}%")
    c4.metric("Behavior Incidents", student_data['Behavior_Incidents'])

    # Risk Warnings
    st.write("**Key Risk Factors:**")
    if student_data['Attendance_Percentage'] < 80:
        st.warning(f"- Attendance is critically low at {student_data['Attendance_Percentage']}%.")
    if student_data['Average_Grade'] < 65:
        st.warning(f"- Average grade is below passing at {student_data['Average_Grade']}%.")
    if student_data['Behavior_Incidents'] > 2:
        st.warning(f"- High number of behavior incidents: {student_data['Behavior_Incidents']}.")
