"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern: word boundary, letter E (case-insensitive), exactly 3 digits
    staff_id_pattern = r'\b[eE]\d{3}\b'
    found_ids = re.findall(staff_id_pattern, text)
    
    # Normalize asker's ID to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check each found ID
    for found_id in found_ids:
        if found_id.upper() != asker_id_upper:
            return {
                "title": "Access denied",
                "reason": "You can only view your own expense claims."
            }
    
    # No mismatched IDs found
    return None
