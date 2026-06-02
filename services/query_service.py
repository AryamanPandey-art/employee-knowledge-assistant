from typing import List, Dict, Any
import logging
from sqlalchemy import text

from services.ai_service import get_ai_service, SecurityError
from database.connection import get_db

# Configure logging
from config.settings import get_settings


settings = get_settings()
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)



class QueryService:
    """Service for processing user queries and orchestrating AI and database operations."""
    
    def __init__(self):
        """Initialize query service with dependencies."""
        self.ai_service = get_ai_service()
        logger.info("Query Service initialized successfully")
    
    def process_query(self, question: str) -> Dict[str, Any]:
        """
        Process a natural language question and return query results.
        
        This method orchestrates the entire flow:
        1. Generate SQL from natural language using AI
        2. Validate SQL (already done in AI service)
        3. Execute SQL against database
        4. Return structured results
        
        Args:
            question: Natural language question from user
            
        Returns:
            Dictionary containing:
                - success: Boolean indicating if query succeeded
                - results: Raw database results (list of rows)
                - sql: The generated SQL query
                - error: Error message if failed
                - result_type: Metadata for response formatting
        """
        try:
            logger.info(f"Processing query: {question}")
            
            # Step 1: Generate SQL using AI service
            sql = self.ai_service.generate_sql(question)
            logger.info(f"Generated SQL: {sql}")
            
            # Step 2: Execute SQL against database
            results = self._execute_sql(sql)
            
            # Step 3: Determine result type for formatting
            result_type = self._determine_result_type(sql, results)
            
            logger.info(f"Query executed successfully. Result type: {result_type}")
            
            return {
                'success': True,
                'results': results,
                'sql': sql,
                'error': None,
                'result_type': result_type
            }
            
        except SecurityError as e:
            logger.warning(f"Security error: {e}")
            return {
                'success': False,
                'results': None,
                'sql': None,
                'error': "Security violation: The generated query was rejected for safety reasons.",
                'result_type': None
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                'success': False,
                'results': None,
                'sql': None,
                'error': f"An error occurred while processing your query: {str(e)}",
                'result_type': None
            }
    
    def _execute_sql(self, sql: str) -> List[Dict[str, Any]]:
        """
        Execute SQL query against the database.
        
        Args:
            sql: Validated SQL query
            
        Returns:
            List of dictionaries representing query results
            
        Raises:
            Exception: If database operation fails
        """
        try:
            db = next(get_db())
            
            # Execute the query with text() wrapper for SQLAlchemy 2.0
            result = db.execute(text(sql))
            
            # Convert to list of dictionaries
            columns = result.keys()
            results = [dict(zip(columns, row)) for row in result.fetchall()]
            
            logger.info(f"Query returned {len(results)} results")
            
            return results
            
        except Exception as e:
            logger.error(f"Database execution error: {e}")
            raise Exception(f"Failed to execute query: {str(e)}")
    
    def _determine_result_type(self, sql: str, results: List[Dict[str, Any]]) -> str:
        """
        Determine the type of result for appropriate formatting.
        
        Args:
            sql: The SQL query that was executed
            results: The query results
            
        Returns:
            String indicating result type:
                - 'single_employee': Single employee record
                - 'multiple_employees': Multiple employee records
                - 'single_customer': Single customer record
                - 'multiple_customers': Multiple customer records
                - 'count': Count query (COUNT(*))
                - 'analytics': Analytics query (AVG, SUM, etc.)
        """
        sql_upper = sql.upper()
        
        # Check for count queries
        if 'COUNT(*)' in sql_upper or 'COUNT(' in sql_upper:
            return 'count'
        
        # Check for analytics queries
        if any(keyword in sql_upper for keyword in ['AVG(', 'SUM(', 'MAX(', 'MIN(']):
            return 'analytics'
        
        # Check table name from SQL
        if 'employees' in sql_upper:
            if len(results) == 1:
                return 'single_employee'
            else:
                return 'multiple_employees'
        elif 'customers' in sql_upper:
            if len(results) == 1:
                return 'single_customer'
            else:
                return 'multiple_customers'
        
        # Default
        return 'multiple_employees'


# Global query service instance (lazy initialization)
_query_service_instance = None


def get_query_service():
    """Get or create the query service instance (lazy initialization)."""
    global _query_service_instance
    if _query_service_instance is None:
        _query_service_instance = QueryService()
    return _query_service_instance
