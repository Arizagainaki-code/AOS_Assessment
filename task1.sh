#!/bin/bash
#This script was created to support basic system administration operations in a university data centre 
LOG_FILE="logs/system_monitor_log.txt"
ARCHIVE_DIR="Archivelogs"
CRITICAL_PIDS="1 $$"

mkdir -p logs
touch "$LOG_FILE"
log_action(){
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "$LOG_FILE"
}
show_usage() {
    echo "
    echo "====== cpu and memory usage ========"
    echo "cpu load:"
    uptime
    echo "
    echo "Memory Usage:"
    free -h
    log_action "vIEWED CURRENT cpu AND MEMORY USAGE"
}

show_top_processes() {
    echo ""
    echo "======== TOP 10 MEMORY CONSUMING PROCESSES ======="
    ps -eo pid,user,%cpu,%mem,comm --sort=%mem | head -n 11
    log̣_action "Viewed top 10 memory consuming processes"

}

terminate_process(){ 
    echo ""
    read -p " Enter PID to terminate: " pid

    # Validate that the PID entered is numeric.This prevents invalid input such as letters or symbols.
    if ! [[ " $pid " =~ ^[0-9]+$ ]]; then
        echo "Invalid PID."
        log_action "Invalid PID entered for termination: $pid"
        return
    fi

    # Check whether the PID is in the list of protected. system'critical processes.
    if echo "$CRITICAL_PIDS"| grep -wq "$pid"; then
        echo "Critical system process protected. Termination denied."
        log_action "Attempted termination of protected PID: $pid"
        return
    fi

    # Confirm that the process actually exists before trying to terminate it.
    if ! ps -p "$pid" > /dev/null 2>&1; then
        echo "Process does not exist."
        log_action " Ättempted termination of non-existent PID: $pid"
        return
    fi

    # Ask the user for confirmation before running kill. This is a safety feature to prevent accidental process
   read -P "Are you sure you want to terminate PID $pid?_ (Y/N): " confirm
    case " $confirm " in
        Y|y)
            kill "$pid" 2>/dev/null
            if [$? -eq 0 ]; then
                echo "Process $pid terminated successfully."
                log_action "Terminated process PID $pid"
            else
                echo "Failed to terminate process $pid."
                log_action "Failed termination attempt for PID $pid"
            fi
            ;;
        N|n)
            echo "Termination cancelled."
            log_action "Cancelled termination for PID $pid"
            ;;
        *)
            echo "Invalid choice. Cancellation assumed."
            log_action" Invalid confirmation during termination for PID $pid"
            ;;
    esac
}
inspect_disk_usage() {
    echo ""
    read -p "Enter directory path to inspect: " dir

    # Validate that the directory exists before analysing it.
    if [ ! -d "$dir" ]; then
        echo "Directory does not exist."
        log_action "Ïnvalid directory entered for disk inspection: $dir"
        return
    fi

    echo ""
    echo "====== DISK USAGE FOR $dir ========"
    du -sh "$dir"
    log_action "Inspected disk usage for directory: $dir"
}

archive_large_logs() { 
    echo ""
    read -p "Enter directory path to scan for log files: " scan_dir

    # Validate that the scan directory exists.
    if [ ! -d "$scan_dir" ]; then
        echo "Directory does not exist."
        log_action "Invalid directory entered for log scan: $scan_dir"
        return
    fi

 #Ensure the archive directory exists.
    mkdir -p "$ARCHIVE_DIR"
    log_action "Checked/created ArchiveLogs directory"

    found=0

 # find searches for .log files bigger than 50MB.print0 and read d are used to safely handle filenames containing spaces or special characters.
    while IFS= read -r -d ' 'file; do
        found=1
        base_name=$(basename "$file")
        timestamp=$(date '+%Y%m%d_%H%M%S')

 # gzip 'c compresses the file and writes output to the destination archive without deleting the original.
        gzip -c "$file" > "$ARCHIVE_DIR/${base_name}_${timestamp}.gz"

        echo "Archived: $file -> $ARCHIVE_DIR/${base_name}_${timestamp}.gz"
        log_action "Archived large log file: $file"
    done < <(find "$scan_dir" -type f -name "*.log" -size +50M -print0)

 # If no files were found, report that clearly.
    if [ "$found" -eq 0]; then
        echo "No log files larger than 50MB found."
        log_action "No large log files found in $scan_dir"
    fi

    
# A warning is displayed if the archive itself becomes too large.
    archive_size_kb=$(du -sk "$ARCHIVE_DIR" | awk '{print $1}')
    if [ "$archive-size_kb" -gt 1048576 ]; then
        echo "WARNING: ArchiveLogs exceeds 1GB."
        log_action "Warning issuedÑ ArchiveLogs exceeds 1GB"
    fi
}

bye_menu() {
    read -p "Are you sure you want to exit? (Y/N):  " confirm
    case "$confirm" in
        Y|y)
            echo "Bye"
            log_action "Exited Task 1 system"
            exit 0
            ;;
        N|n)
            echo "Returning to menu..."
            ;;
        *)
            echo "Invalid choice. Returning to menu..."
            ;;
    esac
}

while true; do
    echo ""
    echo "=============================================="
    echo "UNIVERSITY DATA CENTRE MANAGEMENT SYSTEM"
    echo "=============================================="
    echo "1. Display current CPU and memory usage"
    echo "2. List top 10 memory consuming processes"
    echo "3. Terminate a process safely"
    echo "4. Inspect disk usage of a directory"
    echo "5. Detect and archive log files larger than 50MB"
    echo "6. Bye"
    echo "=============================================="
    read -p "Select an option: " choice

    case "$choice" in
        1) show_usage ;;
        2) show_top_processes ;;
        3) terminate_process ;;
        4) inspect_disk_usage ;;
        5) archive_large_logs ;;
        6) bye_menu ;;
        *)
           echo "Invalid option. Please choose again."
           log_action "Invalid menu option entered in Task 1: $choice"
           ;;
    esac
done

