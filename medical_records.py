# MODULE 3 - Medical Records & Diagnosis (Physician only)
import colors
import clinic_data
from staff_login import print_header, access_denied
from patient_registration import get_patient_id, show_allergies

# Medicines blocked for each allergy
allergy_conflicts = {
    "Penicillin": {"penicillin", "amoxicillin", "ampicillin", "co-amoxiclav"},
    "Sulfa": {"cotrimoxazole", "sulfamethoxazole"},
    "Aspirin": {"aspirin", "ibuprofen", "mefenamic"},
    "Shellfish": {"iodine contrast"},
}


def show_records_menu(name, role):
    print_header("MediCare Plus - Medical Records")
    print(f"Logged in as: {name} - Role: {colors.PURPLE}{role}{colors.BLANK}")
    print("-" * 50)
    print("1. Add Visit Record")
    print("2. View Patient History (with Vitals Trend)")
    print("3. Edit Diagnosis / Prescription")
    print("4. Add Referral")
    print("5. View Referrals")
    print("6. Return to Main Menu")
    print("-" * 50)


def records_menu(user):
    name, role = user

    if role != "PHYSICIAN":
        access_denied("Diagnosis entry")
        return

    today = ask_today()

    while True:
        show_records_menu(name, role)
        choice = input("Select an option: ").strip()

        match choice:
            case "1":
                add_visit(name, today)
            case "2":
                view_history()
            case "3":
                edit_visit(name, today)
            case "4":
                add_referral(name, today)
            case "5":
                view_referrals()
            case "6":
                return
            case _:
                print(f"{colors.RED}✖ Invalid option. Choose 1 to 6.{colors.BLANK}")


def ask_today():
    while True:
        text = input("Today's date (YYYY-MM-DD): ").strip()
        parts = text.split("-")
        if len(parts) == 3 and len(text) == 10 and text.replace("-", "").isdigit():
            return text
        print(f"{colors.RED}✖ Use YYYY-MM-DD, e.g. 2026-12-03.{colors.BLANK}")


def get_department(physician):
    if physician in clinic_data.doctors:
        return clinic_data.doctors[physician]
    return "General Medicine"


def get_history(patient_id):
    if patient_id in clinic_data.visits:
        return clinic_data.visits[patient_id]
    return []


def write_audit(today, physician, patient_id, action, details):
    clinic_data.audit_log.append((today, physician, patient_id, action, details))


def find_allergy_conflict(patient_id, medication):
    # Allergy check
    med = medication.lower()
    for allergy in clinic_data.patients[patient_id]["allergies"]:
        if allergy.lower() in med:
            return allergy
        if allergy in allergy_conflicts:
            for drug in allergy_conflicts[allergy]:
                if drug in med:
                    return allergy
    return ""


def ask_safe_medication(patient_id):
    medication = input("Enter prescribed medication: ").strip()
    while True:
        allergy = find_allergy_conflict(patient_id, medication)
        if allergy == "":
            return medication
        print(f"\n{colors.RED}✖ ALLERGY ALERT: Patient has a recorded {allergy} allergy.{colors.BLANK}")
        print(f"{colors.RED}  {medication} conflicts with it. Prescription blocked.{colors.BLANK}")
        medication = input("Enter an alternative medication (or 'cancel'): ").strip()
        if medication.lower() == "cancel":
            return ""


def ask_number(question):
    while True:
        try:
            value = float(input(question).strip())
            if value <= 0:
                raise ValueError("Value must be more than 0.")
            return value
        except ValueError:
            print(f"{colors.RED}✖ Enter a positive number.{colors.BLANK}")


def ask_blood_pressure():
    while True:
        text = input("Blood pressure (e.g. 120/80): ").strip()
        try:
            top, bottom = text.split("/")
            if int(top) > 0 and int(bottom) > 0:
                return text
        except ValueError:
            pass
        print(f"{colors.RED}✖ Use the format 120/80.{colors.BLANK}")


def can_be_treated(patient_id):
    if clinic_data.patients[patient_id]["status"] == "Deceased":
        print(f"{colors.YELLOW}⚠ This record is Deceased and read-only.{colors.BLANK}")
        return False
    return True


def add_visit(physician, today):
    patient_id = get_patient_id()
    if patient_id == "" or not can_be_treated(patient_id):
        return

    print(f"Allergies on file: {show_allergies(clinic_data.patients[patient_id]['allergies'])}")
    diagnosis = input("Enter diagnosis: ").strip().title()
    if diagnosis == "":
        print(f"{colors.RED}✖ Diagnosis cannot be empty.{colors.BLANK}")
        return

    medication = ask_safe_medication(patient_id)
    if medication == "":
        print("Visit cancelled. Nothing was saved.")
        return

    print("Vitals:")
    blood_pressure = ask_blood_pressure()
    temperature = ask_number("Temperature (C): ")
    weight = ask_number("Weight (kg): ")
    notes = input("Physician notes: ").strip()

    visit = {
        "date": today,
        "doctor": physician,
        "department": get_department(physician),
        "diagnosis": diagnosis,
        "medication": medication,
        "vitals": {"bp": blood_pressure, "temp": temperature, "weight": weight},
        "notes": notes,
    }
    if patient_id not in clinic_data.visits:
        clinic_data.visits[patient_id] = []
    clinic_data.visits[patient_id].append(visit)
    write_audit(today, physician, patient_id, "ADD VISIT", f"Diagnosis: {diagnosis}; Rx: {medication}")

    print(f"\n{colors.GREEN}✔ Visit record added for {patient_id} ({visit['date']}).{colors.BLANK}")


def view_history():
    patient_id = get_patient_id()
    if patient_id == "":
        return

    history = get_history(patient_id)
    patient = clinic_data.patients[patient_id]
    print_header(f"History - {patient_id} {patient['name']}")
    print(f"Allergies: {show_allergies(patient['allergies'])}")

    if len(history) == 0:
        print(f"{colors.YELLOW}⚠ No visits recorded yet.{colors.BLANK}")
        return

    for number, visit in enumerate(history):
        print("-" * 50)
        print(f"Visit {number + 1} | {visit['date']} | {visit['doctor']} ({visit['department']})")
        print(f"  Diagnosis  : {visit['diagnosis']}")
        print(f"  Medication : {visit['medication']}")
        print(f"  Notes      : {visit['notes']}")

    # Vitals trend
    print("-" * 50)
    print("VITALS TREND")
    print(f"{'Visit':<7}{'Date':<12}{'BP':<10}{'Temp (C)':<10}{'Weight (kg)'}")
    for number, visit in enumerate(history):
        vitals = visit["vitals"]
        print(f"{number + 1:<7}{visit['date']:<12}{vitals['bp']:<10}{vitals['temp']:<10}{vitals['weight']}")

    if len(history) > 1:
        change = history[-1]["vitals"]["weight"] - history[0]["vitals"]["weight"]
        print(f"Weight change since first visit: {change:.1f} kg")
    print("-" * 50)


def edit_visit(physician, today):
    patient_id = get_patient_id()
    if patient_id == "" or not can_be_treated(patient_id):
        return

    history = get_history(patient_id)
    if len(history) == 0:
        print(f"{colors.YELLOW}⚠ No visits to edit.{colors.BLANK}")
        return

    for number, visit in enumerate(history):
        print(f"  {number + 1}. {visit['date']} | {visit['diagnosis']} | {visit['medication']}")

    try:
        number = int(input("Visit number to edit: ").strip())
        if number < 1:
            raise IndexError("Visit number must be 1 or more.")
        visit = history[number - 1]
    except (ValueError, IndexError):
        print(f"{colors.RED}✖ Invalid visit number.{colors.BLANK}")
        return

    new_diagnosis = input(f"New diagnosis (Enter to keep '{visit['diagnosis']}'): ").strip().title()
    if new_diagnosis != "" and new_diagnosis != visit["diagnosis"]:
        write_audit(today, physician, patient_id, "EDIT DIAGNOSIS", f"{visit['diagnosis']} changed to {new_diagnosis}")
        visit["diagnosis"] = new_diagnosis

    answer = input("Change the prescription? (y/n): ").strip().lower()
    if answer == "y":
        new_medication = ask_safe_medication(patient_id)
        if new_medication != "":
            write_audit(today, physician, patient_id, "EDIT PRESCRIPTION", f"{visit['medication']} changed to {new_medication}")
            visit["medication"] = new_medication

    print(f"{colors.GREEN}✔ Visit record updated.{colors.BLANK}")


def add_referral(physician, today):
    patient_id = get_patient_id()
    if patient_id == "" or not can_be_treated(patient_id):
        return

    from_department = get_department(physician)
    print("Departments: " + ", ".join(sorted(set(clinic_data.doctors.values()) | {"Pediatrics", "Orthopedics", "Dermatology"})))
    to_department = input("Refer to department: ").strip().title()
    if to_department == "" or to_department == from_department:
        print(f"{colors.RED}✖ Choose a different department from {from_department}.{colors.BLANK}")
        return
    reason = input("Reason for referral: ").strip()

    clinic_data.referrals.append({
        "patient_id": patient_id,
        "from": from_department,
        "to": to_department,
        "reason": reason,
        "by": physician,
        "date": today,
        "status": "Pending",
    })
    print(f"{colors.GREEN}✔ Referral saved: {patient_id} from {from_department} to {to_department}.{colors.BLANK}")


def view_referrals():
    if len(clinic_data.referrals) == 0:
        print(f"{colors.YELLOW}⚠ No referrals yet.{colors.BLANK}")
        return
    print_header("Referrals")
    for ref in clinic_data.referrals:
        print(f"{ref['date']} | {ref['patient_id']} | from {ref['from']} to {ref['to']} | {ref['status']}")
        print(f"   Reason: {ref['reason']} (by {ref['by']})")
