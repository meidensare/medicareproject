# MediCare Plus - Milestone 2 (Final)
# By: Yohan Diaz and Meiden Sare
import colors
import staff_login
import patient_registration
import appointment_scheduling
import medical_records
import billing
import reports


def show_main_menu(user):
    name, role = user
    staff_login.print_header("MAIN MENU")
    print(f"Logged in as: {name} ({colors.PURPLE}{role}{colors.BLANK})")
    print("-" * 50)
    print("1. Patient Registration")
    print("2. Appointment Scheduling")
    print("3. Medical Records & Diagnosis (Physician only)")
    print("4. Billing, Insurance & Payment")
    print("5. Reports & Compliance")
    print("6. Log Out")
    print("-" * 50)


def main_menu(user):
    while True:
        show_main_menu(user)
        choice = input("Select an option: ").strip()

        match choice:
            case "1":
                patient_registration.patient_menu(user)
            case "2":
                appointment_scheduling.appointments_menu(user)
            case "3":
                medical_records.records_menu(user)
            case "4":
                billing.billing_menu(user)
            case "5":
                reports.reports_menu(user)
            case "6":
                print(f"{colors.GREEN}✔ {user[0]} logged out.{colors.BLANK}")
                return
            case _:
                print(f"{colors.RED}✖ Invalid option. Choose 1 to 6.{colors.BLANK}")


def main():
    reports.load_all_data()
    someone_logged_in = False

    while True:
        user = staff_login.staff_login()
        if user[1] == "LOCKED":
            break
        someone_logged_in = True
        main_menu(user)
        again = input("\nLog in as another staff member? (y/n): ").strip().lower()
        if again != "y":
            break

    # Only save if someone actually used the system
    if someone_logged_in:
        reports.save_all_data()
    print("\nThank you for using MediCare Plus!")


main()
