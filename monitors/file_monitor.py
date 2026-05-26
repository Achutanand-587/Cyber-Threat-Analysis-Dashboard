# file_monitor.py
# This file uses watchdog to monitor file changes in a selected folder.
# It detects created, deleted, and modified files.

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer


class SimpleFileEventHandler(FileSystemEventHandler):
    # This class receives file change events from watchdog.
    def __init__(self, dashboard_window):
        self.dashboard_window = dashboard_window

    def on_created(self, event):
        # Ignore folder events and only check files.
        if not event.is_directory:
            self.dashboard_window.queue_file_alert("File created: " + event.src_path)

    def on_deleted(self, event):
        # Ignore folder events and only check files.
        if not event.is_directory:
            self.dashboard_window.queue_file_alert("File deleted: " + event.src_path)

    def on_modified(self, event):
        # Ignore folder events and only check files.
        if not event.is_directory:
            self.dashboard_window.queue_file_alert("File modified: " + event.src_path)


class FileMonitor:
    # This class starts and stops the watchdog observer.
    def __init__(self, dashboard_window):
        self.dashboard_window = dashboard_window
        self.observer = None

    def start_monitoring(self, folder_path):
        # Stop old observer before starting a new one.
        self.stop_monitoring()

        # Create event handler and observer.
        event_handler = SimpleFileEventHandler(self.dashboard_window)
        self.observer = Observer()
        self.observer.schedule(event_handler, folder_path, recursive=True)

        # Start monitoring in background thread created by watchdog.
        self.observer.start()

    def stop_monitoring(self):
        # Stop observer if it is already running.
        if self.observer is not None:
            self.observer.stop()
            self.observer.join()
            self.observer = None
