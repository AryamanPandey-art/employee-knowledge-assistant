from typing import Dict, Any, List
import logging

# Configure logging
from config.settings import get_settings

settings = get_settings()

logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)


class ResponseFormatter:
    """Formatter for converting database results into human-friendly responses."""
    
    def __init__(self):
        """Initialize response formatter."""
        logger.info("Response Formatter initialized successfully")
    
    def format_result(self, query_result: Dict[str, Any]) -> str:
        """
        Format query result into human-friendly response.
        
        Args:
            query_result: Dictionary containing query results from QueryService
            
        Returns:
            Human-readable, conversational response string
        """
        if not query_result['success']:
            return self._format_error(query_result)
        
        result_type = query_result['result_type']
        results = query_result['results']
        
        logger.info(f"Formatting result of type: {result_type}")
        
        # Dispatch to appropriate formatter based on result type
        if result_type == 'single_employee':
            return self._format_single_employee(results[0])
        elif result_type == 'multiple_employees':
            return self._format_multiple_employees(results)
        elif result_type == 'single_customer':
            return self._format_single_customer(results[0])
        elif result_type == 'multiple_customers':
            return self._format_multiple_customers(results)
        elif result_type == 'count':
            return self._format_count(results[0])
        elif result_type == 'analytics':
            return self._format_analytics(results[0])
        else:
            return self._format_generic(results)
    
    def _format_single_employee(self, result: Dict[str, Any]) -> str:
        """
        Format a single employee record.
        
        Args:
            result: Single employee dictionary
            
        Returns:
            Conversational description of the employee
        """
        name = result.get('name', 'Unknown')
        designation = result.get('designation', 'Unknown')
        department = result.get('department', 'Unknown')
        age = result.get('age', 'Unknown')
        hobby = result.get('hobby')
        experience = result.get('experience_years', 'Unknown')
        
        response = f"{name} is a {designation} in the {department} department. "
        response += f"They are {age} years old with {experience} years of experience."
        
        if hobby:
            response += f" They enjoy {hobby}."
        
        return response
    
    def _format_multiple_employees(self, results: List[Dict[str, Any]]) -> str:
        """
        Format multiple employee records.
        
        Args:
            results: List of employee dictionaries
            
        Returns:
            Conversational list of employees
        """
        count = len(results)
        
        if count == 0:
            return "No employees found matching your criteria."
        
        if count == 1:
            return self._format_single_employee(results[0])
        
        response = f"Found {count} employees:\n\n"
        
        # Show first 10 employees to avoid overwhelming output
        display_count = min(count, 10)
        for i, emp in enumerate(results[:display_count], 1):
            name = emp.get('name', 'Unknown')
            designation = emp.get('designation', 'Unknown')
            department = emp.get('department', 'Unknown')
            response += f"{i}. {name} - {designation} ({department})\n"
        
        if count > 10:
            response += f"\n... and {count - 10} more employees."
        
        return response
    
    def _format_single_customer(self, result: Dict[str, Any]) -> str:
        """
        Format a single customer record.
        
        Args:
            result: Single customer dictionary
            
        Returns:
            Conversational description of the customer
        """
        name = result.get('name', 'Unknown')
        city = result.get('city', 'Unknown')
        email = result.get('email', 'Unknown')
        phone = result.get('phone', 'Unknown')
        
        response = f"{name} is from {city}. "
        response += f"Contact: {email}, Phone: {phone}"
        
        return response
    
    def _format_multiple_customers(self, results: List[Dict[str, Any]]) -> str:
        """
        Format multiple customer records.
        
        Args:
            results: List of customer dictionaries
            
        Returns:
            Conversational list of customers
        """
        count = len(results)
        
        if count == 0:
            return "No customers found matching your criteria."
        
        if count == 1:
            return self._format_single_customer(results[0])
        
        response = f"Found {count} customers:\n\n"
        
        # Show first 10 customers
        display_count = min(count, 10)
        for i, cust in enumerate(results[:display_count], 1):
            name = cust.get('name', 'Unknown')
            city = cust.get('city', 'Unknown')
            response += f"{i}. {name} - {city}\n"
        
        if count > 10:
            response += f"\n... and {count - 10} more customers."
        
        return response
    
    def _format_count(self, result: Dict[str, Any]) -> str:
        """
        Format count query result.
        
        Args:
            result: Single row with count value
            
        Returns:
            Conversational count statement
        """
        # Extract the count value (key is usually 'COUNT(*)' or similar)
        count_value = list(result.values())[0]
        
        return f"There are {count_value} records."
    
    def _format_analytics(self, result: Dict[str, Any]) -> str:
        """
        Format analytics query result (AVG, SUM, MAX, MIN).
        
        Args:
            result: Single row with analytics value
            
        Returns:
            Conversational analytics statement
        """
        # Extract the value and determine the operation
        key = list(result.keys())[0]
        value = list(result.values())[0]
        
        # Format the value appropriately
        if isinstance(value, float):
            formatted_value = f"{value:.1f}"
        else:
            formatted_value = str(value)
        
        # Determine the operation from the key
        if 'AVG' in key.upper():
            metric = 'average'
        elif 'SUM' in key.upper():
            metric = 'total'
        elif 'MAX' in key.upper():
            metric = 'maximum'
        elif 'MIN' in key.upper():
            metric = 'minimum'
        else:
            metric = 'calculated'
        
        return f"The {metric} value is {formatted_value}."
    
    def _format_generic(self, results: List[Dict[str, Any]]) -> str:
        """
        Format generic query results.
        
        Args:
            results: List of result dictionaries
            
        Returns:
            Generic formatted response
        """
        count = len(results)
        
        if count == 0:
            return "No results found."
        
        if count == 1:
            return f"Found 1 result: {results[0]}"
        
        return f"Found {count} results."
    
    def _format_error(self, query_result: Dict[str, Any]) -> str:
        """
        Format error message.
        
        Args:
            query_result: Query result dictionary with error
            
        Returns:
            User-friendly error message
        """
        error = query_result.get('error', 'An unknown error occurred')
        return f"Sorry, I couldn't process your request. {error}"


# Global response formatter instance (lazy initialization)
_response_formatter_instance = None


def get_response_formatter():
    """Get or create the response formatter instance (lazy initialization)."""
    global _response_formatter_instance
    if _response_formatter_instance is None:
        _response_formatter_instance = ResponseFormatter()
    return _response_formatter_instance
