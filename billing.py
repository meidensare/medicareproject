# MODULE 4 - Billing, Insurance & Payment

import colors
import clinic_data
from staff_login import print_header, access_denied
from patient_registration import get_patient_id


# Base rates per visit / service (PHP)
CONSULTATION_FEE = 800.00
MEDICATION_FEE = 350.00

# Each insurance type has its own coverage rule
INSURANCE_COVERAGE = {
    "PhilHealth": 0.30,
    "HMO": 0.50,
    "Self-Pay": 0.00,
}

CHARGE_NAMES = ("Consultation", "Medication", "Lab", "Room")


def show_billing_menu(user):
    name, role = user
    print_header("MediCare Plus - Billing & Payment")
    print(f"Logged in as: {name} - Role: {colors.PURPLE}{role}{colors.BLANK}")
    print("-" * 50)
    print("1. Generate Patient Bill")
    print("2. View Patient Bill")
    print("3. Record Payment")
    print("4. Dispute a Charge (Physician only)")
    print("5. Batch Generate Bills (By Insurance)")
    print("6. Return to Main Menu")
    print("-" * 50)


def billing_menu(user):
    name, role = user

    while True:
        show_billing_menu(user)
        choice = input("Select an option: ").strip()

        match choice:
            case "1":
                generate_single_bill()
            case "2":
                view_bill()
            case "3":
                record_payment()
            case "4":
                dispute_charge(role)
            case "5":
                batch_generate_bills()
            case "6":
                print("\nReturning to Main Menu...")
                return
            case _:
                print(f"{colors.RED}✖ Invalid option. Choose 1 to 6.{colors.BLANK}")


def file_exists(filename):
    try:
        with open(filename, "r", encoding="utf-8"):
            return True
    except FileNotFoundError:
        return False


def format_line(label, value):
    return f"{label:<32}{value:>18}"


def ask_fee(question):
    # Fees must be 0 or more
    while True:
        try:
            amount = float(input(question).strip())
            if amount < 0:
                raise ValueError("Fee cannot be negative.")
            return amount
        except ValueError:
            print(f"{colors.RED}✖ Enter a number that is 0 or more.{colors.BLANK}")


def count_visits(patient_id):
    if patient_id in clinic_data.visits:
        return len(clinic_data.visits[patient_id])
    return 0


def count_prescriptions(patient_id):
    total = 0
    if patient_id in clinic_data.visits:
        for visit in clinic_data.visits[patient_id]:
            if visit["medication"].strip().lower() not in ("", "none"):
                total = total + 1
    return total


def compute_totals(bill):
    # Disputed charges are left out of the amount due
    subtotal = 0.00
    for charge in CHARGE_NAMES:
        if charge not in bill["disputed"]:
            subtotal = subtotal + bill["charges"][charge]

    coverage_amount = round(subtotal * bill["coverage_rate"], 2)
    amount_due = round(subtotal - coverage_amount, 2)
    balance_due = round(amount_due - bill["amount_paid"], 2)
    if balance_due < 0:
        balance_due = 0.00

    bill["subtotal"] = subtotal
    bill["coverage_amount"] = coverage_amount
    bill["amount_due"] = amount_due
    bill["balance_due"] = balance_due

    if balance_due <= 0 and amount_due > 0:
        bill["status"] = "Paid"
    elif bill["amount_paid"] > 0:
        bill["status"] = "Partial"
    else:
        bill["status"] = "Unpaid"


def build_bill_text(patient_id, bill):
    patient = clinic_data.patients[patient_id]

    # Tuple used for the bill header
    header_meta = (bill["bill_id"], patient_id, patient["name"], bill["insurance_type"])

    lines = [
        "=" * 50,
        f"{'MEDICARE PLUS STATEMENT OF ACCOUNT':^50}",
        "=" * 50,
        f"Bill Reference : {header_meta[0]}",
        f"Patient ID     : {header_meta[1]}",
        f"Patient Name   : {header_meta[2]}",
        f"Insurance Type : {header_meta[3]}",
        f"Bill Status    : {bill['status']}",
        "-" * 50,
        "CHARGES BREAKDOWN",
        "-" * 50,
    ]

    for charge in CHARGE_NAMES:
        label = charge
        if charge == "Consultation":
            label = f"Consultation ({bill['visit_count']} visit(s))"
        if charge in bill["disputed"]:
            label = label + " [DISPUTED]"
        lines.append(format_line(label, f"PHP {bill['charges'][charge]:,.2f}"))

    lines = lines + [
        format_line("SUBTOTAL", f"PHP {bill['subtotal']:,.2f}"),
        "-" * 50,
        "INSURANCE & PAYMENT SUMMARY",
        "-" * 50,
        format_line(f"{header_meta[3]} Coverage ({bill['coverage_rate'] * 100:.0f}%)", f"-PHP {bill['coverage_amount']:,.2f}"),
        format_line("AMOUNT DUE", f"PHP {bill['amount_due']:,.2f}"),
        format_line("AMOUNT PAID", f"PHP {bill['amount_paid']:,.2f}"),
        "=" * 50,
        format_line("BALANCE DUE", f"PHP {bill['balance_due']:,.2f}"),
    ]
    if bill["refund"] > 0:
        lines.append(format_line("REFUND GIVEN", f"PHP {bill['refund']:,.2f}"))
    lines.append("=" * 50)

    return "\n".join(lines) + "\n"


def save_bill_file(patient_id, bill):
    patient = clinic_data.patients[patient_id]
    filename = f"bill_{patient_id}.txt"
    index_filename = "billing_index.txt"

    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write(build_bill_text(patient_id, bill))

        # Rebuild the index from every bill, so there are no duplicate rows
        with open(index_filename, "w", encoding="utf-8") as idx_file:
            idx_file.write("=" * 80 + "\n")
            idx_file.write("MASTER BILLING INDEX - MEDICARE PLUS\n")
            idx_file.write("=" * 80 + "\n")
            for pid, saved_bill in clinic_data.bills.items():
                idx_file.write(
                    f"{pid} | {clinic_data.patients[pid]['name']} | {saved_bill['insurance_type']} | "
                    f"Balance: PHP {saved_bill['balance_due']:,.2f} | {saved_bill['status']} | File: bill_{pid}.txt\n"
                )

        return filename, index_filename

    except OSError as error:
        print(f"{colors.RED}✖ File error while saving bill: {error}{colors.BLANK}")
        return "", ""


def create_or_update_bill(patient_id, lab_fee, room_fee):
    patient = clinic_data.patients[patient_id]
    insurance_type = patient["insurance"]

    # Keep payments and disputes if the bill already exists
    amount_paid = 0.00
    refund = 0.00
    disputed = []
    if patient_id in clinic_data.bills:
        old_bill = clinic_data.bills[patient_id]
        amount_paid = old_bill["amount_paid"]
        refund = old_bill["refund"]
        disputed = old_bill["disputed"]

    bill = {
        "bill_id": f"BILL-{patient_id}",
        "visit_count": count_visits(patient_id),
        "charges": {
            "Consultation": count_visits(patient_id) * CONSULTATION_FEE,
            "Medication": count_prescriptions(patient_id) * MEDICATION_FEE,
            "Lab": lab_fee,
            "Room": room_fee,
        },
        "insurance_type": insurance_type,
        "coverage_rate": INSURANCE_COVERAGE[insurance_type],
        "amount_paid": amount_paid,
        "refund": refund,
        "disputed": disputed,
    }
    compute_totals(bill)

    clinic_data.bills[patient_id] = bill
    return save_bill_file(patient_id, bill)


def generate_single_bill():
    if len(clinic_data.patients) == 0:
        print(f"{colors.YELLOW}⚠ No patients registered yet.{colors.BLANK}")
        return

    patient_id = get_patient_id()
    if patient_id == "":
        return

    if patient_id in clinic_data.bills:
        print(f"\n{colors.YELLOW}⚠ A bill for {patient_id} already exists.{colors.BLANK}")
        confirm = input("Recalculate and overwrite existing bill? (y/n): ").strip().lower()
        if confirm != "y":
            print("Bill generation cancelled; existing bill preserved.")
            return

    print(f"Visits on record: {count_visits(patient_id)} (PHP {CONSULTATION_FEE:,.2f} each)")
    lab_fee = ask_fee("Lab Test Fee: ")
    room_fee = ask_fee("Room Charge: ")

    saved_file, index_file = create_or_update_bill(patient_id, lab_fee, room_fee)
    bill = clinic_data.bills[patient_id]

    print("\n--- Billing Summary ---")
    print(format_line("Subtotal", f"PHP {bill['subtotal']:,.2f}"))
    print(format_line(f"{bill['insurance_type']} Coverage ({bill['coverage_rate'] * 100:.0f}%)", f"PHP {bill['coverage_amount']:,.2f}"))
    print("-" * 50)
    print(format_line("AMOUNT DUE (Patient share)", f"PHP {bill['amount_due']:,.2f}"))
    if saved_file != "":
        print(f"\n{colors.GREEN}✔ Bill generated and saved to '{saved_file}'.{colors.BLANK}")
        print(f"Master index updated: '{index_file}'")


def view_bill():
    if len(clinic_data.patients) == 0:
        print(f"{colors.YELLOW}⚠ No patients registered yet.{colors.BLANK}")
        return

    patient_id = get_patient_id()
    if patient_id == "":
        return

    if patient_id not in clinic_data.bills:
        print(f"{colors.YELLOW}⚠ No bill generated yet for {patient_id}. Generate a bill first.{colors.BLANK}")
        return

    print()
    print(build_bill_text(patient_id, clinic_data.bills[patient_id]), end="")


def record_payment():
    if len(clinic_data.patients) == 0:
        print(f"{colors.YELLOW}⚠ No patients registered yet.{colors.BLANK}")
        return

    patient_id = get_patient_id()
    if patient_id == "":
        return

    if patient_id not in clinic_data.bills:
        print(f"{colors.YELLOW}⚠ No bill found for {patient_id}. Generate a bill first.{colors.BLANK}")
        return

    bill = clinic_data.bills[patient_id]
    print(f"Current Balance Due: PHP {bill['balance_due']:,.2f} ({bill['status']})")

    if bill["balance_due"] <= 0:
        print(f"{colors.GREEN}✔ This bill is already settled.{colors.BLANK}")
        return

    try:
        payment = float(input("Enter payment amount (PHP): ").strip())
        if payment <= 0:
            raise ValueError("Payment must be more than 0.")
    except ValueError:
        print(f"{colors.RED}✖ Invalid amount. Enter a number greater than 0.{colors.BLANK}")
        return

    # Overpayment: keep only what is owed and refund the rest
    refund = 0.00
    if payment > bill["balance_due"]:
        refund = round(payment - bill["balance_due"], 2)
        payment = bill["balance_due"]

    bill["amount_paid"] = round(bill["amount_paid"] + payment, 2)
    bill["refund"] = round(bill["refund"] + refund, 2)
    compute_totals(bill)
    save_bill_file(patient_id, bill)

    print(f"\n{colors.GREEN}✔ Payment of PHP {payment:,.2f} recorded. Status: {bill['status']}.{colors.BLANK}")
    if refund > 0:
        print(f"{colors.GREEN}✔ Overpayment detected. Refund PHP {refund:,.2f} to the patient.{colors.BLANK}")
    elif bill["balance_due"] > 0:
        print(f"{colors.YELLOW}⚠ Partial payment recorded.{colors.BLANK}")
        print(f"{colors.YELLOW}  Remaining outstanding balance: PHP {bill['balance_due']:,.2f} (installment tracked){colors.BLANK}")


def dispute_charge(role):
    # Only a Physician can approve a billing dispute
    if role != "PHYSICIAN":
        access_denied("Approving a billing dispute")
        return

    patient_id = get_patient_id()
    if patient_id == "":
        return

    if patient_id not in clinic_data.bills:
        print(f"{colors.YELLOW}⚠ No bill found for {patient_id}. Generate a bill first.{colors.BLANK}")
        return

    bill = clinic_data.bills[patient_id]
    for number, charge in enumerate(CHARGE_NAMES):
        print(f"  {number + 1}. {charge:<14} PHP {bill['charges'][charge]:,.2f}")

    try:
        number = int(input("Charge number to dispute: ").strip())
        if number < 1:
            raise IndexError("Charge number must be 1 or more.")
        charge = CHARGE_NAMES[number - 1]
    except (ValueError, IndexError):
        print(f"{colors.RED}✖ Invalid charge number.{colors.BLANK}")
        return

    if charge in bill["disputed"]:
        print(f"{colors.YELLOW}⚠ {charge} is already disputed.{colors.BLANK}")
        return

    bill["disputed"].append(charge)
    compute_totals(bill)
    save_bill_file(patient_id, bill)
    print(f"\n{colors.GREEN}✔ Dispute approved. {charge} charge removed from the amount due.{colors.BLANK}")
    print(f"New amount due: PHP {bill['amount_due']:,.2f} | Balance: PHP {bill['balance_due']:,.2f}")


def batch_generate_bills():
    if len(clinic_data.patients) == 0:
        print(f"{colors.YELLOW}⚠ No patients registered yet.{colors.BLANK}")
        return

    ins_filter = input("Enter insurance type (HMO/PhilHealth/Self-Pay or ALL): ").strip().lower()
    match ins_filter:
        case "all" | "":
            matched_patients = [pid for pid in clinic_data.patients]
        case "hmo":
            matched_patients = [pid for pid, p in clinic_data.patients.items() if p["insurance"] == "HMO"]
        case "philhealth":
            matched_patients = [pid for pid, p in clinic_data.patients.items() if p["insurance"] == "PhilHealth"]
        case "selfpay" | "self-pay":
            matched_patients = [pid for pid, p in clinic_data.patients.items() if p["insurance"] == "Self-Pay"]
        case _:
            print(f"{colors.RED}✖ Invalid insurance filter.{colors.BLANK}")
            return

    if len(matched_patients) == 0:
        print(f"\n{colors.YELLOW}⚠ No matching patients found.{colors.BLANK}")
        return

    duplicates = [pid for pid in matched_patients if pid in clinic_data.bills]

    overwrite_all = True
    if len(duplicates) > 0:
        print(f"{colors.YELLOW}⚠ Existing bills found for: {', '.join(duplicates)}{colors.BLANK}")
        confirm = input("Overwrite existing bills during batch run? (y/n): ").strip().lower()
        if confirm != "y":
            overwrite_all = False

    print("Generating bills (lab and room fees set to 0)...")
    generated_count = 0
    index_file = "billing_index.txt"

    for pid in matched_patients:
        if pid in clinic_data.bills and not overwrite_all:
            continue

        lab_fee = 0.00
        room_fee = 0.00
        if pid in clinic_data.bills:
            lab_fee = clinic_data.bills[pid]["charges"]["Lab"]
            room_fee = clinic_data.bills[pid]["charges"]["Room"]

        saved_file, index_file = create_or_update_bill(pid, lab_fee, room_fee)
        if saved_file != "":
            generated_count = generated_count + 1

    print(f"{colors.GREEN}✔ {generated_count} bill(s) generated and saved.{colors.BLANK}")
    if generated_count > 0:
        print(f"Master index updated: '{index_file}'")
