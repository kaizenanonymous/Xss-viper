import re
from core.utils.request import RequestHandler

class ContextAnalyzer:
    def __init__(self):
        self.request = RequestHandler()
    
    def analyze_response(self, response, payload):
        """Analyze response to find XSS context"""
        # FIX: Accept both response object and string
        if hasattr(response, 'text'):
            html = response.text
        else:
            html = str(response)
        
        if not html:
            return None
        
        # Check if payload is reflected (even if encoded)
        if self.check_reflection(html, payload):
            # Determine which context it's in
            contexts = {
                'html': self.check_html_context,
                'attribute': self.check_attribute_context,
                'script': self.check_script_context,
                'url': self.check_url_context
            }
            
            for context, checker in contexts.items():
                if checker(html, payload):
                    return context
            
            # If no specific context but reflected, return 'html'
            return 'html'
        
        return None
    
    def check_reflection(self, html, payload):
        """Check if payload (or part of it) is reflected in HTML"""
        # Check for exact payload
        if payload in html:
            return True
        
        # Check for encoded version
        encoded_payloads = [
            payload.replace('<', '&lt;').replace('>', '&gt;'),
            payload.replace('<', '%3C').replace('>', '%3E'),
            payload.replace('"', '%22').replace("'", '%27'),
        ]
        
        for encoded in encoded_payloads:
            if encoded in html:
                return True
        
        # Check for partial reflection (first 10 chars)
        partial = payload[:10]
        if partial in html:
            return True
        
        return False
    
    def check_html_context(self, html, payload):
        """Check if payload reflected in HTML context"""
        escaped = re.escape(payload)
        patterns = [
            f'<[^>]*{escaped}[^>]*>',
            f'>[^<]*{escaped}[^<]*<',
            f'{escaped}'
        ]
        for pattern in patterns:
            if re.search(pattern, html, re.IGNORECASE):
                return True
        return False
    
    def check_attribute_context(self, html, payload):
        """Check if payload reflected in attribute"""
        escaped = re.escape(payload)
        patterns = [
            f'=[\'"]{escaped}[\'"]',
            f'={escaped}[\\s>]',
            f'["\']{escaped}["\']'
        ]
        for pattern in patterns:
            if re.search(pattern, html, re.IGNORECASE):
                return True
        return False
    
    def check_script_context(self, html, payload):
        """Check if payload reflected in script"""
        escaped = re.escape(payload)
        pattern = f'<script[^>]*>.*?{escaped}.*?</script>'
        if re.search(pattern, html, re.DOTALL | re.IGNORECASE):
            return True
        return False
    
    def check_url_context(self, html, payload):
        """Check if payload reflected in URL"""
        escaped = re.escape(payload)
        patterns = [
            f'href=["\']{escaped}["\']',
            f'src=["\']{escaped}["\']',
            f'action=["\']{escaped}["\']'
        ]
        for pattern in patterns:
            if re.search(pattern, html, re.IGNORECASE):
                return True
        return False
