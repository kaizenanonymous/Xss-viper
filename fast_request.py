import requests
import socket
from urllib.parse import urlparse

class FastRequest:
    def __init__(self, timeout=3):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get(self, url):
        try:
            # Set a low timeout
            response = self.session.get(url, timeout=self.timeout, verify=False)
            return response
        except:
            return None
    
    def head(self, url):
        """Check if URL is reachable without downloading full page"""
        try:
            response = self.session.head(url, timeout=2, verify=False)
            return response
        except:
            return None
