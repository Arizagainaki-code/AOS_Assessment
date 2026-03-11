#!/usr/bin/env python3
import os
import shutil
import hashlib
from datetime import datetime

SUBMISSIONS_DIR = "submissions"
DATA_DIR = "data"
LOG_DIR = "logs"

SUBMISSION_DB = os.path.join(DATA_DIR, "submission_records.txt")
LOGIN_DB = os.path.join(DATA_DIR, "login_attempts.txt")
LOG_FILE = os.path.join(LOG_DIR, "submission_log.txt")

os.makedirs(SUBMISSIONS_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

for file_path in [SUBMISSION_DB, LOGIN_DB, LOG_FILE]:
    if not os.path.exists(file_path):
        open(file_path, "a").close()

failed_attempts = {}
last_attempt_times = {}
locked_accounts = set ()

def log_event(message):
    with open(LOG_FILE, "a") as file:
         file.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")

def file_hash(path):
    sha256 = hashlib.sha256()
    with open(path, "rb") as file:
         while True:
             chunk = file.read(4096)
             if not chunk:
                break
             sha256.update(chunk)
    return sha256.hexdigest()
def submit_assignment():
    print("\n========== SUBMIT AN ASSIGNMENT =========")

    student_id = input("Enter student ID: ").strip()
    file_path = input("Enter file path: ").strip()

    if not os.path.isfile(file_path):
        print("File does not exist.")
        log_event(f"Submission failed | Student ID: {student_id} | File not found: {file_path}")
        return

    if not (file_path.lower().endswith(".pdf") or file_path.lower().endswith(".docx")):
        print("Invalid file type. Only .pdf and .docx are accepted.")
        log_event(f"Submission rejected | Student ID: {student_id} | Invalid file type: {file_path}")
        return

    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > 5:
        print("File too large. Maximum allowed size is 5MB.")
        log_event(f"Submission rejected | Student ID: {student_id} | File too large: {filepath}")
        return

    filename = os.path.basename(file_path)
    current_hash = file_hash(file_path)

    with open(SUBMISSION_DB, "r") as file:
        for line in file:
            line = line.strip()
            if line:
                stored_student, stored_name, stored_hash = line.split("|")
                if stored_name == filename and stored_hash == current_hash:
                    print("Duplicate submission detected. Rejected.")
                    log_event(f"Duplicate rejected | Student ID: {student_id} | Filename: {filename}")
                    return

    destination = os.path.join(SUBMISSIONS_DIR, filename)
    shutil.copy2(file_path, destination)

    with open(SUBMISSION_DB, "a") as file:
        file.write(f"{student_id}|{filename}|{current_hash}\n")

    print("Assignment submitted successfully.")
    log_event(f"Submission accepted | Student ID: {student_id} | Filename: {filename} | Status: Accepted")

def check_duplicate():
    print("\n========== CHECK DUPLICATE SUBMISSION =========")

    file_path = input("Enter file path to check: ").strip()

    if not os.path.isfile(file_path):
        print("File does not exist.")
        return

    filename = os.path.basename(file_path)
    current_hash = file_hash(file_path)

    with open(SUBMISSION_DB, "r") as file:
        for line in file:
            line = line.strip()
            if line:
                _, stored_name, stored_hash = line.split("|")
                if stored_name == filename and stored_hash == current_hash:
                    print("This file has already been submitted.")
                    return

    print("No duplicate found.")

def list_submissions():
    print("\n=========== SUBMITTED ASSIGNMENTS =========")

    with open(SUBMISSION_DB, "r") as file:
        lines = file.readlines()

    if not lines:
        print("No submissions found.")
        return

    for line in lines:
        student_id, filename, filehash = line.strip().split("|")
        print(f"Student ID: {student_id} | Filename: {filename} | Hash: {filehash}")

def simulate_login():
    print("\n=========== SIMULATE LOGIN ATTEMPT ===========")

    student_id = input("Enter student ID: ").strip()

    if student_id in locked_accounts:
        print("Account is locked.")
        log_event(f"Login denied | Student ID: {student_id} | Status: Account locked")
        return

    status = input("Was the login successful? (Y/N): ").strip().lower()
    now = datetime.now()

    if student_id in last_attempt_times:
        seconds_since_last = (now - last_attempt_times[student_id]).total_seconds()
        if seconds_since_last <= 60:
            print("Suspicious activity detected: repeated login attempt within 60 seconds.")
            log_event(f"Suspicious login pattern | Student ID: {student_id} | Status: Repeated attempt within 60 seconds")

    last_attempt_times[student_id] = now
    with open(LOGIN_DB, "a") as file:
        file.write(f"{student_id}|{now.strftime('%Y-%m-%d %H:%M:%S')}|{status}\n")

    if status == "y":
        failed_attempts[student_id] = 0
        print("Login successful.")
        log_event(f"Login success | Student ID: {student_id} | Status: Success")
    elif status == "n":
        failed_attempts[student_id] = failed_attempts.get(student_id, 0) +  1
        print(f"Login failed. Attempt {failed_attempts[student_id]} of 3.")
        log_event(f"Login failed | Student ID: {student_id} | Status: Failed")

        if failed_attempts[student_id] >= 3:
           locked_accounts.add(student_id)
           print("Account locked after three failed attempts.")
           log_event(f"Account locked | Student ID: {student_id} | Status: Locked")
    else:
        print("Invalid input.")
def exit_system():
    confirm = input("Are you sure you want to exit? (Y/N): ").strip().lower()

    if confirm =="y":
        print("Bye")
        return True
    elif confirm == "n":
        print("Returning to menu...")
        return False
    else:
        print("Invalid choice. Returning to menu...")
        return False
def main():
    while True:
        print("\n========================================================")
        print("SECURE EXAMINATION SUBMISSION AND ACCESS CONTROL SYSTEM")
        print("==========================================================")
        print("1. Submit an assignment")
        print("2. Check if a file has already been submitted")
        print("3. List all submissionsmitted assignments")
        print("4. Simulate login attempt")
        print("5. Bye")
        print("==========================================================")

        choice = input("Select an option: ").strip()

        if choice == "1":
            submit_assignment()
        elif choice == "2":
            check_duplicate()
        elif choice == "3":
            list_submissions()
        elif choice == "4":
            simulate_login()
        elif choice == "5":
            if exit_system():
                break
        else:
            print("Invalid option. Please choose again.")
if __name__ == "__main__":
    main()
