
import os
import pathlib
from datetime import datetime

def update_dashboard():
    """
    Syncs /Dashboard.md with task folders automatically.
    Scans folders: /Pending_Approval, /In Progress, /Done.
    Lists tasks under sections: Pending / In Progress / Completed.
    Updates /Dashboard.md to reflect current tasks.
    Adds a timestamp of the last update at the top of the dashboard.
    """
    dashboard_path = pathlib.Path("Dashboard.md")
    base_dir = pathlib.Path(".")

    task_folders = {
        "Pending Approval": base_dir / "Pending_Approval",
        "In Progress": base_dir / "In Progress",
        "Completed": base_dir / "Done",
    }

    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dashboard_content = f"# AI Employee Vault Dashboard\n\nLast updated: {current_time}\n\n"

    for section_name, folder_path in task_folders.items():
        dashboard_content += f"## {section_name}\n\n"
        if folder_path.exists() and folder_path.is_dir():
            tasks = sorted([item.name for item in folder_path.iterdir() if item.is_file()])
            if tasks:
                for task in tasks:
                    dashboard_content += f"- {task}\n"
            else:
                dashboard_content += "No tasks found.\n"
        else:
            dashboard_content += "Folder does not exist.\n"
        dashboard_content += "\n"

    try:
        with open(dashboard_path, "w", encoding="utf-8") as f:
            f.write(dashboard_content)
        print(f"Successfully updated {dashboard_path}")
    except Exception as e:
        print(f"Error writing to {dashboard_path}: {e}")

if __name__ == "__main__":
    update_dashboard()
