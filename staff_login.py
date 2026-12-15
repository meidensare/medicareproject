# MODULE 0 - Staff Login and Access Control
import colors
import clinic_data


def print_header(title):
    print()
    print("=" * 50)
    print(f"{title:^50}")
    print("=" * 50)


def staff_login():
    # 3 tries only
    print_header("MediCare Plus - Staff Login")

    for attempt in range(1, 4):
        username = input("Enter username: ").strip().upper()

        if username not in clinic_data.staff:
            print(f"{colors.RED}✖ Invalid username. Attempt {attempt} of 3.{colors.BLANK}\n")
            continue

        password = input("Enter password: ").strip()
        if password != clinic_data.staff[username]["password"]:
            print(f"{colors.RED}✖ Invalid password. Attempt {attempt} of 3.{colors.BLANK}\n")
        else:
            name = clinic_data.staff[username]["name"]
            role = clinic_data.staff[username]["role"]
            print(f"\n{colors.GREEN}✔ Login successful!{colors.BLANK}")
            print(f"Welcome, {name} - Role: {colors.PURPLE}{role}{colors.BLANK}")
            print("-" * 50)
            return (name, role)

    print(f"{colors.RED}✖ ACCOUNT LOCKED: 3 failed login attempts.{colors.BLANK}")
    return ("", "LOCKED")


def access_denied(feature):
    print(f"\n{colors.RED}✖ ACCESS DENIED: {feature} requires Physician credentials.{colors.BLANK}")
