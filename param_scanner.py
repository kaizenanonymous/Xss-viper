import re
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
from core.utils.request import RequestHandler

class ParamScanner:
    def __init__(self):
        self.request = RequestHandler()
        self.params = []
        self.forms = []
    
    def extract_url_params(self, url):
        """Extract parameters from URL"""
        parsed = urlparse(url)
        params = parse_qs(parsed.query)
        return {k: v[0] if v else '' for k, v in params.items()}
    
    def extract_forms(self, html, base_url):
        """Extract forms from HTML"""
        forms = []
        pattern = r'<form[^>]*>.*?</form>'
        form_tags = re.findall(pattern, html, re.DOTALL)
        
        for form in form_tags:
            action = re.search(r'action=["\']([^"\']*)["\']', form)
            method = re.search(r'method=["\']([^"\']*)["\']', form)
            
            inputs = []
            input_pattern = r'<input[^>]*name=["\']([^"\']*)["\'][^>]*>'
            input_names = re.findall(input_pattern, form, re.IGNORECASE)
            
            for name in input_names:
                inputs.append(name)
            
            forms.append({
                'action': action.group(1) if action else base_url,
                'method': method.group(1).upper() if method else 'GET',
                'inputs': inputs
            })
        
        return forms
    
    def add_params_to_url(self, url, params):
        """Add parameters to URL"""
        parsed = urlparse(url)
        query = parse_qs(parsed.query)
        
        for key, value in params.items():
            query[key] = [value]
        
        new_query = urlencode(query, doseq=True)
        return urlunparse(parsed._replace(query=new_query))
