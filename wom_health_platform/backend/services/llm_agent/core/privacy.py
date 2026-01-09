import re
from typing import Tuple

class PIIScrubber:
    """
    Lightweight PII Scrubber using Regex. 
    In strict enterprise, replace this with Microsoft Presidio.
    """
    def __init__(self):
        self.patterns = {
            "EMAIL": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "PHONE": r'\b(\+\d{1,2}\s)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}\b',
            "SSN": r'\b\d{3}-\d{2}-\d{4}\b',
            # Simple Name heuristic (Capitalized words after "I am" or "Name is")
            "NAME_CONTEXT": r'(?<=my name is )([A-Z][a-z]+)',
        }

    def scrub(self, text: str) -> Tuple[str, bool]:
        """
        Returns (Cleaned Text, was_modified)
        """
        cleaned_text = text
        was_modified = False
        
        for label, pattern in self.patterns.items():
            matches = re.findall(pattern, cleaned_text)
            if matches:
                was_modified = True
                cleaned_text = re.sub(pattern, f"<{label}>", cleaned_text)
        
        return cleaned_text, was_modified

sanitizer = PIIScrubber()