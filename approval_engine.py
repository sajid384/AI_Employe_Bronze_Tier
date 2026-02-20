
import os
import time
import shutil

class ApprovalEngine:
    def __init__(self, pending_approval_folder, approved_folder, plans_folder):
        self.pending_approval_folder = pending_approval_folder
        self.approved_folder = approved_folder
        self.plans_folder = plans_folder

        # Ensure folders exist
        os.makedirs(self.pending_approval_folder, exist_ok=True)
        os.makedirs(self.approved_folder, exist_ok=True)
        os.makedirs(self.plans_folder, exist_ok=True) # Ensure plans folder exists

    def check_for_approvals(self):
        print(f"Checking for tasks requiring approval...")
        # Check files in the Plans folder that might require approval
        for plan_filename in os.listdir(self.plans_folder):
            if plan_filename.endswith("_plan.md"):
                plan_path = os.path.join(self.plans_folder, plan_filename)

                # Read the plan file to check for keywords
                with open(plan_path, 'r') as f:
                    plan_content = f.read()

                requires_approval = False
                if "send/pay/post" in plan_content or "send, pay, or post" in plan_content or "send, pay, post" in plan_content:
                    requires_approval = True

                if requires_approval:
                    approval_filename = f"approval_{plan_filename}"
                    approval_path = os.path.join(self.pending_approval_folder, approval_filename)

                    # Copy the plan to pending approval if it doesn't exist there
                    if not os.path.exists(approval_path):
                        shutil.copy(plan_path, approval_path)
                        print(f"Approval requested for: {plan_filename}. Copied to: {approval_path}")
                    else:
                        print(f"Approval for {plan_filename} already pending.")

    def monitor_approvals(self):
        print(f"Monitoring for approved tasks...")
        while True:
            for approval_filename in os.listdir(self.pending_approval_folder):
                if approval_filename.startswith("approval_") and approval_filename.endswith("_plan.md"):
                    pending_approval_path = os.path.join(self.pending_approval_folder, approval_filename)
                    approved_path = os.path.join(self.approved_folder, approval_filename.replace("approval_", ""))

                    # Check if the corresponding approved file exists
                    if os.path.exists(approved_path):
                        print(f"Task approved: {approval_filename.replace('approval_', '')}")
                        # Optionally, move the original plan file from pending approval to approved
                        shutil.move(pending_approval_path, self.approved_folder)
                        print(f"Moved from pending approval to approved: {pending_approval_path}")
                        # Here you would typically trigger the next step in the workflow
                        # For now, we just print a message.
            time.sleep(10) # Check every 10 seconds

if __name__ == "__main__":
    pending_approval_folder = "Pending_Approval"
    approved_folder = "Approved"
    plans_folder = "Plans"

    approval_engine = ApprovalEngine(pending_approval_folder, approved_folder, plans_folder)

    # Initial check for any pending approvals when the script starts
    approval_engine.check_for_approvals()

    # Continuously monitor for approvals
    try:
        approval_engine.monitor_approvals()
    except KeyboardInterrupt:
        print("Stopped approval monitoring.")

