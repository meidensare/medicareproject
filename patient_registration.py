# MODULE 1 - Patient Registration
import colors
import clinic_data
from staff_login import print_header, access_denied

def show_patient_menu():
    print_header("MediCare Plus - Patient Registration")
    print("1. Register New Patient")
    print("2. View Patient Profile")
    print("3. Search Patients")
    print("4. Update Patient Status")
    print("5. Return to Main Menu")
    print("-" * 50)


def patient_menu(user):
    name, role = user

    while True:
        show_patient_menu()
        choice = input("Select an option: ").strip()

        match choice:
            case "1":
                register_patient()
            case "2":
                view_patient_profile()
            case "3":
                search_patients()
            case "4":
                update_patient_status(role)
            case "5":
                return
            case _:
                print(f"{colors.RED}✖ Invalid option. Choose 1 to 5.{colors.BLANK}")


def ask_name(question):
    while True:
        text = input(question).strip()
        if text.replace(" ", "").replace(".", "").isalpha():
            return text.title()
        print(f"{colors.RED}✖ Use letters and spaces only.{colors.BLANK}")


def ask_birthdate():
    while True:
        text = input("Enter birthdate (YYYY-MM-DD): ").strip()
        parts = text.split("-")
        if len(parts) == 3 and len(parts[0]) == 4 and len(parts[1]) == 2 and len(parts[2]) == 2:
            try:
                month = int(parts[1])
                day = int(parts[2])
                int(parts[0])
                if 1 <= month <= 12 and 1 <= day <= 31:
                    return text
            except ValueError:
                pass
        print(f"{colors.RED}✖ Invalid date. Use YYYY-MM-DD, e.g. 1990-07-04.{colors.BLANK}")


def ask_mobile():
    while True:
        text = input("Enter mobile number: ").strip()
        if len(text) == 11 and text.isdigit() and text[0:2] == "09":
            return text
        print(f"{colors.RED}✖ Enter 11 digits starting with 09.{colors.BLANK}")


def ask_insurance():
    while True:
        text = input("Insurance type (HMO/PhilHealth/SelfPay): ").strip().lower()
        match text:
            case "hmo":
                return "HMO"
            case "philhealth":
                return "PhilHealth"
            case "selfpay" | "self-pay":
                return "Self-Pay"
            case _:
                print(f"{colors.RED}✖ Choose HMO, PhilHealth, or SelfPay.{colors.BLANK}")


def ask_allergies():
    # Saved as a set
    text = input("Enter known allergies (comma-separated, or 'none'): ").strip()
    if text.lower() == "none" or text == "":
        return set()
    allergies = set()
    for item in text.split(","):
        if item.strip() != "":
            allergies.add(item.strip().title())
    return allergies


def show_allergies(allergy_set):
    if len(allergy_set) == 0:
        return "None"
    return ", ".join(sorted(allergy_set))


def find_duplicate(name, birthdate):
    for patient_id, patient in clinic_data.patients.items():
        if patient["name"].lower() == name.lower() and patient["birthdate"] == birthdate:
            return patient_id
    return ""


def get_patient_id():
    patient_id = input("Enter Patient ID: ").strip().upper()
    if patient_id not in clinic_data.patients:
        print(f"{colors.RED}✖ Patient ID '{patient_id}' not found.{colors.BLANK}")
        return ""
    return patient_id


def register_patient():
    name = ask_name("Enter full name: ")
    birthdate = ask_birthdate()

    duplicate_id = find_duplicate(name, birthdate)
    if duplicate_id != "":
        print(f"\n{colors.YELLOW}⚠ Possible duplicate: {duplicate_id} has the same name and birthdate.{colors.BLANK}")
        answer = input("Create a new record anyway? (y/n): ").strip().lower()
        if answer != "y":
            print(f"Registration cancelled. Please use {duplicate_id} instead.")
            return

    mobile = ask_mobile()
    insurance = ask_insurance()
    allergies = ask_allergies()

    patient_id = clinic_data.new_patient_id()
    clinic_data.patients[patient_id] = {
        "name": name,
        "birthdate": birthdate,
        "mobile": mobile,
        "insurance": insurance,
        "allergies": allergies,
        "status": "Active",
    }
    clinic_data.visits[patient_id] = []

    print(f"\n{colors.GREEN}✔ Patient registered!{colors.BLANK}")
    if len(allergies) == 0:
        print(f"  {patient_id} | {name} | Allergies: None")
    else:
        print(f"  {patient_id} | {name} | Allergies: {allergies}")


def view_patient_profile():
    patient_id = get_patient_id()
    if patient_id == "":
        return

    patient = clinic_data.patients[patient_id]
    print_header("Patient Profile")
    print(f"Patient ID : {patient_id}")
    print(f"Status     : {patient['status']}")
    print(f"Name       : {patient['name']}")
    print(f"Birthdate  : {patient['birthdate']}")
    print(f"Mobile     : {patient['mobile']}")
    print(f"Insurance  : {patient['insurance']}")
    print(f"Allergies  : {show_allergies(patient['allergies'])}")
    if patient_id in clinic_data.visits:
        print(f"Visits     : {len(clinic_data.visits[patient_id])}")
    if patient["status"] == "Deceased":
        print(f"{colors.YELLOW}⚠ Note: This record is READ-ONLY.{colors.BLANK}")
    print("-" * 50)


def search_patients():
    if len(clinic_data.patients) == 0:
        print(f"{colors.YELLOW}⚠ No patients registered yet.{colors.BLANK}")
        return

    keyword = input("Search by ID, name, or mobile: ").strip().lower()
    results = []
    for patient_id, patient in clinic_data.patients.items():
        if keyword == patient_id.lower() or keyword in patient["name"].lower() or keyword == patient["mobile"]:
            results.append((patient_id, patient["name"], patient["mobile"], patient["status"]))

    if len(results) == 0:
        print(f"{colors.YELLOW}⚠ No patients matched '{keyword}'.{colors.BLANK}")
        return

    print(f"\n{len(results)} match(es) found:")
    for patient_id, name, mobile, status in results:
        print(f"  {patient_id} | {name} | {mobile} | {status}")


def update_patient_status(role):
    patient_id = get_patient_id()
    if patient_id == "":
        return

    patient = clinic_data.patients[patient_id]
    if patient["status"] == "Deceased":
        print(f"{colors.YELLOW}⚠ This record is Deceased and read-only.{colors.BLANK}")
        return

    new_status = input("New status (Active/Inactive/Deceased): ").strip().title()
    if new_status == "Deceased" and role != "PHYSICIAN":
        access_denied("Marking a patient Deceased")
    elif new_status in ("Active", "Inactive", "Deceased"):
        patient["status"] = new_status
        print(f"{colors.GREEN}✔ {patient_id} status updated to {new_status}.{colors.BLANK}")
    else:
        print(f"{colors.RED}✖ Invalid status.{colors.BLANK}")
