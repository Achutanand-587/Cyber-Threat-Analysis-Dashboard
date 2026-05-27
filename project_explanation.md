# Cyber Threat Monitoring Dashboard: Project Analysis and Explanation

This document provides a comprehensive, structured explanation of the entire Cyber Threat Monitoring Dashboard project. The explanation is geared towards helping you deeply understand the project's logic, function by function and line by line. 

## Final Summary & Overall Flow of the Program

### High-Level Overview
The Cyber Threat Monitoring Dashboard is a desktop application built using Python and PyQt6. It acts as a simplified Security Information and Event Management (SIEM) tool. It monitors system resources (CPU/RAM), tracks file system changes (creation, modification, deletion) using the `watchdog` library, and simulates login attempts. All alerts and threats are logged into an SQLite database, and the user interface updates in real-time to display these threats, calculating a "Risk Score."

### Logical Flow
1. **Starting the Application (`main.py`)**: The program starts by creating a `DatabaseManager` to ensure the database and table exist. Then, it initializes the PyQt6 application and creates the main `CyberDashboardWindow`.
2. **Dashboard Initialization (`dashboard.py`)**: The dashboard sets up the User Interface (UI), including tables, graphs, progress bars, and labels. It applies a dark theme for a cyber-security aesthetic and loads existing logs from the database.
3. **Background Monitoring**:
   - Timers are started to periodically update the system resource usage (CPU/RAM) and a simulated "Live Threat Graph".
   - The user can select a folder to monitor. Once selected, a `FileMonitor` runs in the background using `watchdog`.
4. **Event Detection and Logging**:
   - **File Events**: When a file event occurs, the `FileMonitor` queues an alert. A timer in the dashboard regularly checks this queue and processes the alerts.
   - **Login Events**: The user can open a demo login page. Failed logins trigger a callback that sends an alert to the dashboard.
5. **Handling Threats**: When an alert is processed, the dashboard updates the risk score, inserts the threat into the SQLite database (`database.py`), logs it to a text file (`utils.py`), and updates the UI elements (alert box, logs table, risk score label).
6. **Exporting Data**: The user can export the stored logs from the database into a CSV file using the `pandas` library.

---

## Conceptual Insights

Before diving into the code, here are some key programming concepts used throughout the project:

- **Object-Oriented Programming (OOP)**: The project heavily relies on OOP. Different components are structured into classes (e.g., `CyberDashboardWindow`, `DatabaseManager`, `FileMonitor`). This encapsulates data and behavior, making the code organized and reusable.
- **Event-Driven Programming**: PyQt6 is an event-driven framework. The application waits for events (like a button click or a timer ticking) and executes specific functions (called "slots") connected to those events (called "signals").
- **Multithreading & Asynchronous Logic**: The `watchdog` library runs the file monitoring observer in a separate background thread so it doesn't freeze the main UI. However, UI updates must happen on the main thread, which is why a queue (`self.file_alert_queue`) and a `QTimer` are used to safely pass messages from the background thread to the UI thread.
- **Relational Databases (SQLite)**: SQLite is used for persistent storage. It allows you to store logs safely even when the application is closed and use SQL queries to fetch or count data.

---

## File-by-File Analysis

### 1. `main.py`
This is the entry point of the application. It ties the database and the UI together and starts the application loop.

#### Functions and Their Logic
*   **`main()`**: The core function that runs the app.
    *   **Inputs**: None.
    *   **Outputs**: None (starts the app loop).
    *   **Logic**: It initializes the database connection, ensures the table is created, starts the PyQt application, creates the main dashboard window, shows it, and enters the application's execution loop (`app.exec()`).

#### Line-by-Line Explanation
*   `1-3`: Comments explaining the file's purpose.
*   `5`: Imports `sys` to handle system-specific parameters and functions (like `sys.argv` and `sys.exit`).
*   `6`: Imports `QApplication` from PyQt6, which is required to run any PyQt GUI.
*   `8-9`: Imports `DatabaseManager` and `CyberDashboardWindow` from the other project files.
*   `12`: Defines the `main()` function.
*   `15`: Creates an instance of `DatabaseManager`.
*   `16`: Calls `create_table()` to ensure the SQLite database table exists before the app starts.
*   `19`: Creates the `QApplication` instance. `sys.argv` passes any command-line arguments to PyQt.
*   `22`: Creates the main `CyberDashboardWindow` object, passing the `database` instance to it so the dashboard can interact with the database.
*   `23`: Makes the window visible on the screen.
*   `26`: Starts the application's event loop. `app.exec()` blocks the script here while the GUI runs. `sys.exit()` ensures the Python script terminates cleanly when the app window is closed.
*   `30-31`: The standard Python idiom that ensures `main()` is only called if this script is executed directly (not imported as a module).

---

### 2. `database.py`
This file manages the SQLite database operations, keeping the database logic separated from the UI logic.

#### Functions and Their Logic
*   **`__init__(self)`**: Constructor for the `DatabaseManager`.
    *   **Logic**: Defines the folder and file name for the database (`database/threats.db`). It checks if the folder exists and creates it if it doesn't.
*   **`create_table(self)`**: Sets up the database schema.
    *   **Logic**: Connects to the database and runs a `CREATE TABLE IF NOT EXISTS` SQL query to make sure the `threat_logs` table is ready to accept data.
*   **`add_log(self, time, threat_type, message, risk_level)`**: Inserts a new threat.
    *   **Inputs**: The timestamp, type of threat, detailed message, and numeric risk level.
    *   **Logic**: Connects to the database, executes an `INSERT INTO` query with parameterized values (to prevent SQL injection), commits the transaction, and closes the connection.
*   **`get_latest_logs(self, limit=50)`**: Fetches recent logs to display in the UI.
    *   **Inputs**: `limit` (default 50) which determines how many rows to fetch.
    *   **Outputs**: A list of tuples containing the rows from the database.
    *   **Logic**: Executes a `SELECT` query ordered by `id DESC` (newest first) and limits the result.
*   **`count_logs(self)`**: Gets the total number of logs.
    *   **Outputs**: An integer representing the total count.
    *   **Logic**: Executes `SELECT COUNT(*)` to get the total number of rows.

#### Line-by-Line Explanation (Key lines)
*   `5-6`: Imports `os` for folder management and `sqlite3` for database operations.
*   `9`: Defines the `DatabaseManager` class.
*   `13-18`: In the `__init__`, it defines `self.database_folder` and `self.database_file`. `os.path.exists` checks if the folder is there, and `os.makedirs` creates it. This prevents errors if the user runs the app for the first time.
*   `22-23`: `sqlite3.connect` opens a connection to the `.db` file (creating it if it doesn't exist). `cursor()` creates an object to execute SQL commands.
*   `25-32`: The `execute()` method runs the SQL query. `AUTOINCREMENT` ensures every log gets a unique ID automatically.
*   `35`: `connection.commit()` saves the changes to the database.
*   `43-46`: In `add_log`, the `VALUES (?, ?, ?, ?)` syntax is crucial. It safely substitutes the variables into the query, protecting against SQL injection vulnerabilities.
*   `63`: `cursor.fetchall()` retrieves all rows resulting from the `SELECT` query as a list.

---

### 3. `utils.py`
This file holds small helper functions used across the project to prevent code duplication.

#### Functions and Their Logic
*   **`setup_logging()`**: Initializes the built-in Python `logging` module. It creates a `logs/` directory and configures logging to write to `logs/activity.log`.
*   **`get_current_time()`**:
    *   **Outputs**: A string representing the current time (e.g., "2023-10-27 14:30:00").
    *   **Logic**: Uses `datetime.now()` and formats it using `strftime()`.
*   **`write_log(message)`**: 
    *   **Inputs**: A string message.
    *   **Logic**: Writes the message to the `.log` file using `logging.info()` and prints it to the console for development debugging.
*   **`limit_risk_score(score)`**: 
    *   **Inputs**: A numeric score.
    *   **Outputs**: A numeric score capped at 100.
    *   **Logic**: A simple `if` condition to ensure the risk score never exceeds 100%.

#### Line-by-Line Explanation (Key lines)
*   `4-6`: Imports `logging` for text file logging, `os` for folder management, and `datetime` for timestamps.
*   `15-19`: `logging.basicConfig` configures how logs are written. `filename` sets the target file, `level=logging.INFO` means info-level messages and above are logged, and `format` dictates how each line in the log file looks.
*   `24`: `strftime("%Y-%m-%d %H:%M:%S")` formats the time into Year-Month-Day Hour:Minute:Second.

---

### 4. `monitors/file_monitor.py`
This script uses the `watchdog` library to monitor a specific folder for changes.

#### Functions and Their Logic
*   **`SimpleFileEventHandler` (Class)**: Inherits from `FileSystemEventHandler`. It defines what happens when file system events occur.
    *   **`on_created`, `on_deleted`, `on_modified`**: These are overridden methods. When an event happens, watchdog calls them. They all check if the event is for a file (`not event.is_directory`). If it is a file, they construct an alert message and send it to the dashboard using `self.dashboard_window.queue_file_alert()`.
*   **`FileMonitor` (Class)**: Manages the watchdog observer.
    *   **`start_monitoring(self, folder_path)`**: Starts observing the given folder. It first stops any existing observer. It creates the `SimpleFileEventHandler`, creates an `Observer`, schedules it for the `folder_path` (recursively, meaning it checks subfolders too), and starts the background thread (`self.observer.start()`).
    *   **`stop_monitoring(self)`**: Safely stops the background thread. `stop()` tells it to halt, and `join()` waits for the thread to completely finish before continuing.

#### Conceptual Insight: Threading
The `Observer` runs in a background thread. If it tried to update the UI directly (e.g., modifying a label in the dashboard), the application would crash because PyQt requires UI updates to happen only on the main thread. This is why it calls `queue_file_alert` (which just adds a string to a list) instead of directly calling `add_threat_log`.

---

### 5. `login_page.py`
Provides a simple demo login window to simulate failed login attempts.

#### Functions and Their Logic
*   **`__init__(self, failed_login_callback, parent=None)`**: Constructor. It receives a `failed_login_callback` function, which it will call when a login fails.
*   **`create_ui(self)`**: Builds the layout. It adds labels, input fields (`QLineEdit`), and a button (`QPushButton`). It connects the button click and the "Enter" key press to the `check_login` function.
*   **`apply_theme(self)`**: Applies CSS-like styling using `setStyleSheet()` to give the login page a dark, hacking-themed aesthetic.
*   **`check_login(self)`**: 
    *   **Logic**: It retrieves the username and password text. If the password matches `DEMO_PASSWORD` ("cyber123"), it shows a welcome message. If it's wrong, it shows an error message, clears the password field, constructs an alert message, and executes `self.failed_login_callback(message)` to send the alert back to the main dashboard.

#### Conceptual Insight: Callbacks
A callback is a function passed as an argument to another function or class. The `LoginPage` doesn't know about the database or the dashboard. It just knows it was given a function (`failed_login_callback`) to trigger when a login fails. This keeps the `LoginPage` decoupled and modular.

---

### 6. `dashboard.py`
This is the largest file and the core of the application. It creates the main UI, manages the state (risk score, active alerts), handles UI updates, and ties all other modules together.

#### Functions and Their Logic
*   **`__init__(self, database)`**: Initializes variables, creates the monitor objects, sets up logging, builds the UI, loads historical data from the database, and starts the real-time timers.
*   **`create_ui(self)`**: A massive function that constructs the UI layout. It uses a `QVBoxLayout` as the main container, adding a grid layout for stats, an `QHBoxLayout` for the graph and alert box, buttons, and finally the `QTableWidget` for the logs.
*   **`apply_dark_theme(self)`**: Uses `setStyleSheet` to extensively style all the PyQt widgets with a dark blue/green aesthetic.
*   **`start_timers(self)`**: Creates three `QTimer` objects. One for updating the graph, one for system stats (CPU/RAM), and one to check the file alert queue. They are set to trigger every 1000 milliseconds (1 second).
*   **`get_threat_color(self, threat_type)`**: A helper function that returns a specific hex color code based on the type of threat, ensuring visual consistency.
*   **`update_graph(self)`**: Simulates a live threat feed. It generates a random integer, appends it to `self.graph_values`, ensures the list only keeps the last 20 values, and updates the `pyqtgraph` line.
*   **`update_system_usage(self)`**: Uses the `psutil` library to read actual system CPU and RAM usage percentages and updates the progress bars and labels.
*   **`add_threat_log(self, threat_type, message, risk_points)`**: The core function for handling a new threat.
    *   **Logic**: It increases the risk score (capping it using `limit_risk_score`), increments active alerts, saves the log to the database and text file, formats an HTML string, and appends it to the `QTextEdit` alert box. It also triggers an update of the stats and the table.
*   **`update_stats(self)`**: Refreshes the top labels based on the current variables and database counts. Changes the risk score color to red if it exceeds 70.
*   **`load_logs_table(self)`**: Clears and populates the `QTableWidget` by fetching the latest logs from the database. It formats the colors based on the threat type.
*   **`record_failed_login(self, message)`**: This is the callback passed to the `LoginPage`. It simply calls `add_threat_log` with the specific parameters for a failed login.
*   **`open_login_page(self)`**: Creates and shows the `LoginPage` dialog.
*   **`choose_folder(self)`**: Opens a `QFileDialog` allowing the user to select a directory. Passes that path to the `FileMonitor` to start watching it.
*   **`queue_file_alert(self, message)`**: Appends a file alert to the list (called from the background watchdog thread).
*   **`check_file_alerts(self)`**: Runs every second on the main thread. It pops alerts from the queue and processes them using `add_threat_log`.
*   **`export_logs_to_csv(self)`**: 
    *   **Logic**: Fetches up to 500 logs from the database. It constructs a list of dictionaries, converts it to a Pandas DataFrame (`pd.DataFrame(data)`), and saves it to a file using `to_csv()`.
*   **`closeEvent(self, event)`**: An overridden PyQt method that triggers when the user tries to close the window. It ensures the `FileMonitor` thread is safely stopped before the app exits.

#### Key Conceptual Insight: PyQt Layouts
PyQt uses Layouts to arrange widgets dynamically so the app responds to window resizing.
- `QVBoxLayout`: Stacks widgets vertically.
- `QHBoxLayout`: Stacks widgets horizontally.
- `QGridLayout`: Places widgets in a grid (row, column).
In `create_ui()`, these layouts are nested inside each other to create the complex dashboard structure.
