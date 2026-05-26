# dashboard.py
# This file contains the main PyQt6 dashboard window.
# The UI is kept simple so it can be explained easily in viva.

import os
import random

import pandas as pd
import psutil
import pyqtgraph as pg
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from monitors.file_monitor import FileMonitor
from monitors.login_monitor import LoginMonitor
from monitors.url_scanner import URLScanner
from utils import get_current_time, limit_risk_score, setup_logging, write_log


class CyberDashboardWindow(QMainWindow):
    # This class creates the main dashboard window.
    def __init__(self, database):
        super().__init__()

        # Basic variables used in the dashboard.
        self.database = database
        self.risk_score = 0
        self.active_alerts = 0
        self.graph_values = []
        self.file_alert_queue = []

        # Create monitor objects.
        self.login_monitor = LoginMonitor()
        self.url_scanner = URLScanner()
        self.file_monitor = FileMonitor(self)

        # Start logging system.
        setup_logging()

        # Create the window and dashboard widgets.
        self.setWindowTitle("Cyber Threat Monitoring Dashboard")
        self.setFixedSize(1100, 720)
        self.create_ui()
        self.apply_dark_theme()
        self.load_logs_table()

        # Start timers for live updates.
        self.start_timers()

    def create_ui(self):
        # Main widget and main layout.
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        main_widget.setLayout(main_layout)
        self.setCentralWidget(main_widget)

        # Title label.
        self.title_label = QLabel("Cyber Threat Monitoring Dashboard")
        self.title_label.setObjectName("TitleLabel")
        main_layout.addWidget(self.title_label)

        # Create top dashboard stats.
        stats_layout = QGridLayout()
        main_layout.addLayout(stats_layout)

        self.total_threats_label = QLabel("Total Threats: 0")
        self.risk_score_label = QLabel("Risk Score: 0")
        self.cpu_label = QLabel("CPU Usage")
        self.ram_label = QLabel("RAM Usage")
        self.alerts_label = QLabel("Active Alerts: 0")

        self.cpu_bar = QProgressBar()
        self.ram_bar = QProgressBar()

        stats_layout.addWidget(self.total_threats_label, 0, 0)
        stats_layout.addWidget(self.risk_score_label, 0, 1)
        stats_layout.addWidget(self.alerts_label, 0, 2)
        stats_layout.addWidget(self.cpu_label, 1, 0)
        stats_layout.addWidget(self.cpu_bar, 1, 1)
        stats_layout.addWidget(self.ram_label, 2, 0)
        stats_layout.addWidget(self.ram_bar, 2, 1)

        # Create graph and alerts in one row.
        middle_layout = QHBoxLayout()
        main_layout.addLayout(middle_layout)

        self.graph_widget = pg.PlotWidget()
        self.graph_widget.setTitle("Live Threat Graph")
        self.graph_widget.setLabel("left", "Threat Value")
        self.graph_widget.setLabel("bottom", "Last 20 Seconds")
        self.graph_widget.showGrid(x=True, y=True)
        self.graph_line = self.graph_widget.plot([], [], pen=pg.mkPen("#00ff88", width=3))
        middle_layout.addWidget(self.graph_widget, 2)

        self.alert_box = QTextEdit()
        self.alert_box.setReadOnly(True)
        self.alert_box.setPlaceholderText("Latest alerts will appear here...")
        middle_layout.addWidget(self.alert_box, 1)

        # Create URL scanner area.
        url_layout = QHBoxLayout()
        main_layout.addLayout(url_layout)

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Enter URL to scan")
        self.scan_button = QPushButton("Scan URL")
        self.fake_login_button = QPushButton("Generate Failed Login")
        self.stop_login_button = QPushButton("Stop Alerts")
        self.folder_button = QPushButton("Monitor Folder")
        self.export_button = QPushButton("Export Logs CSV")

        url_layout.addWidget(self.url_input)
        url_layout.addWidget(self.scan_button)
        url_layout.addWidget(self.fake_login_button)
        url_layout.addWidget(self.stop_login_button)
        url_layout.addWidget(self.folder_button)
        url_layout.addWidget(self.export_button)

        # Create threat logs table.
        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(4)
        self.logs_table.setHorizontalHeaderLabels(["Time", "Threat Type", "Message", "Risk"])
        self.logs_table.setColumnWidth(0, 160)
        self.logs_table.setColumnWidth(1, 140)
        self.logs_table.setColumnWidth(2, 620)
        self.logs_table.setColumnWidth(3, 80)
        main_layout.addWidget(self.logs_table)

        # Connect buttons with functions.
        self.scan_button.clicked.connect(self.scan_url)
        self.fake_login_button.clicked.connect(self.start_failed_login_demo)
        self.stop_login_button.clicked.connect(self.stop_failed_login_demo)
        self.folder_button.clicked.connect(self.choose_folder)
        self.export_button.clicked.connect(self.export_logs_to_csv)

    def apply_dark_theme(self):
        # Simple dark theme using Qt stylesheet.
        self.setStyleSheet("""
            QMainWindow {
                background-color: #111827;
            }

            QLabel {
                color: #e5e7eb;
                font-size: 15px;
                padding: 8px;
                background-color: #1f2937;
                border: 1px solid #374151;
            }

            QLabel#TitleLabel {
                font-size: 26px;
                font-weight: bold;
                color: #00ff88;
                background-color: #0b1220;
                border: 1px solid #00aa66;
            }

            QPushButton {
                background-color: #00aa66;
                color: white;
                padding: 8px;
                font-size: 14px;
                border: none;
            }

            QPushButton:hover {
                background-color: #008855;
            }

            QLineEdit {
                background-color: #0b1220;
                color: #ffffff;
                padding: 8px;
                border: 1px solid #00aa66;
            }

            QTextEdit {
                background-color: #0b1220;
                color: #00ff88;
                border: 1px solid #374151;
                font-size: 13px;
            }

            QTableWidget {
                background-color: #0b1220;
                color: #e5e7eb;
                gridline-color: #374151;
                border: 1px solid #374151;
            }

            QHeaderView::section {
                background-color: #1f2937;
                color: #00ff88;
                padding: 6px;
                border: 1px solid #374151;
            }

            QProgressBar {
                background-color: #0b1220;
                color: white;
                border: 1px solid #374151;
                text-align: center;
            }

            QProgressBar::chunk {
                background-color: #00aa66;
            }
        """)

        # Set graph colors to match the dashboard.
        self.graph_widget.setBackground("#0b1220")
        self.graph_widget.getAxis("left").setTextPen("#e5e7eb")
        self.graph_widget.getAxis("bottom").setTextPen("#e5e7eb")

    def start_timers(self):
        # Timer for graph update every 1 second.
        self.graph_timer = QTimer()
        self.graph_timer.timeout.connect(self.update_graph)
        self.graph_timer.start(1000)

        # Timer for system CPU and RAM update.
        self.system_timer = QTimer()
        self.system_timer.timeout.connect(self.update_system_usage)
        self.system_timer.start(1000)

        # Timer checks file alerts collected from watchdog.
        self.file_alert_timer = QTimer()
        self.file_alert_timer.timeout.connect(self.check_file_alerts)
        self.file_alert_timer.start(1000)

        # Timer for repeated failed login demo.
        self.login_timer = QTimer()
        self.login_timer.timeout.connect(self.create_failed_login)

        # Timer for fake automatic threats every few seconds.
        self.fake_threat_timer = QTimer()
        self.fake_threat_timer.timeout.connect(self.generate_sample_threat)
        self.fake_threat_timer.start(5000)

    def get_threat_color(self, threat_type):
        # Return different color for different analysis output.
        if threat_type == "Phishing URL":
            return "#ff5555"
        elif threat_type == "Failed Login":
            return "#ffb020"
        elif threat_type == "File Activity":
            return "#55aaff"
        elif threat_type == "Suspicious Activity":
            return "#d070ff"
        else:
            return "#00ff88"

    def update_graph(self):
        # Generate a random threat value for the graph.
        threat_value = random.randint(0, 20)
        self.graph_values.append(threat_value)

        # Keep only latest 20 values.
        if len(self.graph_values) > 20:
            self.graph_values.pop(0)

        # Update graph line.
        x_values = list(range(len(self.graph_values)))
        self.graph_line.setData(x_values, self.graph_values)

    def update_system_usage(self):
        # Get current CPU and RAM usage using psutil.
        cpu_percent = int(psutil.cpu_percent())
        ram_percent = int(psutil.virtual_memory().percent)

        self.cpu_bar.setValue(cpu_percent)
        self.ram_bar.setValue(ram_percent)

        self.cpu_label.setText("CPU Usage: " + str(cpu_percent) + "%")
        self.ram_label.setText("RAM Usage: " + str(ram_percent) + "%")

    def add_threat_log(self, threat_type, message, risk_points):
        # Increase risk score using very simple logic.
        self.risk_score = self.risk_score + risk_points
        self.risk_score = limit_risk_score(self.risk_score)

        # Increase active alert count.
        self.active_alerts = self.active_alerts + 1

        # Save threat in SQLite database.
        current_time = get_current_time()
        self.database.add_log(current_time, threat_type, message, risk_points)

        # Save message in activity.log file.
        write_log(threat_type + " - " + message)

        # Show alert in the alerts panel.
        alert_color = self.get_threat_color(threat_type)
        alert_text = current_time + " | " + threat_type + " | " + message
        self.alert_box.append("<span style='color:" + alert_color + ";'>" + alert_text + "</span>")

        # Show high risk message when risk becomes high.
        if self.risk_score > 70:
            self.alert_box.append("<span style='color:#ff3333;'>HIGH RISK DETECTED</span>")

        # Refresh labels and table.
        self.update_stats()
        self.load_logs_table()

    def update_stats(self):
        # Update top dashboard labels.
        total_threats = self.database.count_logs()

        self.total_threats_label.setText("Total Threats: " + str(total_threats))
        self.risk_score_label.setText("Risk Score: " + str(self.risk_score))
        self.alerts_label.setText("Active Alerts: " + str(self.active_alerts))

        # Change risk label color if risk is high.
        if self.risk_score > 70:
            self.risk_score_label.setStyleSheet("color: #ff5555;")
        else:
            self.risk_score_label.setStyleSheet("color: #00ff88;")

    def load_logs_table(self):
        # Load latest logs from database and show them in the table.
        rows = self.database.get_latest_logs()
        self.logs_table.setRowCount(len(rows))

        row_number = 0
        for row in rows:
            threat_color = QColor(self.get_threat_color(str(row[1])))

            time_item = QTableWidgetItem(str(row[0]))
            type_item = QTableWidgetItem(str(row[1]))
            message_item = QTableWidgetItem(str(row[2]))
            risk_item = QTableWidgetItem(str(row[3]))

            time_item.setForeground(threat_color)
            type_item.setForeground(threat_color)
            message_item.setForeground(threat_color)
            risk_item.setForeground(threat_color)

            self.logs_table.setItem(row_number, 0, time_item)
            self.logs_table.setItem(row_number, 1, type_item)
            self.logs_table.setItem(row_number, 2, message_item)
            self.logs_table.setItem(row_number, 3, risk_item)
            row_number = row_number + 1

        self.update_stats()

    def scan_url(self):
        # Get URL text from input box.
        url = self.url_input.text().strip()

        if url == "":
            self.alert_box.append("Please enter a URL first.")
            return

        # Scan URL using simple URLScanner class.
        is_suspicious, result_message = self.url_scanner.scan_url(url)

        if is_suspicious:
            message = "Phishing URL found: " + url + " (" + result_message + ")"
            self.add_threat_log("Phishing URL", message, 10)
        else:
            self.alert_box.append("URL looks safe: " + url)
            write_log("Safe URL checked - " + url)

        self.url_input.clear()

    def create_failed_login(self):
        # Create a fake failed login alert.
        message = self.login_monitor.generate_failed_login()
        self.add_threat_log("Failed Login", message, 5)

    def start_failed_login_demo(self):
        # Start repeated failed login demo every 2 seconds.
        if not self.login_timer.isActive():
            self.login_timer.start(2000)
            self.alert_box.append("<span style='color:#ffb020;'>Failed login demo started.</span>")

        # Restart automatic sample threats if they were stopped.
        if not self.fake_threat_timer.isActive():
            self.fake_threat_timer.start(5000)

        # Also create one alert immediately.
        self.create_failed_login()

    def stop_failed_login_demo(self):
        # Stop repeated failed login demo.
        if self.login_timer.isActive():
            self.login_timer.stop()

        # Stop automatic sample threats also.
        # This prevents repeated Suspicious Activity messages.
        if self.fake_threat_timer.isActive():
            self.fake_threat_timer.stop()

        self.alert_box.append("<span style='color:#00ff88;'>Automatic demo alerts stopped.</span>")

    def generate_sample_threat(self):
        # Randomly generate a sample threat for demo purpose.
        random_number = random.randint(1, 3)

        if random_number == 1:
            self.create_failed_login()
        elif random_number == 2:
            self.add_threat_log("Suspicious Activity", "Multiple password attempts detected", 5)
        else:
            self.add_threat_log("File Activity", "Demo file modification alert", 3)

    def choose_folder(self):
        # Open folder selection dialog.
        folder_path = QFileDialog.getExistingDirectory(self, "Select Folder to Monitor")

        if folder_path:
            self.file_monitor.start_monitoring(folder_path)
            self.alert_box.append("Started monitoring folder: " + folder_path)
            write_log("Started monitoring folder - " + folder_path)

    def add_file_alert(self, message):
        # Add file activity alert from watchdog.
        self.add_threat_log("File Activity", message, 3)

    def queue_file_alert(self, message):
        # Watchdog runs in background, so first store the alert in a list.
        self.file_alert_queue.append(message)

    def check_file_alerts(self):
        # Show file alerts one by one from the queue.
        while len(self.file_alert_queue) > 0:
            message = self.file_alert_queue.pop(0)
            self.add_file_alert(message)

    def export_logs_to_csv(self):
        # Export database logs to a CSV file using pandas.
        rows = self.database.get_latest_logs(500)

        if len(rows) == 0:
            self.alert_box.append("No logs to export.")
            return

        data = []
        for row in rows:
            data.append({
                "time": row[0],
                "threat_type": row[1],
                "message": row[2],
                "risk_level": row[3]
            })

        logs_dataframe = pd.DataFrame(data)
        file_path = os.path.join("logs", "exported_logs.csv")
        logs_dataframe.to_csv(file_path, index=False)

        self.alert_box.append("Logs exported to " + file_path)
        write_log("Logs exported to CSV")

    def closeEvent(self, event):
        # Stop file monitor when dashboard is closed.
        self.file_monitor.stop_monitoring()
        event.accept()
