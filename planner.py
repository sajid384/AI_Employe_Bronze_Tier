import os
import shutil
import json
from pathlib import Path

# ---------------- MOCK TASK SYSTEM ---------------- #

current_tasks = {}
next_task_id = 1

def TaskCreate(subject, description, activeForm, action_type, params):
    global next_task_id
    task_id = str(next_task_id)
    current_tasks[task_id] = {
        "task_id": task_id,
        "subject": subject,
        "description": description,
        "status": "pending",
        "activeForm": activeForm,
        "owner": None,
        "action_type": action_type,
        "parameters": params
    }
    next_task_id += 1
    print(f"Task created: {subject} (ID: {task_id})")
    return {"taskId": task_id}

def TaskUpdate(taskId, status=None, owner=None):
    task = current_tasks.get(taskId)
    if task:
        if status:
            task["status"] = status
        if owner:
            task["owner"] = owner
        print(f"Task updated: ID {taskId}, Status: {task['status']}")
        return {"result": "success"}
    return {"result": "failure"}

# ---------------- PLANNER ---------------- #

class Planner:

    def __init__(self, needs_action_folder, plans_folder):
        self.needs_action_folder = Path(needs_action_folder)
        self.plans_folder = Path(plans_folder)
        self.needs_action_folder.mkdir(parents=True, exist_ok=True)
        self.plans_folder.mkdir(parents=True, exist_ok=True)

    def process_files(self):
        print(f"Checking folder: {self.needs_action_folder}")
        for file in self.needs_action_folder.glob("*"):
            if file.suffix in [".json", ".md"]:
                self.create_plan(file)

    def create_plan(self, file_path):
        filename = file_path.stem
        plan_file = self.plans_folder / f"{filename}_plan.json"

        # Read metadata
        try:
            if file_path.suffix == ".json":
                with open(file_path, "r") as f:
                    metadata = json.load(f)
            else:
                with open(file_path, "r") as f:
                    metadata = {"content": f.read()}
        except Exception:
            metadata = {"content": "No metadata"}

        # Create plan JSON
        plan_data = {
            "planFor": filename,
            "originalFile": str(file_path),
            "metadata": metadata,
            "steps": ["Analyze task", "Prepare action", "Execute action"],
            "approvals": {"userApproval": False},
            "task": {
                "subject": f"Implement plan for {filename}",
                "description": f"Execute task for {filename}",
                "action_type": "execute_plan",
                "parameters": metadata
            }
        }

        with open(plan_file, "w") as f:
            json.dump(plan_data, f, indent=4)
        print(f"Created plan JSON: {plan_file}")

        # Move original to Plans folder (avoid overwrite)
        dest = self.plans_folder / file_path.name
        if dest.exists():
            dest.unlink()
        shutil.move(str(file_path), str(dest))

        # Create task
        t = plan_data["task"]
        task_result = TaskCreate(
            subject=t["subject"],
            description=t["description"],
            activeForm=f"Planning for {filename}",
            action_type=t["action_type"],
            params=t["parameters"]
        )
        TaskUpdate(task_result["taskId"], status="in_progress", owner="planner")

# ---------------- RUN ---------------- #

if __name__ == "__main__":
    planner = Planner("data/Needs_Action", "data/Plans")
    planner.process_files()