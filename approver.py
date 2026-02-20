import json
import pathlib

PLANS_DIR = pathlib.Path("data/Plans")
APPROVED_DIR = pathlib.Path("data/Approved")

def scan_plans_and_get_approval():
    for plan_file in PLANS_DIR.glob("*_plan.json"):
        print(f"Found plan: {plan_file.name}")

        approval = input("Approve this plan? (y/n): ").lower()
        if approval != "y":
            print("Skipped.")
            continue

        with open(plan_file, "r") as f:
            plan_data = json.load(f)

        create_executable_task(plan_data, plan_file)

def create_executable_task(plan_data, plan_file):

    APPROVED_DIR.mkdir(parents=True, exist_ok=True)

    filename = plan_data["planFor"]

    # 🔑 EXTRACT REAL ACTION
    action_type = plan_data["metadata"]["action_type"]
    parameters = plan_data["metadata"]["parameters"]

    approved_task = {
        "task_id": filename,
        "description": f"Execute {action_type} task",
        "action_type": action_type,
        "parameters": parameters
    }

    approved_path = APPROVED_DIR / f"{filename}.json"

    with open(approved_path, "w") as f:
        json.dump(approved_task, f, indent=4)

    print(f"Created approved task at: {approved_path}")

    plan_file.unlink()

def main():
    scan_plans_and_get_approval()

if __name__ == "__main__":
    main()