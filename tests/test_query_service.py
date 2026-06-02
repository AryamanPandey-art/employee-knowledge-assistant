import pytest
from unittest.mock import Mock, patch, MagicMock
from services.query_service import QueryService
from services.ai_service import SecurityError


class TestQueryService:
    """Tests for Query Service."""
    
    def test_query_service_initialization(self):
        """Test that query service initializes correctly."""
        service = QueryService()
        assert service.ai_service is not None
    
    @patch('services.query_service.query_service.ai_service')
    @patch('services.query_service.get_db')
    def test_process_query_success(self, mock_get_db, mock_ai_service):
        """Test successful query processing flow."""
        # Mock AI service
        mock_ai_service.generate_sql.return_value = "SELECT * FROM employees WHERE name = 'Rahul Sharma'"
        
        # Mock database
        mock_db = MagicMock()
        mock_result = MagicMock()
        mock_result.keys.return_value = ['id', 'name', 'age', 'department']
        mock_result.fetchall.return_value = [(1, 'Rahul Sharma', 28, 'IT')]
        mock_db.execute.return_value = mock_result
        mock_get_db.return_value.__enter__.return_value = mock_db
        
        service = QueryService()
        result = service.process_query("Tell me about Rahul Sharma")
        
        assert result['success'] is True
        assert result['sql'] == "SELECT * FROM employees WHERE name = 'Rahul Sharma'"
        assert len(result['results']) == 1
        assert result['result_type'] == 'single_employee'
    
    @patch('services.query_service.query_service.ai_service')
    def test_process_query_security_error(self, mock_ai_service):
        """Test handling of security errors from AI service."""
        mock_ai_service.generate_sql.side_effect = SecurityError("Unsafe SQL detected")
        
        service = QueryService()
        result = service.process_query("Tell me about Rahul Sharma")
        
        assert result['success'] is False
        assert result['error'] is not None
        assert "Security violation" in result['error']
    
    @patch('services.query_service.query_service.ai_service')
    @patch('services.query_service.get_db')
    def test_process_query_database_error(self, mock_get_db, mock_ai_service):
        """Test handling of database errors."""
        mock_ai_service.generate_sql.return_value = "SELECT * FROM employees"
        
        # Mock database error
        mock_db = MagicMock()
        mock_db.execute.side_effect = Exception("Database connection failed")
        mock_get_db.return_value.__enter__.return_value = mock_db
        
        service = QueryService()
        result = service.process_query("Tell me about Rahul Sharma")
        
        assert result['success'] is False
        assert result['error'] is not None
    
    def test_determine_result_type_single_employee(self):
        """Test result type detection for single employee."""
        service = QueryService()
        sql = "SELECT * FROM employees WHERE name = 'Rahul Sharma'"
        results = [{'id': 1, 'name': 'Rahul Sharma', 'age': 28}]
        
        result_type = service._determine_result_type(sql, results)
        assert result_type == 'single_employee'
    
    def test_determine_result_type_count(self):
        """Test result type detection for count queries."""
        service = QueryService()
        sql = "SELECT COUNT(*) FROM employees WHERE department = 'HR'"
        results = [{'COUNT(*)': 5}]
        
        result_type = service._determine_result_type(sql, results)
        assert result_type == 'count'
    
    def test_determine_result_type_analytics(self):
        """Test result type detection for analytics queries."""
        service = QueryService()
        sql = "SELECT AVG(age) FROM employees"
        results = [{'AVG(age)': 31.5}]
        
        result_type = service._determine_result_type(sql, results)
        assert result_type == 'analytics'
    
    def test_determine_result_type_multiple_employees(self):
        """Test result type detection for multiple employees."""
        service = QueryService()
        sql = "SELECT * FROM employees WHERE department = 'IT'"
        results = [
            {'id': 1, 'name': 'Rahul Sharma', 'age': 28},
            {'id': 2, 'name': 'Priya Patel', 'age': 30}
        ]
        
        result_type = service._determine_result_type(sql, results)
        assert result_type == 'multiple_employees'
