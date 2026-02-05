import smtplib
from datetime import datetime
from email.mime.text import MIMEText
import pandas as pd
import random
import re

# Load the dataset
df = pd.read_csv('zocdoc.csv')

# Dictionary to store appointments (date -> time -> doctor)
appointments = {}

# Dictionary to track user's appointments
user_appointments = {}

# Dictionary to store doctors by specialty
doctors_by_specialty = df.groupby('speciality')['Doctor\'s Name'].apply(list).to_dict()

# Mapping of symptoms to specialties
symptom_to_specialty = {
    "fever": "General Physician",
    "cough": "Pulmonologist",
    "chest pain": "Cardiologist",
    "skin rash": "Dermatologist",
    "eye pain": "Ophthalmologist",
    "toothache": "Dentist",
    "joint pain": "Orthopedic",
    "stomach pain": "Gastroenterologist"
}

def send_email(to_email, subject, body):
    sender_email = "doctorappointmentchatbot@gmail.com"
    password = "tpvb nebt xkak azog"

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, password)
            server.sendmail(sender_email, to_email, msg.as_string())
        print("Email sent successfully!")
    except Exception as e:
        print("Error sending email:", e)

def validate_mobile(mobile):
    return re.match(r'^\d{10}$', mobile) is not None

def parse_date(date_str):
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None

def book_appointment():
    name = input("Enter your name: ")
    email = input("Enter your email: ")
    mobile = input("Enter your mobile number: ")
    while not validate_mobile(mobile):
        print("Mobile number must be 10 digits.")
        mobile = input("Enter your mobile number: ")
    age = input("Enter your age: ")
    gender = input("Enter your gender: ")
    symptoms = input("Enter your symptoms: ").lower()

    # Suggest specialty based on symptoms
    suggested_specialty = symptom_to_specialty.get(symptoms, "General Physician")
    print(f"Based on your symptoms, we recommend a {suggested_specialty}.")

    if suggested_specialty not in doctors_by_specialty:
        print("No doctors available for the suggested specialty.")
        return

    doctors = doctors_by_specialty[suggested_specialty]

    print("\nAvailable doctors:")
    for idx, doctor in enumerate(doctors):
        print(f"{idx + 1}. {doctor}")

    doctor_choice = int(input("Select a doctor: ")) - 1
    if doctor_choice < 0 or doctor_choice >= len(doctors):
        print("Invalid selection!")
        return

    selected_doctor = doctors[doctor_choice]

    appointment_date = input("Enter appointment date (YYYY-MM-DD or DD-MM-YYYY or MM/DD/YYYY or DD/MM/YYYY): ")
    parsed_date = parse_date(appointment_date)
    while not parsed_date:
        print("Invalid date format. Please use YYYY-MM-DD, DD-MM-YYYY, MM/DD/YYYY, or DD/MM/YYYY.")
        appointment_date = input("Enter appointment date: ")
        parsed_date = parse_date(appointment_date)

    appointment_time = input("Enter appointment time (HH:MM AM/PM): ")

    today = datetime.today().strftime("%Y-%m-%d")
    if parsed_date < today:
        print("Cannot book an appointment for a past date!")
        return

    # Check if time slot is already booked
    while parsed_date in appointments and appointment_time in appointments[parsed_date]:
        print("This time slot is already booked!")
        appointment_time = input("Please enter another appointment time: ")

    if parsed_date not in appointments:
        appointments[parsed_date] = {}
    appointments[parsed_date][appointment_time] = selected_doctor

    if email not in user_appointments:
        user_appointments[email] = set()
    user_appointments[email].add((parsed_date, selected_doctor))

    appointment_id = f"APPT{len(user_appointments)}"

    user_body = f"""Hello {name},

Your appointment with {selected_doctor} ({suggested_specialty}) has been successfully booked.

Appointment Date: {parsed_date}
Appointment Time: {appointment_time}
Appointment ID: {appointment_id}

Regards,
Hospital Management
"""

    send_email(email, "Appointment Confirmation", user_body)
    print("Appointment booked successfully! Confirmation email sent.")

def reschedule_appointment():
    email = input("Enter your email: ")
    if email not in user_appointments or not user_appointments[email]:
        print("No existing appointments found!")
        return

    print("Your current appointments:")
    appointment_list = list(user_appointments[email])
    for idx, (date, doctor) in enumerate(appointment_list):
        print(f"{idx + 1}. {doctor} on {date}")

    choice = int(input("Select an appointment to reschedule: ")) - 1
    if choice < 0 or choice >= len(appointment_list):
        print("Invalid selection!")
        return

    old_date, doctor = appointment_list[choice]

    # Get the original appointment time from stored data
    old_time = None
    for time, doc in appointments.get(old_date, {}).items():
        if doc == doctor:
            old_time = time
            break

    if old_time is None:
        print("Error: Original appointment time not found!")
        return

    new_date = input("Enter new appointment date (YYYY-MM-DD or DD-MM-YYYY or MM/DD/YYYY or DD/MM/YYYY): ")
    parsed_new_date = parse_date(new_date)

    # Ensure new date is valid and not earlier than the old date
    while not parsed_new_date or parsed_new_date < old_date:
        print("Invalid date. You cannot reschedule to an earlier date!")
        new_date = input("Enter a valid new appointment date: ")
        parsed_new_date = parse_date(new_date)

    while True:
        new_time = input("Enter new appointment time (HH:MM AM/PM): ")

        # *Prevent rescheduling to an earlier time on the same date*
        if parsed_new_date == old_date:
            old_time_obj = datetime.strptime(old_time, "%I:%M %p")
            new_time_obj = datetime.strptime(new_time, "%I:%M %p")

            if new_time_obj < old_time_obj:
                print("You cannot reschedule to an earlier time on the same date! Please enter a valid time.")
                continue  # Ask for time again

        # Ensure the new time slot is available
        if parsed_new_date in appointments and new_time in appointments[parsed_new_date]:
            print("This time slot is already booked! Please enter another appointment time.")
            continue  # Ask for time again

        break  # Exit loop when valid time is entered

    # Remove the old appointment and add the new one
    appointments[old_date].pop(old_time, None)
    appointments.setdefault(parsed_new_date, {})[new_time] = doctor
    user_appointments[email].remove((old_date, doctor))
    user_appointments[email].add((parsed_new_date, doctor))

    print("Appointment rescheduled successfully!")
    # Send email for rescheduling
    reschedule_body = f"""Hello,

Your appointment with {doctor} has been rescheduled.

New Appointment Date: {parsed_new_date}
New Appointment Time: {new_time}

Regards,
Hospital Management
"""
    send_email(email, "Appointment Rescheduled", reschedule_body)
    print("Appointment rescheduled successfully! Confirmation email sent.")

def cancel_appointment():
    email = input("Enter your email: ")
    if email not in user_appointments or not user_appointments[email]:
        print("No existing appointments found!")
        return

    print("Your current appointments:")
    appointment_list = list(user_appointments[email])
    for idx, (date, doctor) in enumerate(appointment_list):
        print(f"{idx + 1}. {doctor} on {date}")

    choice = int(input("Select an appointment to cancel: ")) - 1
    if choice < 0 or choice >= len(appointment_list):
        print("Invalid selection!")
        return

    cancel_date, doctor = appointment_list[choice]
    
    # Remove from appointments
    for time, doc in appointments.get(cancel_date, {}).items():
        if doc == doctor:
            del appointments[cancel_date][time]
            break

    # Remove from user appointments
    user_appointments[email].remove((cancel_date, doctor))

    # Send email confirmation
    cancel_body = f"""Hello,

Your appointment with {doctor} on {cancel_date} has been successfully canceled.

Regards,
Hospital Management
"""
    send_email(email, "Appointment Cancellation", cancel_body)
    print("Appointment canceled successfully! Confirmation email sent.")

def medical_info():
    disease = input("Enter the disease name: ")
    today = datetime.today().strftime("%Y-%m-%d")
    simulated_count = random.randint(100, 5000)
    print(f"As of {today}, approximately {simulated_count} patients are affected by {disease} in India.")

while True:
    choice = input("\nSelect: Book (1), Reschedule (2), Cancel (3), Medical Info (4), Exit (5): ").lower()

    if choice in ["1", "book"]:
        book_appointment()
    elif choice in ["2", "reschedule"]:
        reschedule_appointment()
    elif choice in ["3", "cancel"]:
        cancel_appointment()
    elif choice in ["4", "medical info"]:
        medical_info()
    elif choice in ["5", "exit"]:
        break
    else:
        print("Invalid selection. Try again.")
        
