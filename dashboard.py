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
    QHeaderView,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QProgressBar,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from monitors.file_monitor import FileMonitor
from login_page import LoginPage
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
        self.login_page = None

        # Create monitor objects.
        self.file_monitor = FileMonitor(self)

        # Start logging system.
        setup_logging()

        # Create the window and dashboard widgets.
        self.setWindowTitle("Cyber Threat Monitoring Dashboard")
        self.setMinimumSize(1000, 650)
        self.resize(1100, 760)
        self.create_ui()
        self.apply_dark_theme()
        self.load_logs_table()

        # Start timers for live updates.
        self.start_timers()

    def create_ui(self):
        # Main widget and main layout.
        main_widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(8)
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
        self.graph_widget.setMinimumHeight(180)
        self.graph_widget.setMaximumHeight(220)
        middle_layout.addWidget(self.graph_widget, 2)

        self.alert_box = QTextEdit()
        self.alert_box.setReadOnly(True)
        self.alert_box.setPlaceholderText("Latest alerts will appear here...")
        self.alert_box.setMinimumHeight(180)
        self.alert_box.setMaximumHeight(220)
        middle_layout.addWidget(self.alert_box, 1)

        # Create action buttons.
        button_layout = QHBoxLayout()
        main_layout.addLayout(button_layout)

        self.login_page_button = QPushButton("Open Login Page")
        self.folder_button = QPushButton("Monitor Folder")
        self.export_button = QPushButton("Export Logs CSV")

        button_layout.addWidget(self.login_page_button)
        button_layout.addWidget(self.folder_button)
        button_layout.addWidget(self.export_button)

        # Create threat logs table.
        self.logs_table = QTableWidget()
        self.logs_table.setMinimumHeight(260)
        self.logs_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.logs_table.setColumnCount(4)
        self.logs_table.setHorizontalHeaderLabels(["Time", "Threat Type", "Message", "Risk"])
        self.logs_table.setColumnWidth(0, 160)
        self.logs_table.setColumnWidth(1, 140)
        self.logs_table.setColumnWidth(3, 80)
        self.logs_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.logs_table.verticalHeader().setDefaultSectionSize(28)
        main_layout.addWidget(self.logs_table, 1)

        # Connect buttons with functions.
        self.login_page_button.clicked.connect(self.open_login_page)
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

    def get_threat_color(self, threat_type):
        # Return different color for different analysis output.
        if threat_type == "Failed Login":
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

    def record_failed_login(self, message):
        # Record a failed login from the demo login page.
        self.add_threat_log("Failed Login", message, 5)

    def open_login_page(self):
        # Open a separate login window for the presentation demo.
        if self.login_page is None:
            self.login_page = LoginPage(self.record_failed_login, self)

        self.login_page.show()
        self.login_page.raise_()
        self.login_page.activateWindow()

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
