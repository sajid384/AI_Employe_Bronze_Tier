import json
from pathlib import Path
from datetime import datetime

APPROVED_DIR = Path("data/Approved")
DONE_DIR = Path("data/Done")
LOGS_DIR = Path("data/Logs")
DASHBOARD_FILE = Path("Dashboard.md")

COMPANY_HANDBOOK_APPROVED_ACTIONS = ["email", "payment", "post", "file move", "execute_plan"]

def log_action(task, status="Approved"):
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / f"{datetime.now().strftime('%Y-%m-%d')}_actions.json"
    logs = []
    if log_file.exists():
        with open(log_file) as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    logs.append({"task_id": task.get("task_id"), "action": task.get("action_type"), "status": status, "timestamp": datetime.now().isoformat()})
    with open(log_file, "w") as f:
        json.dump(logs, f, indent=4)

def execute_task(task):
    action_type = task.get("action_type")
    if action_type not in COMPANY_HANDBOOK_APPROVED_ACTIONS:
        print(f"Action type '{action_type}' not approved. Skipping.")
        log_action(task, "Rejected")
        return False

    print(f"Executing task {task.get('task_id')} - {action_type}")
    # Simulate action
    log_action(task, "Success")
    return True

def main():
    DONE_DIR.mkdir(parents=True, exist_ok=True)
    completed = []

    for task_file in APPROVED_DIR.glob("*.json"):
        with open(task_file) as f:
            task = json.load(f)
        success = execute_task(task)
        if success:
            task_file.rename(DONE_DIR / task_file.name)
            completed.append(f"{task.get('subject')} ({task.get('action_type')})")

    # Update dashboard
    with open(DASHBOARD_FILE, "a") as f:
        f.write(f"## Completed Tasks - {datetime.now().strftime('%Y-%m-%d')}\n")
        if not completed:
            f.write("No tasks completed today.\n")
        else:
            for c in completed:
                f.write(f"- {c}\n")
        f.write("\n")

if __name__ == "__main__":
    main()