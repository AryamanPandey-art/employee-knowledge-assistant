import re
from typing import Optional


def validate_user_question(question: str) -> tuple[bool, Optional[str]]:
    """
    Validate user question before processing.
    
    Args:
        question: User's natural language question
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not question or not question.strip():
        return False, "Question cannot be empty"
    
    # Check length
    if len(question) > 500:
        return False, "Question is too long (max 500 characters)"
    
    # Check for obvious SQL injection patterns
    sql_patterns = [
        r'\b(DROP|DELETE|INSERT|UPDATE|ALTER|CREATE|TRUNCATE|EXEC|EXECUTE)\b',
        r';\s*(DROP|DELETE|INSERT|UPDATE)',
        r'--',
        r'/\*',
        r'\*/',
    ]
    
    for pattern in sql_patterns:
        if re.search(pattern, question, re.IGNORECASE):
            return False, "Question contains potentially unsafe patterns"
    
    return True, None


def sanitize_input(input_str: str) -> str:
    """
    Sanitize input string by removing potentially dangerous characters.
    
    Args:
        input_str: Input string to sanitize
        
    Returns:
        Sanitized string
    """
    if not input_str:
        return ""
    
    # Remove null bytes and control characters
    sanitized = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', input_str)
    
    return sanitized.strip()
