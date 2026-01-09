from typing import Any, Dict, Set

# Fields that must never be stored in raw text in the Data Lake
SENSITIVE_FIELDS: Set[str] = {
    "email", "phone", "ipv4", "ipv6", 
    "device_serial", "mac_address", "ssn", "name"
}

class PIIRedactor:
    def redact(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recursively traverses a dictionary and masks sensitive keys.
        Returns a new copy of the data (does not mutate input).
        """
        if not isinstance(data, dict):
            return data
            
        clean_data = {}
        for key, value in data.items():
            # Check if key is sensitive
            if key.lower() in SENSITIVE_FIELDS:
                clean_data[key] = "***REDACTED***"
            
            # Recursive handling for nested JSON (e.g., inside 'device_info')
            elif isinstance(value, dict):
                clean_data[key] = self.redact(value)
            
            # Handle Lists of Dicts
            elif isinstance(value, list):
                clean_data[key] = [
                    self.redact(item) if isinstance(item, dict) else item 
                    for item in value
                ]
            else:
                clean_data[key] = value
                
        return clean_data