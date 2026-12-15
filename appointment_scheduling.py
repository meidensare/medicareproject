# MODULE 2 - Appointment Scheduling

import colors
import clinic_data
from staff_login import print_header
from patient_registration import get_patient_id


def show_appointment_menu():
    print_header("MediCare Plus - Appointment Scheduling")
    print("1. Book Appointment")
    print("2. View Today's Full Schedule (Walk-ins + Booked)")
    print("3. Reschedule Appointment")
    print("4. Update Appointment Status")
    print("5. Walk-In Queue")
    print("6. Return to Main Menu")
    print("-" * 50)


def appointments_menu(user):
    while True:
        show_appointment_menu()
        choice = input("Select an option: ").strip()

        match choice:
            case "1":
                book_appointment()
            case "2":
                view_full_schedule()
            case "3":
                reschedule_appointment()
            case "4":
                update_appointment_status()
            case "5":
                walk_in_queue_menu()
            case "6":
                print("\nReturning to Main Menu...")
                return
            case _:
                print(f"{colors.RED}✖ Invalid option. Please choose between 1 and 6.{colors.BLANK}")


def ask_doctor():
    print("Doctors: " + ", ".join(clinic_data.doctors))
    text = input("Enter Doctor Name: ").strip().lower()
    for doctor in clinic_data.doctors:
        if text != "" and text in doctor.lower():
            return doctor
    print(f"{colors.RED}✖ Doctor not found in this clinic schedule.{colors.BLANK}")
    return ""


def normalize_time(raw_time):
    # 10:00AM, 10:00 am and 10:00 AM all become "10:00 AM"
    cleaned = raw_time.strip().upper().replace(" ", "")
    if cleaned[-2:] == "AM" or cleaned[-2:] == "PM":
        cleaned = cleaned[:-2] + " " + cleaned[-2:]
    return cleaned


def parse_time_to_minutes(formatted_time):
    # "10:30 AM" becomes 630 minutes. Returns -1 if the time is invalid.
    parts = formatted_time.split()
    if len(parts) != 2 or parts[0].count(":") != 1:
        return -1
    hour_str, min_str = parts[0].split(":")
    period = parts[1]
    if not (hour_str.isdigit() and min_str.isdigit() and period in ("AM", "PM")):
        return -1

    hour = int(hour_str)
    minute = int(min_str)
    if not (1 <= hour <= 12 and 0 <= minute <= 59):
        return -1

    if hour == 12:
        hour = 0
    if period == "PM":
        hour = hour + 12

    return hour * 60 + minute


def format_minutes_to_time(total_minutes):
    total_minutes = total_minutes % (24 * 60)
    hour24 = total_minutes // 60
    minute = total_minutes % 60
    if hour24 < 12:
        period = "AM"
    else:
        period = "PM"
    hour12 = hour24 % 12
    if hour12 == 0:
        hour12 = 12
    return f"{hour12}:{minute:02d} {period}"


def slot_taken(doctor, date, time, ignore_appointment={}):
    # Same doctor, date and time = taken (skips the appointment being moved)
    target_time = normalize_time(time)
    for appointment in clinic_data.appointments[doctor]:
        if appointment == ignore_appointment:
            continue
        if appointment["date"] == date and normalize_time(appointment["time"]) == target_time:
            if appointment["status"] in ("Scheduled", "Checked-In"):
                return True
    return False


def find_next_free_slot(doctor, date, time, step_minutes=30, max_steps=48):
    start_mins = parse_time_to_minutes(normalize_time(time))
    if start_mins == -1:
        return ""

    for step in range(1, max_steps + 1):
        candidate = format_minutes_to_time(start_mins + step * step_minutes)
        if not slot_taken(doctor, date, candidate):
            return candidate
    return ""


def patient_name(patient_id):
    if patient_id in clinic_data.patients:
        return clinic_data.patients[patient_id]["name"]
    return "Unknown"


def patient_appointments(patient_id):
    results = []
    for doctor, schedule in clinic_data.appointments.items():
        for appointment in schedule:
            if appointment["patient_id"] == patient_id:
                results.append((doctor, appointment))
    return results


def get_new_appointment_status(current_status):
    new_status = input("New status (Checked-In/Completed/No-Show/Cancelled): ").strip().title()

    match new_status:
        case "Checked-In":
            if current_status == "Scheduled":
                print(f"{colors.GREEN}✔ Status updated to Checked-In.{colors.BLANK}")
                return new_status
        case "Completed":
            if current_status == "Checked-In":
                print(f"{colors.GREEN}✔ Status updated to Completed.{colors.BLANK}")
                return new_status
        case "No-Show" | "Cancelled":
            if current_status == "Scheduled":
                print(f"{colors.GREEN}✔ Status updated to {new_status}.{colors.BLANK}")
                return new_status
        case _:
            print(f"{colors.RED}✖ Invalid status.{colors.BLANK}")
            return current_status

    print(f"{colors.RED}✖ Cannot change status from {current_status} to {new_status}.{colors.BLANK}")
    return current_status


def book_appointment():
    if len(clinic_data.patients) == 0:
        print(f"{colors.YELLOW}⚠ No patient registered yet. Register a patient first.{colors.BLANK}")
        return

    patient_id = get_patient_id()
    if patient_id == "":
        return

    status = clinic_data.patients[patient_id]["status"]
    if status != "Active":
        print(f"{colors.RED}✖ Only Active patients can be booked. {patient_id} is {status}.{colors.BLANK}")
        return

    doctor = ask_doctor()
    if doctor == "":
        return

    department = input(f"Enter Department (Enter for {clinic_data.doctors[doctor]}): ").strip().title()
    if department == "":
        department = clinic_data.doctors[doctor]

    date = input("Enter Date (YYYY-MM-DD): ").strip()
    time = normalize_time(input("Enter Time (e.g. 10:00 AM): "))

    if parse_time_to_minutes(time) == -1:
        print(f"{colors.RED}✖ Invalid time format. Use something like 10:00 AM.{colors.BLANK}")
        return

    chosen_time = time
    if slot_taken(doctor, date, chosen_time):
        print(f"\n{colors.RED}✖ ERROR: {doctor} already has an appointment at this time.{colors.BLANK}")
        next_slot = find_next_free_slot(doctor, date, chosen_time)
        if next_slot == "":
            print(f"{colors.RED}✖ No free 30-minute slots found for {date}.{colors.BLANK}")
            return

        answer = input(f"Suggested next available slot: {next_slot}. Book this instead? (y/n): ").strip().lower()
        if answer != "y":
            print(f"{colors.RED}✖ Booking rejected. Choose a different date or time.{colors.BLANK}")
            return
        chosen_time = next_slot

    clinic_data.appointments[doctor].append({
        "patient_id": patient_id,
        "date": date,
        "time": chosen_time,
        "department": department,
        "status": "Scheduled",
    })
    print(f"\n{colors.GREEN}✔ Appointment booked!{colors.BLANK}")
    print(f"  {patient_id} with {doctor} ({department}) on {date} at {chosen_time}")


def view_full_schedule():
    date = input("Enter Date (YYYY-MM-DD): ").strip()
    print_header(f"Full Schedule - {date}")

    for doctor in clinic_data.doctors:
        print(f"\nDoctor: {doctor} ({clinic_data.doctors[doctor]})")
        day_appts = [appt for appt in clinic_data.appointments[doctor] if appt["date"] == date]
        if len(day_appts) == 0:
            print(f"  {colors.YELLOW}⚠ No booked appointments for this date.{colors.BLANK}")
        else:
            for idx, appt in enumerate(day_appts):
                pid = appt["patient_id"]
                print(f"  {idx + 1}. {appt['time']} | {pid} - {patient_name(pid)} | {appt['department']} | {appt['status']}")

    print("-" * 50)
    print("WALK-IN QUEUE")
    day_walk_ins = [entry for entry in clinic_data.walk_in_queue if entry["date"] == date]
    if len(day_walk_ins) == 0:
        print(f"  {colors.YELLOW}⚠ No walk-in patients in queue for {date}.{colors.BLANK}")
    else:
        for pos, entry in enumerate(day_walk_ins):
            pid = entry["patient_id"]
            print(f"  {pos + 1}. {pid} - {patient_name(pid)} | {entry['department']} | {entry['status']}")
    print("-" * 50)


def reschedule_appointment():
    patient_id = get_patient_id()
    if patient_id == "":
        return

    results = patient_appointments(patient_id)
    if len(results) == 0:
        print(f"{colors.YELLOW}⚠ No appointment booked yet.{colors.BLANK}")
        return

    for number, (doctor, appointment) in enumerate(results):
        print(f"  {number + 1}. {appointment['date']} {appointment['time']} | {doctor} | {appointment['status']}")

    try:
        number = int(input("Appointment number to reschedule: ").strip())
        if number < 1:
            raise IndexError("Appointment number must be 1 or more.")
        doctor, appointment = results[number - 1]
    except (ValueError, IndexError):
        print(f"{colors.RED}✖ Invalid appointment number.{colors.BLANK}")
        return

    if appointment["status"] not in ("Scheduled", "Checked-In"):
        print(f"{colors.RED}✖ Cannot reschedule an appointment with status '{appointment['status']}'.{colors.BLANK}")
        return

    new_date = input("Enter New Date (YYYY-MM-DD): ").strip()
    new_time = normalize_time(input("Enter New Time (e.g. 11:00 AM): "))

    if parse_time_to_minutes(new_time) == -1:
        print(f"{colors.RED}✖ Invalid time format. Use something like 11:00 AM.{colors.BLANK}")
        return

    # Re-validation against double-booking (ignoring the appointment being moved)
    if slot_taken(doctor, new_date, new_time, ignore_appointment=appointment):
        print(f"\n{colors.RED}✖ ERROR: {doctor} already has an appointment at {new_date} {new_time}.{colors.BLANK}")
        next_slot = find_next_free_slot(doctor, new_date, new_time)
        if next_slot != "":
            answer = input(f"Suggested next available slot: {next_slot}. Move to this slot instead? (y/n): ").strip().lower()
            if answer == "y":
                new_time = next_slot
            else:
                print(f"{colors.RED}✖ Reschedule rejected. Appointment remains at {appointment['date']} {appointment['time']}.{colors.BLANK}")
                return
        else:
            print(f"{colors.RED}✖ Reschedule rejected. No free slot available.{colors.BLANK}")
            return

    appointment["date"] = new_date
    appointment["time"] = new_time
    appointment["status"] = "Scheduled"
    print(f"\n{colors.GREEN}✔ Appointment rescheduled to {new_date} at {new_time} with {doctor}.{colors.BLANK}")


def update_appointment_status():
    patient_id = get_patient_id()
    if patient_id == "":
        return

    results = patient_appointments(patient_id)
    if len(results) == 0:
        print(f"{colors.YELLOW}⚠ No appointment booked yet.{colors.BLANK}")
        return

    for number, (doctor, appointment) in enumerate(results):
        print(f"  {number + 1}. {appointment['date']} {appointment['time']} | {doctor} | {appointment['status']}")

    try:
        number = int(input("Appointment number: ").strip())
        if number < 1:
            raise IndexError("Appointment number must be 1 or more.")
        doctor, appointment = results[number - 1]
    except (ValueError, IndexError):
        print(f"{colors.RED}✖ Invalid appointment number.{colors.BLANK}")
        return

    print(f"Current status: {appointment['status']}")
    appointment["status"] = get_new_appointment_status(appointment["status"])


def add_walk_in():
    if len(clinic_data.patients) == 0:
        print(f"{colors.YELLOW}⚠ No patient registered yet. Register a patient first.{colors.BLANK}")
        return

    patient_id = get_patient_id()
    if patient_id == "":
        return

    status = clinic_data.patients[patient_id]["status"]
    if status != "Active":
        print(f"{colors.RED}✖ Only Active patients can join the walk-in queue. {patient_id} is {status}.{colors.BLANK}")
        return

    date = input("Enter Date (YYYY-MM-DD): ").strip()
    department = input("Enter Department (e.g. General Medicine): ").strip().title()
    if department == "":
        department = "General Medicine"

    clinic_data.walk_in_queue.append({
        "patient_id": patient_id,
        "date": date,
        "department": department,
        "status": "Waiting",
    })
    print(f"\n{colors.GREEN}✔ {patient_id} added to walk-in queue ({department}) on {date}.{colors.BLANK}")


def call_next_walk_in():
    if len(clinic_data.walk_in_queue) == 0:
        print(f"{colors.YELLOW}⚠ Walk-in queue is currently empty.{colors.BLANK}")
        return

    # FIFO: first come, first served
    next_patient = clinic_data.walk_in_queue.pop(0)
    pid = next_patient["patient_id"]
    print(f"\n{colors.GREEN}✔ Calling next walk-in patient: {pid} - {patient_name(pid)} ({next_patient['department']}){colors.BLANK}")


def view_walk_in_queue():
    if len(clinic_data.walk_in_queue) == 0:
        print(f"{colors.YELLOW}⚠ Walk-in queue is empty.{colors.BLANK}")
        return

    print_header("Current Walk-In Queue")
    for idx, entry in enumerate(clinic_data.walk_in_queue):
        pid = entry["patient_id"]
        print(f"  {idx + 1}. {entry['date']} | {pid} - {patient_name(pid)} | {entry['department']}")
    print("-" * 50)


def walk_in_queue_menu():
    while True:
        print_header("Walk-In Queue")
        print("1. Add Walk-In Patient")
        print("2. Call Next Patient (FIFO)")
        print("3. View Current Queue")
        print("4. Return to Appointment Menu")
        print("-" * 50)

        choice = input("Select an option: ").strip()
        match choice:
            case "1":
                add_walk_in()
            case "2":
                call_next_walk_in()
            case "3":
                view_walk_in_queue()
            case "4":
                return
            case _:
                print(f"{colors.RED}✖ Invalid option. Choose 1 to 4.{colors.BLANK}")

