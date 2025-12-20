import csv
from typing import List, Dict

def write_to_csv(data: List[Dict], filename: str, fieldnames: List[str]) -> bool:
    """
    Writes a list of dictionaries to a CSV file.
    Returns True if successful, False otherwise.
    """
    if not data:
        return False
        
    try:
        with open(filename, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for r in data:
                # Ensure all fields are present, default to empty string
                safe_row = {k: r.get(k, "") for k in fieldnames}
                writer.writerow(safe_row)
        return True
    except Exception as e:
        print(f"Error writing to CSV: {e}")
        return False
