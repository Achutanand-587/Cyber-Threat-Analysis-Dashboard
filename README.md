# Cyber Threat Monitoring Dashboard

This is a beginner-friendly Python project for a demo SOC style cyber threat dashboard.
It is made for education and demo purposes only. It does not perform real hacking,
real malware detection, or real security monitoring.

## Features

- Dark PyQt6 dashboard
- Live threat graph using PyQtGraph
- Separate demo login page with password check
- File activity monitor using watchdog
- SQLite database logs
- Activity log file
- CSV export using pandas

## Installation

Run these commands in terminal:

```bash
pip install PyQt6
pip install pyqtgraph
pip install psutil
pip install watchdog
pip install pandas
```

## How To Run

Go inside the project folder:

```bash
cd CyberDashboard
```

Run the main file:

```bash
python main.py
```

## Demo Login

Open the login page from the dashboard using the `Open Login Page` button.

- Correct password: `cyber123`
- Correct login result: shows `Welcome`
- Wrong login result: records a failed login in the dashboard logs

## Folder Structure

```text
CyberDashboard/
|-- main.py
|-- dashboard.py
|-- login_page.py
|-- database.py
|-- utils.py
|
|-- monitors/
|   |-- __init__.py
|   `-- file_monitor.py
|
|-- logs/
|   `-- activity.log
|
`-- database/
    `-- threats.db
```

The `threats.db` file is created automatically when the program runs.

## File Explanation

- `main.py` starts the application.
- `dashboard.py` contains the PyQt6 window and dashboard design.
- `login_page.py` contains the demo login page.
- `database.py` contains simple SQLite functions.
- `utils.py` contains helper functions for time, logging, and risk score.
- `file_monitor.py` monitors a selected folder for file changes.

## Simple Risk Score Logic

- Failed login: +5
- File activity: +3
- Maximum score: 100
- If score is above 70, the dashboard shows `HIGH RISK DETECTED`.

## Future Improvements

- Add charts for different threat types
- Add date filter for logs
- Add clear logs button
- Add email alert demo
