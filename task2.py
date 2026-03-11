#!/usr/bin/env python3
#Task 2 ' University HPC Job Scheduling and Execution System Python Implementation
#PURPOSE OF THIS SCRIPT: 
# This program simulates a simple High'Performance Computing
# HPC= job scheduler used in a university environment.
# In this scenario, students submit computational jobs that must be stored in a queue and processed according to a scheduling policy.
# WHY PYTHON WAS USED:
# Python is suitable for Task 2 because it allows structured menu'driven programming, easy file handling, validation of input, and clearer implementation of scheduling logic.
import os
import time
from datetime import datetime

DATA_DIR = "data"
LOG_DIR = "logs"
QUEUE_FILE = os.path.join(DATA_DIR, "job_queue.txt")
COMPLETED_FILE = os.path.join(DATA_DIR, "completed_jobs.txt")
LOG_FILE = os.path.join(LOG_DIR, "scheduler_log.txt")

TIME_QUANTUM = 5

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)

for file_path in [QUEUE_FILE, COMPLETED_FILE, LOG_FILE]:
    if not os.path.exists(file_path):
       open(file_path, "a").close()
def log_event(message):
    with open(LOG_FILE, "a") as file:
        file.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
def load_jobs():
    jobs = []
    with open(QUEUE_FILE, "r") as file:
        for line in file:
            line = line.strip()
            if line:
                parts = line.split("|")
                if len(parts) == 4:
                    jobs.append({
                        "student_id": parts[0],
                        "job_name": parts[1],
                        "execution_time": int(parts[2]),
                        "priority": int(parts[3])
                    })
    return jobs


def save_jobs(jobs):
    with open(QUEUE_FILE, "w") as file:
        for job in jobs:
            file.write(
                f"{job['student_id']}|{job['job_name']}|"
                f"{job['execution_time']}|{job['priority']}\n"
            )

def add_completed_job(job, method):
    with open(COMPLETED_FILE, "a") as file:
        file.write(
            f"{job['student_id']}|{job['job_name']}|"
            f"{job['priority']}|{method}|"
            f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        )

def view_pending_jobs():
    jobs = load_jobs()
    print("\n======== PENDING JOBS =========")

    if not jobs:
        print("No pending jobs found.")
        return

    for index, job in enumerate(jobs, start=1):
        print(
            f"{index}. Student ID: {job['student_id']} | "
            f"Job Name: {job['job_name']} | "
            f"Execution Time: {job['execution_time']}s | "
            f"Priority: {job['priority']}"
        )

def submit_job():
    print("\n========= SUBMIT A JOB =========")

    student_id = input("Enter student ID: ").strip()
    job_name = input("Enter job name: ").strip()

    if not student_id:
        print("Student ID cannot be empty.")
        return

    if not job_name:
        print("Job name cannot be empty.")
        return

    try:
        execution_time = int(input("Enter execution time in seconds: ").strip())
        priority = int(input("Enter priority (1_10): ").strip())
    except ValueError:
        print("Execution time and priority must be numeric.")
        return

    if execution_time <= 0:
        print("Execution time must be greater than 0.")
        return

    if priority < 1 or priority > 10:
        print("Priority must be between 1 and 10.")
        return

    with open(QUEUE_FILE, "a") as file:
        file.write(f"{student_id}|{job_name}|{execution_time}|{priority}\n")

    print("Job submitted successfully.")
    log_event(
        f"Job submitted | Student ID: {student_id} | " 
	f"Job Name: {job_name} | Execution Time: {execution_time}s | "
        f"Priority: {priority}"
    )
def process_round_robin():
    jobs = load_jobs()

    if not jobs:
        print("No jobs available in the queue.")
        return

    print("\n========= ROUND ROBIN SCHEDULING ========")

    updated_queue = jobs[:]

    while updated_queue:
        current_job = updated_queue.pop(0)

        run_time = min(TIME_QUANTUM, current_job["execution_time"])
        print(
            f"Running job {current_job['job_name']} "
            f"for {run_time} seconds..."
        )

        time.sleep(1)
        current_job["execution_time"] -= run_time

        log_event(
            f"Round Robin executed | Student ID: {current_job['student_id']} |  "
            f"Job Name: {current_job['job_name']} | Run Time: {run_time}s"
        )

        if current_job["execution_time"] > 0:
            updated_queue.append(current_job)
        else:
            print(f"Job '{current_job['job_name']}' completed.")
            add_completed_job(current_job, "Round Robin")

    save_jobs([])
    print("All jobs processed using Round Robin.")
#Process jobs according to priority, from highest priority, value to lowest priority value.
# WHY THIS FUNCTION WAS INCLUDED: Priority scheduling is another required scheduling method in the assessment and reflects a realistic HPC strategy.
def process_priority():
    jobs = load_jobs()

    if not jobs:
        print("No jobs available in the queue.")
        return

    print("\n========== PRIORITY SCHEDULING ===========")

    sorted_jobs = sorted(jobs, key=lambda job: job["priority"], reverse=True)

    for job in sorted_jobs:
        print(
            f"Running job '{job['job_name']}' "
            f"with priority {job['priority']}..."
        )

        time.sleep(1)

        log_event(
            f"Priority executed | Student ID: {job['student_id']} |  "
            f"Job Name: {job['job_name']} | Priority: {job['priority']}"
        )

        add_completed_job(job, "Priority")
        print(f"Job '{job['job_name']}' completed.")

    save_jobs([])
    print("All jobs processed using Priority Scheduling.")



def process_job_queue():
    print("\n ======== PROCESS JOB QUEUE ===========")
    print("1. Round Robin")
    print("2. Priority Scheduling")

    choice = input("Select scheduling method: ").strip()

    if choice == "1":
        process_round_robin()
    elif choice == "2":
        process_priority()
    else:
        print("Invalid scheduling option.")

def view_completed_jobs():
    print("\n=========== COMPLETED JOBS ========")

    with open(COMPLETED_FILE, "r") as file:
        lines = file.readlines()

    if not lines:
        print("No completed jobs found.")
        return

    for line in lines:
        print(line.strip())

def exit_system():
    confirm = input("Are you sure you want to exit? (Y/N):  ").strip().lower()

    if confirm == "y":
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
        print("\n=================================================")
        print(" UNIVERSITY HPC JOB SCHEDULING SYSTEM")
        print("===================================================")
        print("1. View pending jobs")
        print("2. Submit a job request")
        print("3. Process job queue")
        print("4. View completed jobs")
        print("5. Bye")
        print("===================================================")

        choice = input("Select an option: ").strip()

        if choice == "1":
            view_pending_jobs()
        elif choice == "2":
            submit_job()
        elif choice == "3":
            process_job_queue()
        elif choice == "4":
            view_completed_jobs()
        elif choice == "5":
            if exit_system():
                break
        else:
            print("Invalid option. Please choose again.")


if __name__ == "__main__":
    main()
