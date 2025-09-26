import streamlit as st
import sqlite3
import pandas as pd
import smtplib
from email.mime.text import MIMEText

# ----------------------------
# Database Setup
# ----------------------------
conn = sqlite3.connect("attendance.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    reg_no TEXT PRIMARY KEY,
    name TEXT,
    email TEXT,
    attendance INTEGER
)
""")
conn.commit()

# ----------------------------
# Email Alert Function
# ----------------------------
EMAIL_ADDRESS = "yourgmail@gmail.com"   # replace
EMAIL_PASSWORD = "your-app-password"    # replace

def send_email_alert(to_email, student_name, attendance_percent):
    subject = "Attendance Shortage Alert"
    body = f"""
    Dear {student_name},

    Your attendance is currently {attendance_percent}%,
    which is below the required 75%.

    Please attend classes regularly.

    Regards,
    College Admin
    """
    msg = MIMEText(body)
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = to_email
    msg['Subject'] = subject

    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, to_email, msg.as_string())
        st.success(f"Email sent to {student_name} ({to_email})")
    except Exception as e:
        st.error(f"Error sending email: {e}")

# ----------------------------
# Streamlit UI
# ----------------------------
st.title("📊 Student Attendance Tracker")

menu = ["Add Student", "Update Attendance", "View Attendance"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Add Student":
    st.subheader("➕ Add New Student")
    reg_no = st.text_input("Register Number")
    name = st.text_input("Name")
    email = st.text_input("Email")
    if st.button("Add Student"):
        cursor.execute("INSERT OR REPLACE INTO students VALUES (?, ?, ?, ?)", 
                       (reg_no, name, email, 100))
        conn.commit()
        st.success(f"Student {name} added successfully!")

elif choice == "Update Attendance":
    st.subheader("✏️ Update Student Attendance")
    reg_no = st.text_input("Enter Register Number")
    new_attendance = st.number_input("Attendance %", min_value=0, max_value=100, step=1)
    if st.button("Update"):
        cursor.execute("UPDATE students SET attendance=? WHERE reg_no=?", 
                       (new_attendance, reg_no))
        conn.commit()
        st.success(f"Attendance updated for {reg_no}")

        # check if < 75% and send alert
        cursor.execute("SELECT name, email FROM students WHERE reg_no=?", (reg_no,))
        row = cursor.fetchone()
        if row and new_attendance < 75:
            send_email_alert(row[1], row[0], new_attendance)

elif choice == "View Attendance":
    st.subheader("📋 All Students Attendance")
    df = pd.read_sql_query("SELECT * FROM students", conn)
    st.dataframe(df)
