# Cyber Threat Monitoring Dashboard

This is a beginner-friendly Python project for a fake SOC style cyber threat dashboard.
It is made for education and demo purposes only. It does not perform real hacking,
real malware detection, or real security monitoring.

## Features

- Dark PyQt6 dashboard
- Live threat graph using PyQtGraph
- Fake failed login monitor
- Simple phishing URL scanner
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

## Folder Structure

```text
CyberDashboard/
│
├── main.py
├── dashboard.py
├── database.py
├── utils.py
│
├── monitors/
│   ├── __init__.py
│   ├── login_monitor.py
│   ├── file_monitor.py
│   └── url_scanner.py
│
├── logs/
│   └── activity.log
│
└── database/
    └── threats.db
```

The `threats.db` file is created automatically when the program runs.

## File Explanation

- `main.py` starts the application.
- `dashboard.py` contains the PyQt6 window and dashboard design.
- `database.py` contains simple SQLite functions.
- `utils.py` contains helper functions for time, logging, and risk score.
- `login_monitor.py` creates fake failed login attempts.
- `url_scanner.py` checks URLs for suspicious words.
- `file_monitor.py` monitors a selected folder for file changes.

## Simple Risk Score Logic

- Failed login: +5
- Suspicious URL: +10
- File activity: +3
- Maximum score: 100
- If score is above 70, the dashboard shows `HIGH RISK DETECTED`.

## Future Improvements

- Add login page
- Add charts for different threat types
- Add date filter for logs
- Add clear logs button
- Add better phishing URL rules
- Add email alert demo
