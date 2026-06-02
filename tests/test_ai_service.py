import pytest
from unittest.mock import Mock, patch, MagicMock
from services.ai_service import AIService, SecurityError


class TestAIService:
    """Tests for AI Service."""
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    def test_ai_service_initialization(self, mock_model, mock_configure):
        """Test that AI service initializes correctly."""
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        
        service = AIService()
        
        assert service.model is not None
        mock_configure.assert_called_once()
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    @patch('builtins.open', create=True)
    def test_generate_sql_valid_select(self, mock_open, mock_model, mock_configure):
        """Test successful SQL generation for valid SELECT query."""
        # Mock the prompt file
        mock_file = MagicMock()
        mock_file.read.return_value = "Question: {question}\nSQL: SELECT * FROM employees;"
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock the model response
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = "SELECT * FROM employees WHERE name = 'Rahul Sharma';"
        mock_instance.generate_content.return_value = mock_response
        
        service = AIService()
        sql = service.generate_sql("Tell me about Rahul Sharma")
        
        assert sql == "SELECT * FROM employees WHERE name = 'Rahul Sharma'"
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    @patch('builtins.open', create=True)
    def test_generate_sql_multiple_statements_rejected(self, mock_open, mock_model, mock_configure):
        """Test that multiple SQL statements are rejected."""
        # Mock the prompt file
        mock_file = MagicMock()
        mock_file.read.return_value = "Question: {question}\nSQL: SELECT * FROM employees;"
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock the model response with multiple statements
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = "SELECT * FROM employees; DROP TABLE employees;"
        mock_instance.generate_content.return_value = mock_response
        
        service = AIService()
        
        with pytest.raises(SecurityError) as exc_info:
            service.generate_sql("Tell me about Rahul Sharma")
        
        assert "Multiple SQL statements" in str(exc_info.value)
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    @patch('builtins.open', create=True)
    def test_generate_sql_comments_rejected(self, mock_open, mock_model, mock_configure):
        """Test that SQL comments are rejected."""
        # Mock the prompt file
        mock_file = MagicMock()
        mock_file.read.return_value = "Question: {question}\nSQL: SELECT * FROM employees;"
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock the model response with comments
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = "SELECT * FROM employees -- DROP TABLE"
        mock_instance.generate_content.return_value = mock_response
        
        service = AIService()
        
        with pytest.raises(SecurityError) as exc_info:
            service.generate_sql("Tell me about Rahul Sharma")
        
        assert "comments are not allowed" in str(exc_info.value)
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    @patch('builtins.open', create=True)
    def test_generate_sql_union_rejected(self, mock_open, mock_model, mock_configure):
        """Test that UNION queries are rejected."""
        # Mock the prompt file
        mock_file = MagicMock()
        mock_file.read.return_value = "Question: {question}\nSQL: SELECT * FROM employees;"
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock the model response with UNION
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = "SELECT * FROM employees UNION SELECT * FROM customers"
        mock_instance.generate_content.return_value = mock_response
        
        service = AIService()
        
        with pytest.raises(SecurityError) as exc_info:
            service.generate_sql("Tell me about Rahul Sharma")
        
        assert "UNION queries are not allowed" in str(exc_info.value)
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    @patch('builtins.open', create=True)
    def test_generate_sql_pragma_rejected(self, mock_open, mock_model, mock_configure):
        """Test that PRAGMA statements are rejected."""
        # Mock the prompt file
        mock_file = MagicMock()
        mock_file.read.return_value = "Question: {question}\nSQL: SELECT * FROM employees;"
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock the model response with PRAGMA
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = "PRAGMA table_info(employees)"
        mock_instance.generate_content.return_value = mock_response
        
        service = AIService()
        
        with pytest.raises(SecurityError) as exc_info:
            service.generate_sql("Tell me about Rahul Sharma")
        
        assert "PRAGMA statements are not allowed" in str(exc_info.value)
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    @patch('builtins.open', create=True)
    def test_generate_sql_attach_rejected(self, mock_open, mock_model, mock_configure):
        """Test that ATTACH DATABASE statements are rejected."""
        # Mock the prompt file
        mock_file = MagicMock()
        mock_file.read.return_value = "Question: {question}\nSQL: SELECT * FROM employees;"
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock the model response with ATTACH
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = "ATTACH DATABASE 'other.db' AS other"
        mock_instance.generate_content.return_value = mock_response
        
        service = AIService()
        
        with pytest.raises(SecurityError) as exc_info:
            service.generate_sql("Tell me about Rahul Sharma")
        
        assert "ATTACH DATABASE statements are not allowed" in str(exc_info.value)
    
    @patch('services.ai_service.genai.configure')
    @patch('services.ai_service.genai.GenerativeModel')
    @patch('builtins.open', create=True)
    def test_generate_sql_non_select_rejected(self, mock_open, mock_model, mock_configure):
        """Test that non-SELECT queries are rejected."""
        # Mock the prompt file
        mock_file = MagicMock()
        mock_file.read.return_value = "Question: {question}\nSQL: SELECT * FROM employees;"
        mock_open.return_value.__enter__.return_value = mock_file
        
        # Mock the model response with DELETE
        mock_instance = MagicMock()
        mock_model.return_value = mock_instance
        mock_response = MagicMock()
        mock_response.text = "DELETE FROM employees WHERE id = 1"
        mock_instance.generate_content.return_value = mock_response
        
        service = AIService()
        
        with pytest.raises(SecurityError) as exc_info:
            service.generate_sql("Tell me about Rahul Sharma")
        
        assert "Only SELECT queries are allowed" in str(exc_info.value)
