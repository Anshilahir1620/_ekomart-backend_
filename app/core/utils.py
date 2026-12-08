import re
import time
import os

def sanitize_filename(filename: str) -> str:
    
    name, ext = os.path.splitext(filename)
    
    name = name.lower()
    name = re.sub(r'[^a-z0-9]', '-', name)
    name = re.sub(r'-+', '-', name)
    name = name.strip('-')
    
    if not name:
        name = 'upload'
        
    timestamp = int(time.time())
    return f"{name}-{timestamp}{ext.lower()}"