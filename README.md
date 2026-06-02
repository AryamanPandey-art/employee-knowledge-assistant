# Employee Knowledge Assistant

An AI-powered chatbot that answers natural language questions about employees and customers using Google's Gemini API to convert questions into SQL queries.

## Project Overview

The Employee Knowledge Assistant is a production-ready MVP that enables users to query employee and customer data using natural language. Users can ask questions like "Tell me about Rahul Sharma" or "Who works in HR?" and the system automatically generates SQL queries, executes them against a SQLite database, and returns human-friendly responses.

## Features

- **Natural Language to SQL**: Uses Gemini API to convert questions into SQL queries
- **ChatGPT-style Interface**: Modern, intuitive chat interface built with Streamlit
- **Chat History**: Maintains conversation context during sessions
- **SQL Security**: Multi-layer SQL validation to prevent injection attacks
- **Analytics Support**: Handles count, average, and statistical queries
- **Responsive Design**: Clean UI with sidebar controls and debug mode
- **Sample Data**: Pre-seeded with realistic employee and customer data

## Architecture

The system follows a layered architecture:

```
┌─────────────────────────────────────────┐
│         Presentation Layer               │
│         (Streamlit UI)                   │
└─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────┐
│         Application Layer                │
│         (Query Service)                  │
└─────────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
┌──────────────────┐   ┌──────────────────┐
│   AI Service     │   │   Data Access    │
│   (Gemini API)   │   │   (SQLAlchemy)   │
└──────────────────┘   └──────────────────┘
        │                       │
        └───────────┬───────────┘
                    ▼
┌─────────────────────────────────────────┐
│         Data Layer                      │
│         (SQLite Database)               │
└─────────────────────────────────────────┘
```

### Data Flow

1. User types natural language question in Streamlit chat
2. Question sent to Gemini API with schema context
3. Gemini generates SQL query
4. SQL validated for security (SELECT-only, no injections)
5. Valid SQL executed against SQLite database via SQLAlchemy
6. Results formatted into human-friendly text
7. Response displayed in Streamlit UI

## Folder Structure

```
employee_knowledge_assistant/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore rules
├── README.md                       # Project documentation
│
├── config/
│   ├── __init__.py
│   └── settings.py                 # Configuration management
│
├── database/
│   ├── __init__.py
│   ├── connection.py               # SQLAlchemy connection setup
│   ├── models.py                   # ORM models (Employee, Customer)
│   ├── schema.py                   # Database schema initialization
│   └── seed_data.py                # Sample data generation
│
├── services/
│   ├── __init__.py
│   ├── ai_service.py               # Gemini API integration
│   ├── query_service.py            # Query orchestration
│   └── response_formatter.py      # Response formatting
│
├── prompts/
│   ├── __init__.py
│   └── sql_generation_prompt.txt   # Gemini system prompt
│
├── utils/
│   ├── __init__.py
│   ├── logger.py                   # Logging configuration
│   └── validators.py               # Input validation
│
└── tests/
    ├── __init__.py
    ├── test_models.py              # Model tests
    ├── test_ai_service.py          # AI service tests
    └── test_query_service.py       # Query service tests
```

## Installation Guide

### Prerequisites

- Python 3.8 or higher
- pip package manager
- Google Gemini API key

### Step 1: Clone or Navigate to Project

```bash
cd /Users/Yurirain/EmployeeKnowledgeAssistant
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- streamlit==1.31.0
- sqlalchemy==2.0.25
- google-generativeai==0.3.2
- python-dotenv==1.0.0
- python-dateutil==2.8.2
- sqlparse==0.4.4

### Step 3: Install Test Dependencies (Optional)

```bash
pip install pytest pytest-mock
```

## Environment Setup

### Step 1: Create Environment File

```bash
cp .env.example .env
```

### Step 2: Configure Environment Variables

Edit `.env` file and add your values:

```env
# Gemini API Configuration
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Database Configuration
DATABASE_PATH=employee_knowledge.db

# Logging Configuration
LOG_LEVEL=INFO
```

## Gemini API Setup

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Create a new API key
4. Copy the API key
5. Paste it into your `.env` file as `GEMINI_API_KEY`

## Database Setup

The database is automatically initialized when you run the application:

1. Tables are created automatically on first run
2. Sample data (20 employees, 20 customers) is seeded if database is empty
3. Database file is created at the location specified in `.env`

### Manual Database Reset (Development Only)

To reset the database and reseed data:

```python
from database.schema import reset_database
from database.seed_data import seed_all_data

reset_database()
seed_all_data()
```

## Running the Application

### Start the Streamlit Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

### Debug Mode

Enable debug mode in the sidebar to see:
- Generated SQL queries
- Query execution time

## Example User Questions

### Employee Queries

- "Tell me about Rahul Sharma"
- "Who works in HR?"
- "Which employees like cricket?"
- "Show employees older than 30"
- "List all software engineers"
- "How many employees work in IT?"
- "What is the average age of employees?"
- "Show employees with more than 5 years of experience"

### Customer Queries

- "List customers from Mumbai"
- "How many customers in Bangalore?"
- "Show customers who joined in 2023"

### Analytics Queries

- "How many employees in each department?"
- "What is the average experience by department?"
- "Count employees by designation"

## Security Features

### Multi-Layer SQL Validation

The system implements 7-layer security validation:

1. **Prompt-Level Constraints**: Instructs Gemini to only generate SELECT queries
2. **Multiple Statement Detection**: Rejects chained SQL statements
3. **Comment Detection**: Rejects SQL comments that could hide malicious code
4. **UNION Query Detection**: Rejects UNION queries
5. **PRAGMA Statement Detection**: Rejects PRAGMA statements
6. **ATTACH DATABASE Detection**: Rejects ATTACH DATABASE statements
7. **Subquery Validation**: Recursively checks subqueries for forbidden keywords

### Forbidden Keywords

The system blocks queries containing:
- INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE
- EXECUTE, EXEC, MERGE
- Comments (--, /* */)
- UNION, PRAGMA, ATTACH

### Input Validation

User questions are validated for:
- Length (max 500 characters)
- SQL injection patterns
- Empty input

## Future Improvements

- [ ] Add user authentication
- [ ] Implement persistent chat history
- [ ] Support for JOIN queries
- [ ] Export query results to CSV
- [ ] Add more analytics visualizations
- [ ] Support for multiple databases
- [ ] Query history and analytics dashboard
- [ ] Rate limiting for API calls
- [ ] Caching for frequently asked questions
- [ ] Support for natural language updates (INSERT/UPDATE with approval)

## Testing

Run the test suite:

```bash
pytest tests/
```

Run specific test file:

```bash
pytest tests/test_models.py
pytest tests/test_ai_service.py
pytest tests/test_query_service.py
```

## Troubleshooting

### Gemini API Errors

- Ensure your API key is valid and has credits
- Check that `GEMINI_API_KEY` is set in `.env`
- Verify internet connectivity

### Database Errors

- Check that the database file path is writable
- Ensure SQLite is properly installed
- Try resetting the database if schema issues occur

### Import Errors

- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check that you're running from the project root directory
- Verify Python version is 3.8 or higher

## License

This project is provided as-is for educational and demonstration purposes.

## Contact

For questions or issues, please refer to the project documentation or create an issue in the repository.

## Screenshots

### Home Screen

![Home](screenshots/home.png)

### HR Query Example

![HR Query](screenshots/hr-query.png)

### Cricket Query Example

![Cricket Query](screenshots/cricket-query.png)

