
import os
import pathlib
import json
import subprocess
import schedule
import time
from datetime import datetime

# --- Configuration ---
BASE_DIR = pathlib.Path(__file__).parent.resolve()
LOGS_DIR = BASE_DIR / "data/Logs"
EXECUTOR_SCRIPT = BASE_DIR / "executor.py"

# Schedule execution interval (in minutes)
SCHEDULE_INTERVAL_MINUTES = 0.1  # roughly every 6 seconds


# --- Helper Functions ---
def ensure_log_directory():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)

def log_scheduler_event(message, level="INFO"):
    today_str = datetime.now().strftime("%Y-%m-%d")
    log_dir = LOGS_DIR / today_str
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file_path = log_dir / "scheduler.log"

    timestamp = datetime.now().isoformat()
    log_entry = f"[{timestamp}] [{level}] {message}"

    try:
        with open(log_file_path, "a") as f:
            f.write(log_entry + "\n")
    except Exception as e:
        print(f"Error writing to scheduler log file {log_file_path}: {e}")

def run_executor_task():
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Running executor...")
    log_scheduler_event(f"Starting execution of {EXECUTOR_SCRIPT}...")
    start_time = datetime.now()

    try:
        # Ensure executor.py has execute permissions (useful if script is newly created or modified)
        # This might fail if permissions are already set correctly or if not on a system that uses chmod extensively.
        try:
            subprocess.run(["chmod", "+x", EXECUTOR_SCRIPT], check=True, capture_output=True, text=True)
            log_scheduler_event(f"Ensured execute permissions for {EXECUTOR_SCRIPT}.")
        except FileNotFoundError:
            log_scheduler_event(f"Warning: 'chmod' command not found. Skipping permission setting.", level="WARNING")
        except subprocess.CalledProcessError as e:
            log_scheduler_event(f"Warning: Failed to set execute permissions for {EXECUTOR_SCRIPT}. Stderr: {e.stderr}", level="WARNING")
        except Exception as e:
            log_scheduler_event(f"Warning: An unexpected error occurred while trying to set permissions: {e}", level="WARNING")

        # Execute the executor.py script
        # capture_output=True and text=True will capture stdout and stderr
        result = subprocess.run([
            "python3.13", EXECUTOR_SCRIPT
        ], capture_output=True, text=True, check=False) # check=False to handle errors gracefully

        end_time = datetime.now()
        duration = end_time - start_time

        log_scheduler_event(f"{EXECUTOR_SCRIPT} finished in {duration}.")

        if result.returncode == 0:
            log_scheduler_event(f"{EXECUTOR_SCRIPT} completed successfully.")
            if result.stderr:
                # Log stderr as warning if return code is 0 but there's still stderr output
                log_scheduler_event(f"Executor reported non-fatal errors (stderr):\n{result.stderr}", level="WARNING")
        else:
            log_scheduler_event(f"{EXECUTOR_SCRIPT} failed with return code {result.returncode}", level="ERROR")
            # Log the stderr for detailed error analysis
            if result.stderr:
                log_scheduler_event(f"Error details (stderr):\n{result.stderr}", level="ERROR")
                # Optional: Send notification on error
                # send_notification(f"{EXECUTOR_SCRIPT} failed. Check logs.")
            else:
                log_scheduler_event("Executor failed, but no stderr output was captured.", level="ERROR")

        # Log stdout regardless of success or failure for context
        if result.stdout:
            log_scheduler_event(f"Executor stdout:\n{result.stdout}")

    except FileNotFoundError:
        end_time = datetime.now()
        duration = end_time - start_time
        error_msg = f"Error: {EXECUTOR_SCRIPT} not found. Please ensure it is in the correct directory and executable."
        log_scheduler_event(error_msg, level="ERROR")
        log_scheduler_event(f"Execution attempt of {EXECUTOR_SCRIPT} took {duration} (but failed to start).")
    except Exception as e:
        end_time = datetime.now()
        duration = end_time - start_time
        error_msg = f"An unexpected error occurred while trying to run {EXECUTOR_SCRIPT}: {e}"
        log_scheduler_event(error_msg, level="ERROR")
        log_scheduler_event(f"Execution attempt of {EXECUTOR_SCRIPT} took {duration} (but encountered an unexpected error).")

def main():
    ensure_log_directory()
    log_scheduler_event("Scheduler script started.")
    log_scheduler_event(f"Executor script to run: {EXECUTOR_SCRIPT}")
    log_scheduler_event(f"Execution interval: {SCHEDULE_INTERVAL_MINUTES} minutes")

    # Run the task once immediately on startup
    run_executor_task()

    # Schedule the task to run at the specified interval
    schedule.every(SCHEDULE_INTERVAL_MINUTES).minutes.do(run_executor_task)

    log_scheduler_event("Scheduler is now running and will execute the task periodically.")

    while True:
        schedule.run_pending()
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Scheduler alive")
        time.sleep(1) # Sleep for a bit to avoid busy-waiting and reduce CPU usage

if __name__ == "__main__":
    # --- Setup Instructions ---
    # 1. Save this script as `run_scheduler.py` in the same directory as `executor.py`.
    # 2. Ensure `executor.py` exists and has execute permissions (`chmod +x executor.py`).
    # 3. Install required libraries: `pip install schedule`.
    # 4. Run this script using Python 3.13+: `python3.13 run_scheduler.py`.
    # 5. For persistent execution, consider running it as a background service (e.g., using systemd or tmux).
    # 6. The script assumes Python 3.13+. Adjust `python3.13` command if your Python executable is different.

    # Check if executor.py exists before starting the main loop
    if not pathlib.Path(EXECUTOR_SCRIPT).exists():
        error_msg = f"Error: {EXECUTOR_SCRIPT} not found. Please ensure it is in the same directory as this script."
        print(error_msg)
        log_scheduler_event(error_msg, level="ERROR")
    else:
        main()
