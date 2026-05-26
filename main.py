# main.py
# This is the starting file of the Cyber Threat Monitoring Dashboard.
# It creates the PyQt application and opens the dashboard window.

import sys
from PyQt6.QtWidgets import QApplication

from database import DatabaseManager
from dashboard import CyberDashboardWindow


def main():
    # Create the database object first.
    # This also creates the SQLite table if it does not exist.
    database = DatabaseManager()
    database.create_table()

    # Create the PyQt application.
    app = QApplication(sys.argv)

    # Create and show the main dashboard window.
    window = CyberDashboardWindow(database)
    window.show()

    # Start the application event loop.
    sys.exit(app.exec())


# This condition means the program starts only when main.py is run directly.
if __name__ == "__main__":
    main()
