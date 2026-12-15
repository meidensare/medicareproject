# Shared data for all modules

# Staff accounts
staff = {
    "YOHANFDESK": {"password": "DLSU6767", "name": "Yohan Diaz", "role": "FRONT DESK"},
    "FDESKANA": {"password": "DLSU6767", "name": "Ana Reyes", "role": "FRONT DESK"},
    "DRMEIDEN": {"password": "DLSU6767", "name": "Dr. Meiden Sare", "role": "PHYSICIAN"},
    "DRHEV": {"password": "DLSU6767", "name": "Dr. Hev Santos", "role": "PHYSICIAN"},
}

# Doctors and departments
doctors = {
    "Dr. Meiden Sare": "General Medicine",
    "Dr. Hev Santos": "Cardiology",
}

# Patients
patients = {}

# Visit history
visits = {}

# Referrals
referrals = []

# Appointments per doctor
appointments = {
    "Dr. Meiden Sare": [],
    "Dr. Hev Santos": [],
}

# Walk-in queue
walk_in_queue = []

# Bills
bills = {}

# Audit log (tuples)
audit_log = []


def new_patient_id():
    # Starts at PT-2201
    number = 2200
    for patient_id in patients:
        if int(patient_id[3:]) > number:
            number = int(patient_id[3:])
    return f"PT-{number + 1}"
