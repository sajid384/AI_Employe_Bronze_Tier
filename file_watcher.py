
import time
import os
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class NewFileHandler(FileSystemEventHandler):
    def __init__(self, watch_folder, action_folder):
        super().__init__()
        self.watch_folder = watch_folder
        self.action_folder = action_folder

    def on_created(self, event):
        if not event.is_directory:
            print(f"New file detected: {event.src_path}")
            file_path = event.src_path
            file_name = os.path.basename(file_path)

            # Move file to Needs_Action folder
            destination_path = os.path.join(self.action_folder, file_name)
            shutil.move(file_path, destination_path)
            print(f"Moved file to: {destination_path}")

            # Create .md metadata file
            metadata_filename = f"{os.path.splitext(file_name)[0]}.md"
            metadata_path = os.path.join(self.action_folder, metadata_filename)
            with open(metadata_path, "w") as f:
                f.write(f"# Metadata for {file_name}\n\n")
                f.write(f"Status: Pending\n")
            print(f"Created metadata file: {metadata_path}")

if __name__ == "__main__":
    watch_folder = "Inbox"  # Folder to watch
    action_folder = "Needs_Action"  # Folder to move files to and create metadata

    # Create folders if they dont exist
    os.makedirs(watch_folder, exist_ok=True)
    os.makedirs(action_folder, exist_ok=True)

    event_handler = NewFileHandler(watch_folder, action_folder)
    observer = Observer()
    observer.schedule(event_handler, watch_folder, recursive=False)
    observer.start()

    print(f"Started watching folder: {watch_folder}")

    try:
        while True:
            time.sleep(10)  # Check every 10 seconds
    except KeyboardInterrupt:
        observer.stop()
        print("Stopped watching folder.")

    observer.join()

