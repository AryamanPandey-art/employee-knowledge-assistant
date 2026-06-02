import google.generativeai as genai
import sqlparse
from typing import Optional
import logging
import os

from config.settings import settings

# Configure logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)


class SecurityError(Exception):
    """Raised when generated SQL contains unsafe operations."""
    pass


class AIService:
    """Service for generating SQL queries from natural language using Gemini API."""
    
    def __init__(self):
        """Initialize Gemini API client with API key from settings."""
        try:
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel('gemini-2.5-flash')
            self._load_prompt()
            logger.info("AI Service initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI Service: {e}")
            raise
    
    def _load_prompt(self) -> None:
        """Load the SQL generation prompt from file."""
        try:
            # Get absolute path to prompt file
            current_dir = os.path.dirname(os.path.abspath(__file__))
            prompt_path = os.path.join(current_dir, '..', 'prompts', 'sql_generation_prompt.txt')
            
            with open(prompt_path, 'r') as f:
                self.prompt_template = f.read()
            logger.info("SQL generation prompt loaded successfully")
        except FileNotFoundError:
            logger.error(f"SQL generation prompt file not found at {prompt_path}")
            raise
        except Exception as e:
            logger.error(f"Error loading prompt: {e}")
            raise
    
    def _validate_sql(self, sql: str) -> None:
        """
        Validate that the SQL query is safe (SELECT only).
        
        Performs multiple security checks:
        - Rejects multiple SQL statements
        - Rejects SQL comments
        - Rejects UNION queries
        - Rejects PRAGMA statements
        - Rejects ATTACH DATABASE statements
        - Rejects subqueries with forbidden keywords
        
        Args:
            sql: The generated SQL query
            
        Raises:
            SecurityError: If SQL contains unsafe operations
        """
        try:
            # Parse the SQL
            parsed = sqlparse.parse(sql)
            if not parsed:
                raise SecurityError("Empty SQL query")
            
            # Check 1: Reject multiple SQL statements
            if len(parsed) > 1:
                logger.warning(f"Multiple SQL statements detected: {sql}")
                raise SecurityError("Multiple SQL statements are not allowed")
            
            statement = parsed[0]
            
            # Check 2: Reject SQL comments
            for token in statement.flatten():
                if token.ttype in (sqlparse.tokens.Comment.Single, sqlparse.tokens.Comment.Multiline):
                    logger.warning(f"SQL comment detected: {sql}")
                    raise SecurityError("SQL comments are not allowed")
            
            # Check 3: Reject UNION queries
            for token in statement.flatten():
                if token.ttype is sqlparse.tokens.Keyword.Union:
                    logger.warning(f"UNION query detected: {sql}")
                    raise SecurityError("UNION queries are not allowed")
            
            # Check 4: Reject PRAGMA statements
            for token in statement.flatten():
                if token.ttype is sqlparse.tokens.Keyword.Pragma:
                    logger.warning(f"PRAGMA statement detected: {sql}")
                    raise SecurityError("PRAGMA statements are not allowed")
            
            # Check 5: Reject ATTACH DATABASE statements
            for token in statement.flatten():
                if token.ttype is sqlparse.tokens.Keyword.Attach:
                    logger.warning(f"ATTACH DATABASE statement detected: {sql}")
                    raise SecurityError("ATTACH DATABASE statements are not allowed")
            
            # Check 6: Verify first keyword is SELECT
            first_token = statement.token_first(skip_ws=True, skip_cm=True)
            first_keyword = str(first_token).strip().upper()

            if first_keyword != "SELECT":
                logger.warning(f"Non-SELECT query detected: {sql}")
                raise SecurityError(
                    f"Only SELECT queries are allowed. Detected: {first_keyword}"
                )
            
            # Check 7: Recursively check subqueries for forbidden keywords
            self._check_subqueries(statement)
            
            logger.info("SQL validation passed")
            
        except SecurityError:
            raise
        except Exception as e:
            logger.error(f"SQL validation error: {e}")
            raise SecurityError(f"SQL validation failed: {e}")
    
    def _check_subqueries(self, statement) -> None:
        """
        Recursively check subqueries for forbidden keywords.
        
        Args:
            statement: sqlparse statement object
            
        Raises:
            SecurityError: If subquery contains forbidden keywords
        """
        forbidden_keywords = {
            'INSERT', 'UPDATE', 'DELETE', 'DROP', 'ALTER', 'CREATE', 
            'TRUNCATE', 'EXECUTE', 'EXEC', 'MERGE'
        }
        
        for token in statement.flatten():
            # Check if token is a keyword
            if token.ttype in sqlparse.tokens.Keyword:
                token_value = str(token).upper()
                if token_value in forbidden_keywords:
                    logger.warning(f"Forbidden keyword in subquery: {token_value}")
                    raise SecurityError(
                        f"Forbidden keyword '{token_value}' detected in subquery"
                    )
    
    def generate_sql(self, question: str) -> str:
        """
        Generate SQL query from natural language question.
        
        Args:
            question: Natural language question from user
            
        Returns:
            str: Generated SQL query
            
        Raises:
            SecurityError: If generated SQL is unsafe
            Exception: If API call fails
        """
        try:
            # Format the prompt with the user's question
            formatted_prompt = self.prompt_template.format(question=question)
            
            logger.info(f"Generating SQL for question: {question}")
            
            # Call Gemini API
            response = self.model.generate_content(formatted_prompt)
            
            # Extract SQL from response
            sql = response.text.strip()
            
            # Remove markdown code blocks if present
            if sql.startswith('```'):
                sql = sql.split('```')[1]
                if sql.startswith('sql'):
                    sql = sql[3:]
                sql = sql.strip()
            
            # Remove trailing semicolon if present (for consistency)
            if sql.endswith(';'):
                sql = sql[:-1]
            
            logger.info(f"Generated SQL: {sql}")
            
            # Validate the SQL before returning
            self._validate_sql(sql)
            
            return sql
            
        except SecurityError:
            raise
        except Exception as e:
            logger.error(f"Error generating SQL: {e}")
            raise Exception(f"Failed to generate SQL: {e}")


# Global AI service instance (lazy initialization)
_ai_service_instance = None


def get_ai_service():
    """Get or create the AI service instance (lazy initialization)."""
    global _ai_service_instance
    if _ai_service_instance is None:
        _ai_service_instance = AIService()
    return _ai_service_instance
