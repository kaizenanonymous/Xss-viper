import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import time

class RequestHandler:
    def __init__(self, timeout=5, retries=2):  # REDUCED TIMEOUT
        self.session = requests.Session()
        self.timeout = timeout
        
        retry = Retry(
            total=retries,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount('http://', adapter)
        self.session.mount('https://', adapter)
        
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get(self, url, params=None, headers=None):
        try:
            response = self.session.get(
                url, 
                params=params, 
                headers=headers or {},
                timeout=self.timeout,  # THIS IS KEY
                verify=False
            )
            return response
        except requests.exceptions.Timeout:
            print(f"  [⏱️] Timeout: {url}")
            return None
        except requests.exceptions.ConnectionError:
            print(f"  [❌] Connection Error: {url}")
            return None
        except Exception as e:
            print(f"  [❌] Error: {str(e)[:50]}")
            return None
    
    def post(self, url, data=None, headers=None):
        try:
            response = self.session.post(
                url,
                data=data,
                headers=headers or {},
                timeout=self.timeout,
                verify=False
            )
            return response
        except requests.exceptions.Timeout:
            print(f"  [⏱️] Timeout: {url}")
            return None
        except Exception as e:
            print(f"  [❌] Error: {str(e)[:50]}")
            return None
