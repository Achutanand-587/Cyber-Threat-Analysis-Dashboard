# login_monitor.py
# This file simulates suspicious failed login attempts.
# It does not check real system login data.

import random


class LoginMonitor:
    # This class creates fake failed login messages.
    def __init__(self):
        self.fake_users = ["admin", "student", "guest", "root", "test"]
        self.fake_ips = [
            "192.168.1.25",
            "10.0.0.12",
            "172.16.5.44",
            "45.88.21.90",
            "103.55.66.10"
        ]

    def generate_failed_login(self):
        # Choose a random user and IP address.
        username = random.choice(self.fake_users)
        ip_address = random.choice(self.fake_ips)

        # Create a simple alert message.
        message = "Failed login attempt for user " + username + " from IP " + ip_address

        return message
