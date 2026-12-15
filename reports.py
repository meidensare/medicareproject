# MODULE 5 - Reports, Compliance & Persistence

import colors
import clinic_data
import billing
from staff_login import print_header, access_denied


# One .txt file per kind of data, one record per line, fields split by "|"
PATIENT_FILE = "patient_data.txt"
VISIT_FILE = "visit_data.txt"
APPOINTMENT_FILE = "appointment_data.txt"
WALK_IN_FILE = "walk_in_data.txt"
REFERRAL_FILE = "referral_data.txt"
BILL_FILE = "bill_data.txt"
AUDIT_FILE = "audit_log.txt"


def show_reports_menu(user):
    name, role = user
    print_header("MediCare Plus - Reports & Compliance")
    print(f"Logged in as: {name} - Role: {colors.PURPLE}{role}{colors.BLANK}")
    print("-" * 50)
    print("1. Diagnosis Frequency by Department")
    print("2. Outstanding Balances (Highest First)")
    print("3. No-Show Rate per Doctor")
    print("4. Clinic Operations Summary")
    print("5. Billing & Revenue Compliance Report")
    print("6. View Clinical Audit Log (Physician only)")
    print("7. Export Full Compliance Report (.txt)")
    print("8. Save All Data Now")
    print("9. Return to Main Menu")
    print("-" * 50)


def reports_menu(user):
    name, role = user

    while True:
        show_reports_menu(user)
        choice = input("Select an option: ").strip()

        match choice:
            case "1":
                diagnosis_frequency_report()
            case "2":
                outstanding_balances_report()
            case "3":
                no_show_report()
            case "4":
                print()
                print("\n".join(build_operations_lines()))
            case "5":
                print()
                print("\n".join(build_billing_lines()))
            case "6":
                view_audit_log(role)
            case "7":
                export_compliance_report(user)
            case "8":
                save_all_data(True)
            case "9":
                print("\nReturning to Main Menu...")
                return
            case _:
                print(f"{colors.RED}✖ Invalid option. Choose 1 to 9.{colors.BLANK}")


def format_line(label, value):
    return f"{label:<32}{value:>18}"


def count_where(items, key, value):
    # How many dictionaries in the list have this value
    total = 0
    for item in items:
        if item[key] == value:
            total = total + 1
    return total


# ---------- Required reports ----------

def diagnosis_frequency_report():
    print_header("Diagnosis Frequency by Department")

    # A set keeps each department once
    departments = set()
    for patient_visits in clinic_data.visits.values():
        for visit in patient_visits:
            departments.add(visit["department"])

    if len(departments) == 0:
        print(f"{colors.YELLOW}⚠ No patients have been seen yet. Nothing to report.{colors.BLANK}")
        return

    for department in sorted(departments):
        print(f"\n{department}")
        counts = {}
        for patient_visits in clinic_data.visits.values():
            for visit in patient_visits:
                if visit["department"] == department:
                    diagnosis = visit["diagnosis"]
                    if diagnosis in counts:
                        counts[diagnosis] = counts[diagnosis] + 1
                    else:
                        counts[diagnosis] = 1
        for diagnosis, count in counts.items():
            print(f"  {diagnosis:<30}{count:>3} case(s)")
    print("-" * 50)


def outstanding_balances_report():
    print_header("Outstanding Balances")

    # (balance, patient ID) tuples, so sorting puts the biggest balance first
    balances = []
    for patient_id, bill in clinic_data.bills.items():
        if bill["balance_due"] > 0:
            balances.append((bill["balance_due"], patient_id))

    if len(balances) == 0:
        print(f"{colors.GREEN}✔ No outstanding balances. All bills are settled.{colors.BLANK}")
        return

    balances.sort(reverse=True)
    for balance, patient_id in balances:
        name = clinic_data.patients[patient_id]["name"]
        print(f"  {patient_id} | {name:<20} PHP {balance:>10,.2f}")
    print("-" * 50)


def no_show_report():
    print_header("No-Show Rate per Doctor")
    for doctor, schedule in clinic_data.appointments.items():
        total = len(schedule)
        no_shows = count_where(schedule, "status", "No-Show")
        if total == 0:
            print(f"  {doctor:<20} No appointments yet")
        else:
            rate = no_shows / total * 100
            print(f"  {doctor:<20} {no_shows} of {total} appointment(s) = {rate:.1f}% no-show")
    print("-" * 50)


def view_audit_log(role):
    # Only a Physician can read the audit trail
    if role != "PHYSICIAN":
        access_denied("Viewing the audit log")
        return

    print_header("Clinical Audit Log")
    if len(clinic_data.audit_log) == 0:
        print(f"{colors.YELLOW}⚠ No audit entries recorded yet.{colors.BLANK}")
        return

    for idx, entry in enumerate(clinic_data.audit_log):
        date, physician, patient_id, action, details = entry
        print(f"{idx + 1}. [{date}] {physician} | {patient_id} | {action}")
        print(f"   Details: {details}")
    print("-" * 50)


# ---------- Summary reports ----------

def build_operations_lines():
    patients = clinic_data.patients.values()
    all_appointments = []
    for schedule in clinic_data.appointments.values():
        all_appointments = all_appointments + schedule

    total_visits = 0
    for patient_visits in clinic_data.visits.values():
        total_visits = total_visits + len(patient_visits)

    lines = [
        "=" * 50,
        f"{'CLINIC OPERATIONS SUMMARY':^50}",
        "=" * 50,
        format_line("Registered Patients", str(len(clinic_data.patients))),
        format_line("  Active", str(count_where(patients, "status", "Active"))),
        format_line("  Inactive", str(count_where(patients, "status", "Inactive"))),
        format_line("  Deceased (Read-Only)", str(count_where(patients, "status", "Deceased"))),
        "-" * 50,
        format_line("Total Appointments", str(len(all_appointments))),
        format_line("  Scheduled", str(count_where(all_appointments, "status", "Scheduled"))),
        format_line("  Completed", str(count_where(all_appointments, "status", "Completed"))),
        format_line("Current Walk-In Queue", str(len(clinic_data.walk_in_queue))),
        "-" * 50,
        format_line("Recorded Clinical Visits", str(total_visits)),
        format_line("Total Referrals (Pending)", f"{len(clinic_data.referrals)} ({count_where(clinic_data.referrals, 'status', 'Pending')})"),
        "=" * 50,
    ]
    return lines


def build_billing_lines():
    totals = {"subtotal": 0.0, "coverage_amount": 0.0, "amount_due": 0.0, "amount_paid": 0.0, "balance_due": 0.0, "refund": 0.0}
    for bill in clinic_data.bills.values():
        for key in totals:
            totals[key] = totals[key] + bill[key]

    bills = clinic_data.bills.values()
    lines = [
        "=" * 50,
        f"{'BILLING & REVENUE COMPLIANCE':^50}",
        "=" * 50,
        format_line("Total Bills Generated", str(len(clinic_data.bills))),
        format_line("  Paid / Partial / Unpaid", f"{count_where(bills, 'status', 'Paid')} / {count_where(bills, 'status', 'Partial')} / {count_where(bills, 'status', 'Unpaid')}"),
        "-" * 50,
        format_line("Gross Charges Billed", f"PHP {totals['subtotal']:,.2f}"),
        format_line("Insurance Covered", f"PHP {totals['coverage_amount']:,.2f}"),
        format_line("Net Collectible Amount", f"PHP {totals['amount_due']:,.2f}"),
        format_line("Total Payments Collected", f"PHP {totals['amount_paid']:,.2f}"),
        format_line("Refunds Given", f"PHP {totals['refund']:,.2f}"),
        "=" * 50,
        format_line("OUTSTANDING BALANCE", f"PHP {totals['balance_due']:,.2f}"),
        "=" * 50,
    ]
    return lines


def export_compliance_report(user):
    name, role = user
    date_tag = input("Enter report date tag (YYYY-MM-DD): ").strip()
    if date_tag == "":
        date_tag = "latest"
    filename = f"compliance_report_{date_tag}.txt"

    lines = [
        "=" * 50,
        f"{'MEDICARE PLUS - COMPLIANCE & AUDIT REPORT':^50}",
        "=" * 50,
        f"Generated By : {name} ({role})",
        f"Report Date  : {date_tag}",
        "",
    ]
    lines = lines + build_operations_lines() + [""] + build_billing_lines()

    # The audit trail is only included when a Physician exports
    if role == "PHYSICIAN":
        lines = lines + ["", "=" * 50, f"{'AUDIT LOG TRAIL':^50}", "=" * 50]
        if len(clinic_data.audit_log) == 0:
            lines.append("No audit entries recorded.")
        for idx, (date, physician, patient_id, action, details) in enumerate(clinic_data.audit_log):
            lines.append(f"{idx + 1}. [{date}] {physician} | {patient_id} | {action}: {details}")
        lines.append("=" * 50)

    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write("\n".join(lines) + "\n")
        print(f"\n{colors.GREEN}✔ Compliance report exported to '{filename}'.{colors.BLANK}")
    except OSError as error:
        print(f"{colors.RED}✖ File error while exporting report: {error}{colors.BLANK}")


# ---------- Saving and loading ----------

def clean(text):
    # "|" splits the fields, so it cannot appear inside one
    return str(text).replace("|", "/").replace("\n", " ")


def write_lines(filename, rows):
    with open(filename, "w", encoding="utf-8") as file:
        for row in rows:
            file.write("|".join([clean(field) for field in row]) + "\n")


def read_lines(filename):
    # Returns a list of field lists; an empty list if the file is missing
    rows = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line in file:
                if line.strip() != "":
                    rows.append(line.strip().split("|"))
    except FileNotFoundError:
        pass
    return rows


def save_all_data(announce=False):
    # Runs before exit in hospital_system_final.py (and via menu option 8)
    try:
        rows = []
        for pid, p in clinic_data.patients.items():
            rows.append([pid, p["name"], p["birthdate"], p["mobile"], p["insurance"], ",".join(sorted(p["allergies"])), p["status"]])
        write_lines(PATIENT_FILE, rows)

        rows = []
        for pid, patient_visits in clinic_data.visits.items():
            for v in patient_visits:
                vitals = v["vitals"]
                rows.append([pid, v["date"], v["doctor"], v["department"], v["diagnosis"], v["medication"],
                             vitals["bp"], vitals["temp"], vitals["weight"], v["notes"]])
        write_lines(VISIT_FILE, rows)

        rows = []
        for doctor, schedule in clinic_data.appointments.items():
            for a in schedule:
                rows.append([doctor, a["patient_id"], a["date"], a["time"], a["department"], a["status"]])
        write_lines(APPOINTMENT_FILE, rows)

        rows = []
        for w in clinic_data.walk_in_queue:
            rows.append([w["patient_id"], w["date"], w["department"], w["status"]])
        write_lines(WALK_IN_FILE, rows)

        rows = []
        for r in clinic_data.referrals:
            rows.append([r["patient_id"], r["from"], r["to"], r["reason"], r["by"], r["date"], r["status"]])
        write_lines(REFERRAL_FILE, rows)

        rows = []
        for pid, b in clinic_data.bills.items():
            c = b["charges"]
            rows.append([pid, b["visit_count"], c["Consultation"], c["Medication"], c["Lab"], c["Room"],
                         b["insurance_type"], b["coverage_rate"], b["amount_paid"], b["refund"], ",".join(b["disputed"])])
        write_lines(BILL_FILE, rows)

        rows = []
        for entry in clinic_data.audit_log:
            rows.append(list(entry))
        write_lines(AUDIT_FILE, rows)

        if announce:
            print(f"{colors.GREEN}✔ All clinic data saved to the .txt data files.{colors.BLANK}")
    except OSError as error:
        print(f"{colors.RED}✖ Error saving clinic data: {error}{colors.BLANK}")


def load_all_data():
    # Runs at startup in hospital_system_final.py
    try:
        with open(PATIENT_FILE, "r", encoding="utf-8"):
            pass
    except FileNotFoundError:
        print(f"{colors.YELLOW}⚠ '{PATIENT_FILE}' not found. Starting with an empty database.{colors.BLANK}")
        return

    try:
        for f in read_lines(PATIENT_FILE):
            allergies = set()
            if f[5] != "":
                for item in f[5].split(","):
                    allergies.add(item)
            clinic_data.patients[f[0]] = {"name": f[1], "birthdate": f[2], "mobile": f[3],
                                          "insurance": f[4], "allergies": allergies, "status": f[6]}
            clinic_data.visits[f[0]] = []

        for f in read_lines(VISIT_FILE):
            if f[0] not in clinic_data.visits:
                clinic_data.visits[f[0]] = []
            clinic_data.visits[f[0]].append({
                "date": f[1], "doctor": f[2], "department": f[3], "diagnosis": f[4], "medication": f[5],
                "vitals": {"bp": f[6], "temp": float(f[7]), "weight": float(f[8])}, "notes": f[9]})

        for f in read_lines(APPOINTMENT_FILE):
            if f[0] not in clinic_data.appointments:
                clinic_data.appointments[f[0]] = []
            clinic_data.appointments[f[0]].append({"patient_id": f[1], "date": f[2], "time": f[3],
                                                   "department": f[4], "status": f[5]})

        for f in read_lines(WALK_IN_FILE):
            clinic_data.walk_in_queue.append({"patient_id": f[0], "date": f[1], "department": f[2], "status": f[3]})

        for f in read_lines(REFERRAL_FILE):
            clinic_data.referrals.append({"patient_id": f[0], "from": f[1], "to": f[2], "reason": f[3],
                                          "by": f[4], "date": f[5], "status": f[6]})

        for f in read_lines(BILL_FILE):
            disputed = []
            if f[10] != "":
                disputed = f[10].split(",")
            bill = {
                "bill_id": f"BILL-{f[0]}",
                "visit_count": int(f[1]),
                "charges": {"Consultation": float(f[2]), "Medication": float(f[3]), "Lab": float(f[4]), "Room": float(f[5])},
                "insurance_type": f[6],
                "coverage_rate": float(f[7]),
                "amount_paid": float(f[8]),
                "refund": float(f[9]),
                "disputed": disputed,
            }
            billing.compute_totals(bill)
            clinic_data.bills[f[0]] = bill

        for f in read_lines(AUDIT_FILE):
            # Audit entries are tuples, so they cannot be changed
            clinic_data.audit_log.append((f[0], f[1], f[2], f[3], f[4]))

        print(f"{colors.GREEN}✔ Data loaded: {len(clinic_data.patients)} patient(s) restored from '{PATIENT_FILE}'.{colors.BLANK}")
    except (ValueError, IndexError):
        print(f"{colors.RED}✖ A data file is damaged. Some records could not be loaded.{colors.BLANK}")
