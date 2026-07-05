import urllib.parse
import base64
import random

class MorphEngine:
    def __init__(self):
        self.encodings = [
            self.url_encode,
            self.double_url_encode,
            self.html_encode,
            self.hex_encode,
            self.base64_encode,
            self.unicode_encode,
            self.jsfuck_encode
        ]
    
    def url_encode(self, payload):
        return urllib.parse.quote(payload)
    
    def double_url_encode(self, payload):
        return urllib.parse.quote(urllib.parse.quote(payload))
    
    def html_encode(self, payload):
        encoded = ''
        for char in payload:
            encoded += f'&#{ord(char)};'
        return encoded
    
    def hex_encode(self, payload):
        return ''.join(f'%{ord(c):02x}' for c in payload)
    
    def base64_encode(self, payload):
        return base64.b64encode(payload.encode()).decode()
    
    def unicode_encode(self, payload):
        return ''.join(f'\\u{ord(c):04x}' for c in payload)
    
    def jsfuck_encode(self, payload):
        # Simplified JSFuck for demonstration
        result = []
        for char in payload:
            if char == 'a':
                result.append('(![]+[])')
            elif char == 'l':
                result.append('(![]+[])')
            else:
                result.append(f'"{char}"')
        return '+'.join(result)
    
    def morph_payload(self, payload):
        """Apply random morphing techniques"""
        morphed = []
        
        # Add random case swapping
        if random.random() > 0.5:
            morphed.append(''.join(
                c.upper() if random.random() > 0.5 else c.lower()
                for c in payload
            ))
        
        # Apply random encoding
        if random.random() > 0.3:
            encoding = random.choice(self.encodings)
            morphed.append(encoding(payload))
        
        # Add random comments
        if random.random() > 0.7:
            parts = payload.split('>')
            if len(parts) > 1:
                payload = f"{parts[0]}><!--comment-->{parts[1]}"
            morphed.append(payload)
        
        return list(set(morphed)) if morphed else [payload]
