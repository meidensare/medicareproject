==================================================
MEDICARE PLUS - README (MILESTONE 2, FINAL)
==================================================
Authors: Yohan Diaz & Meiden Sare
Program file: hospital_system_final.py
How to run: python hospital_system_final.py
(Python 3.10 or newer, because the menus use match/case.)

Keep all .py files in the same folder. Run only
hospital_system_final.py; it imports the other files.

1. OVERVIEW
--------------------------------------------------
MediCare Plus is a command-line clinic system with 6 modules in one
role-aware main menu. Login is required before any menu appears.
Data is loaded from .txt files when the program starts and saved
when it closes (or any time with Reports > Save All Data Now).

2. MODULE MAP
--------------------------------------------------
File                        Module                              Owner
hospital_system_final.py    Main menu, start-up and exit        Shared
clinic_data.py              Shared data for all modules         Shared
colors.py                   Terminal colors                     Shared
staff_login.py              0 - Staff Login & Access Control    Meiden
patient_registration.py     1 - Patient Registration            Meiden
appointment_scheduling.py   2 - Appointment Scheduling          Yohan
medical_records.py          3 - Medical Records & Diagnosis     Meiden
billing.py                  4 - Billing, Insurance & Payment    Yohan
reports.py                  5 - Reports, Compliance & Saving    Yohan

Main menu:
  1. Patient Registration
  2. Appointment Scheduling
  3. Medical Records & Diagnosis (Physician only)
  4. Billing, Insurance & Payment
  5. Reports & Compliance
  6. Log Out

3. STAFF ACCOUNTS
--------------------------------------------------
  Username     Password   Name              Role
  YOHANFDESK   DLSU6767   Yohan Diaz        FRONT DESK
  FDESKANA     DLSU6767   Ana Reyes         FRONT DESK
  DRMEIDEN     DLSU6767   Dr. Meiden Sare   PHYSICIAN
  DRHEV        DLSU6767   Dr. Hev Santos    PHYSICIAN

- 3 login attempts. A wrong username shows "Invalid username" right
  away; a wrong password shows "Invalid password". After the 3rd
  failed attempt the account is locked and the program closes.
- After logging out, another staff member can log in without
  closing the program, so data stays in memory.

4. ROLE MATRIX
--------------------------------------------------
Feature                                      Front Desk   Physician
Register, view, search patients                  Yes         Yes
Set status Active / Inactive                     Yes         Yes
Set status Deceased                              No          Yes
Book, reschedule, walk-ins, appt. status         Yes         Yes
Medical Records (visits, diagnosis, Rx,
  vitals trend, edits, referrals)                No          Yes
Generate bill, record payment, refund            Yes         Yes
Dispute a charge (remove it from the bill)       No          Yes
Reports (diagnosis, balances, no-show,
  operations, billing, export, save)             Yes         Yes
View audit log                                   No          Yes
Audit log in exported report                     No          Yes

A blocked action shows "ACCESS DENIED: ... requires Physician
credentials." and nothing changes.

5. MODULE RULES
--------------------------------------------------
Module 1 - Patients
- Patients are kept in a dictionary keyed by ID, starting at PT-2201.
- Intake: full name, birthdate (YYYY-MM-DD), mobile (11 digits
  starting with 09), insurance (HMO, PhilHealth, Self-Pay), allergies.
- Allergies are typed comma-separated and stored as a set, so
  "Penicillin, penicillin" is saved once.
- Same name and birthdate as an existing patient = possible
  duplicate; staff must confirm before a new record is made.
- Search by ID, part of the name, or mobile number.
- A Deceased record is read-only (no status change, no new visits).

Module 2 - Appointments
- 2 doctors, each with their own list-based schedule:
  Dr. Meiden Sare (General Medicine), Dr. Hev Santos (Cardiology).
- Only Active patients can be booked or join the walk-in queue.
- Double-booking: the same doctor, date and time is rejected while
  that slot is Scheduled or Checked-In. The program then suggests
  the next free slot in 30-minute steps (y/n).
- "10:00am", "10:00AM" and "10:00 AM" count as the same time.
- Reschedule runs the same double-booking check again.
- Walk-in queue is first come, first served.
- Status order: Scheduled, then Checked-In, then Completed;
  or Scheduled, then No-Show or Cancelled. Other changes are refused.

Module 3 - Medical Records (Physician only)
- Asks for today's date once; it is used for visits, referrals and
  the audit log.
- Each visit saves diagnosis, medication, vitals (blood pressure,
  temperature, weight) and notes.
- Allergy check: a medication that matches a recorded allergy is
  blocked before saving, and an alternative is asked for. Example:
  Penicillin allergy blocks Amoxicillin, Ampicillin, Co-Amoxiclav.
  Edits are checked the same way.
- Vitals must be positive numbers; blood pressure must look like 120/80.
- History shows every visit plus a vitals trend table and the weight
  change since the first visit.
- Referrals record the from and to departments, reason and date.
- Every new visit, diagnosis edit and prescription edit is added to
  the audit log as a tuple (date, physician, patient, action, details).

Module 4 - Billing
- Itemized charges:
    Consultation = PHP 800.00 per recorded visit
    Medication   = PHP 350.00 per visit with a prescription
    Lab fee and Room charge are typed in when the bill is made
- Coverage rules (our own values; the brief gives none):
    HMO 50%, PhilHealth 30%, Self-Pay 0%
- A payment smaller than the amount due is saved as an installment
  and the remaining balance is shown.
- A payment larger than the balance settles the bill and the extra
  is shown as a refund.
- Physician-only dispute: the chosen charge is removed from the
  amount due and marked [DISPUTED] on the bill.
- Every bill is written to bill_<ID>.txt, and billing_index.txt
  lists all bills.

Module 5 - Reports and Saving
- Diagnosis frequency by department. If no patient has been seen
  yet, it says so instead of crashing.
- Outstanding balances, highest first.
- No-show rate per doctor.
- Clinic operations summary and billing summary.
- Audit log view (Physician only).
- Export a full compliance report to compliance_report_<date>.txt.

6. DATA FILES
--------------------------------------------------
One record per line, fields separated by "|".
  patient_data.txt      patients (allergies joined with commas)
  visit_data.txt        visits with vitals
  appointment_data.txt  appointments per doctor
  walk_in_data.txt      walk-in queue
  referral_data.txt     referrals
  bill_data.txt         bills (charges, payments, refunds, disputes)
  audit_log.txt         physician audit log
Generated by the program:
  bill_PT-XXXX.txt, billing_index.txt, compliance_report_<date>.txt

- First run: if patient_data.txt is missing, the program prints
  "'patient_data.txt' not found. Starting with an empty database."
  and starts empty. To see this again, delete the data files.
- The data files in this folder come from the transcript run.

7. INPUT VALIDATION
--------------------------------------------------
- Numbers (vitals, fees, payments, menu picks of visits and
  appointments) use try/except ValueError, so letters never crash
  the program. Negative amounts are rejected with raise ValueError.
- Text inputs are checked with if/else (name letters only, date
  format, mobile format, insurance type, status names).
- Invalid menu choices show an error and the menu appears again.

8. KNOWN LIMITATIONS
--------------------------------------------------
- Staff accounts and doctors are fixed in clinic_data.py.
- Dates are typed by the user; the program only checks the format,
  not whether the date is real or in the past.
- Appointments only work in 30-minute steps for the next-slot
  suggestion; any valid time can still be typed.
- The allergy check matches words. A medicine is only blocked if its
  name contains the allergy or a listed related drug.
- Coverage rates and fees are fixed values, not per-patient.
- Lab and room fees are typed for each bill; the batch option sets
  them to 0 for new bills.
- The "|" character is replaced with "/" when saving, since it
  separates fields in the data files.
- Data saves when the program closes normally after someone logs in
  (or with Save All Data Now). If the program is force-closed,
  unsaved changes are lost.

9. TRANSCRIPT
--------------------------------------------------
transcript_final.txt shows all 6 modules and all 6 edge cases:
  Run 1 - First run with no data file, then the login lockout.
  Run 2 - Modules 0, 1, 3. Front Desk: registration, duplicate
          check, search, blocked diagnosis and Deceased, empty
          diagnosis report. Physician: visits, allergy block,
          vitals trend, edits, referral. Saved on exit.
  Run 3 - Modules 2, 4, 5, using the data saved in Run 2.
          Front Desk: appointments, double-booking with next-slot
          suggestion, status order, reschedule, walk-ins, full
          schedule, bills for HMO, PhilHealth and Self-Pay, partial
          payment, refund, blocked dispute and audit log.
          Physician: dispute approved, all reports, audit log, export.
  Run 4 - Restart: data loaded back from the files.
