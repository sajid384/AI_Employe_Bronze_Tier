
import os
import pathlib
import json
import subprocess
import schedule
import time
from datetime import datetime

# --- Configuration ---
EXECUTOR_SCRIPT = "executor.py"
LOGS_DIR = pathlib.Path("/Logs")
DASHBOARD_FILE = pathlib.Path("/Dashboard.md")
PENDING_APPROVAL_DIR = pathlib.Path("/Pending_Approval")
DONE_DIR = pathlib.Path("/Done")
APPROVED_DIR = pathlib.Path("/Approved")

# Schedule execution interval (in minutes)
SCHEDULE_INTERVAL_MINUTES = 5

# --- Helper Functions ---
def ensure_directories_exist():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    PENDING_APPROVAL_DIR.mkdir(parents=True, exist_ok=True)
    DONE_DIR.mkdir(parents=True, exist_ok=True)
    APPROVED_DIR.mkdir(parents=True, exist_ok=True)
    DASHBOARD_FILE.parent.mkdir(parents=True, exist_ok=True)

def log_automation_event(message, level="INFO"):
    today_str = datetime.now().strftime("%Y-%m-%d")
    log_dir = LOGS_DIR / today_str
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file_path = log_dir / "automation.log"

    timestamp = datetime.now().isoformat()
    log_entry = f"[{timestamp}] [{level}] {message}"

    try:
        with open(log_file_path, "a") as f:
            f.write(log_entry + "\n")
    except Exception as e:
        print(f"Error writing to automation log file {log_file_path}: {e}")

def run_executor_script():
    log_automation_event("Running executor.py...")
    try:
        # Ensure executor.py has execute permissions
        subprocess.run(["chmod", "+x", EXECUTOR_SCRIPT], check=True)

        # Run the executor script
        # We capture stdout and stderr to log them.
        result = subprocess.run([
            "python3.13", EXECUTOR_SCRIPT
        ], capture_output=True, text=True, check=False) # check=False to handle errors gracefully

        # Log script output
        if result.stdout:
            log_automation_event(f"Executor stdout:\n{result.stdout}")
            print(f"Executor stdout:\n{result.stdout}")
        if result.stderr:
            log_automation_event(f"Executor stderr:\n{result.stderr}", level="ERROR")
            print(f"Executor stderr:\n{result.stderr}")

        if result.returncode == 0:
            log_automation_event("executor.py finished successfully.")
            # Check for dashboard updates (basic check: file exists)
            if DASHBOARD_FILE.exists():
                log_automation_event(f"Dashboard file {DASHBOARD_FILE} updated.")
            else:
                log_automation_event("Dashboard file not found after execution.", level="WARNING")

            # Error notification (if any stderr was produced)
            if result.stderr:
                # In a real system, this would trigger an email or more robust notification.
                # For now, we rely on the stderr being logged.
                log_automation_event("Executor reported errors. Check logs for details.", level="ERROR")

        else:
            log_automation_event(f"executor.py failed with return code {result.returncode}", level="ERROR")

    except FileNotFoundError:
        log_automation_event(f"Error: {EXECUTOR_SCRIPT} not found. Ensure it is in the correct directory.", level="ERROR")
    except Exception as e:
        log_automation_event(f"An unexpected error occurred while running executor.py: {e}", level="ERROR")

def monitor_pending_approval():
    # This function is more for illustrative purposes in a simple scheduler.
    # The executor.py script itself handles the logic of processing tasks
    # from /Pending_Approval (or rather, from /Approved after they are checked).
    # If new tasks appear in /Pending_Approval, they should ideally be moved to /Approved
    # for the executor to pick up in its next run.
    # This monitor could potentially watch the directory for new files and trigger the executor.
    # For simplicity, we rely on the schedule.
    log_automation_event("Monitoring for new tasks. Executor runs on schedule.")

    # A more advanced approach would involve a file system watcher (e.g., watchdog library)
    # If new files are detected in PENDING_APPROVAL_DIR, trigger executor or move them to APPROVED_DIR.
    pass

def main():
    ensure_directories_exist()
    log_automation_event("Automation script started.")
    log_automation_event(f"Executor script: {EXECUTOR_SCRIPT}")
    log_automation_event(f"Execution interval: {SCHEDULE_INTERVAL_MINUTES} minutes")

    # Run the executor script once immediately on startup
    run_executor_script()

    # Schedule the executor script to run at the specified interval
    schedule.every(SCHEDULE_INTERVAL_MINUTES).minutes.do(run_executor_script)

    # You can also schedule the monitor if you want it to do something specific
    # schedule.every(SCHEDULE_INTERVAL_MINUTES).minutes.do(monitor_pending_approval)

    while True:
        schedule.run_pending()
        time.sleep(1) # Sleep for a bit to avoid busy-waiting

if __name__ == "__main__":
    # --- Setup Instructions ---
    # 1. Save this script as `automation.py` in the same directory as `executor.py`.
    # 2. Ensure `executor.py` has execute permissions: `chmod +x executor.py`.
    # 3. Install required libraries: `pip install schedule watchdog` (watchdog is optional for advanced monitoring).
    # 4. Run this script: `python3.13 automation.py`.
    # 5. For persistent execution, consider running it as a background service (e.g., using systemd or tmux).
    # 6. Ensure that the MCP clients used in `executor.py` are installed and configured correctly.
    # 7. The script assumes Python 3.13+. Adjust `python3.13` command if your Python executable is different.

    # Check if executor.py exists before starting the main loop
    if not pathlib.Path(EXECUTOR_SCRIPT).exists():
        error_msg = f"Error: {EXECUTOR_SCRIPT} not found. Please ensure it is in the same directory as this script and has execute permissions."
        print(error_msg)
        log_automation_event(error_msg, level="ERROR")
    else:
        main()
