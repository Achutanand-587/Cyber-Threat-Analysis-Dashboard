# login_page.py
# Simple demo login page used to create real login attempt alerts.

from PyQt6.QtWidgets import (
    QDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)


class LoginPage(QDialog):
    # Demo password for presentation.
    DEMO_PASSWORD = "cyber123"

    def __init__(self, failed_login_callback, parent=None):
        super().__init__(parent)

        self.failed_login_callback = failed_login_callback

        self.setWindowTitle("Demo Login Page")
        self.setFixedSize(360, 260)
        self.create_ui()
        self.apply_theme()

    def create_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        self.title_label = QLabel("Demo Login")
        self.title_label.setObjectName("TitleLabel")
        layout.addWidget(self.title_label)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        layout.addWidget(self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.password_input)

        self.login_button = QPushButton("Login")
        layout.addWidget(self.login_button)

        self.status_label = QLabel("Password: cyber123")
        self.status_label.setObjectName("StatusLabel")
        layout.addWidget(self.status_label)

        self.login_button.clicked.connect(self.check_login)
        self.password_input.returnPressed.connect(self.check_login)

    def apply_theme(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #111827;
            }

            QLabel {
                color: #e5e7eb;
                font-size: 14px;
                padding: 8px;
            }

            QLabel#TitleLabel {
                color: #00ff88;
                font-size: 22px;
                font-weight: bold;
            }

            QLabel#StatusLabel {
                background-color: #0b1220;
                border: 1px solid #374151;
            }

            QLineEdit {
                background-color: #0b1220;
                color: #ffffff;
                padding: 9px;
                border: 1px solid #00aa66;
            }

            QPushButton {
                background-color: #00aa66;
                color: white;
                padding: 9px;
                font-size: 14px;
                border: none;
            }

            QPushButton:hover {
                background-color: #008855;
            }
        """)

    def check_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if username == "":
            username = "unknown"

        if password == self.DEMO_PASSWORD:
            self.status_label.setText("Welcome")
            self.status_label.setStyleSheet("color: #00ff88;")
            self.password_input.clear()
            return

        self.status_label.setText("Wrong password")
        self.status_label.setStyleSheet("color: #ff5555;")
        self.password_input.clear()

        message = "Failed login attempt for user " + username
        self.failed_login_callback(message)
