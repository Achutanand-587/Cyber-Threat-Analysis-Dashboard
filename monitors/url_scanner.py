# url_scanner.py
# This file checks a URL for simple suspicious words.
# This is only a demo scanner, not a real phishing detector.


class URLScanner:
    # This class checks if a URL contains suspicious words.
    def __init__(self):
        self.suspicious_words = ["login", "verify", "free-money", "bank"]

    def scan_url(self, url):
        # Convert URL to lowercase so checking becomes easy.
        lower_url = url.lower()

        # Check every suspicious word one by one.
        for word in self.suspicious_words:
            if word in lower_url:
                return True, "Suspicious word found: " + word

        # If no suspicious word is found, the URL is marked safe.
        return False, "No suspicious word found"
