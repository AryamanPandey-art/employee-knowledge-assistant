import streamlit as st
import time

from services.query_service import get_query_service
from services.response_formatter import get_response_formatter
from database.schema import init_database
from database.seed_data import seed_all_data
from database.connection import get_session_factory
from database.models import Employee


# Page configuration
st.set_page_config(
    page_title="Employee Knowledge Assistant",
    page_icon="🤖",
    layout="wide"
)


def initialize_database_if_needed():
    """Initialize database and seed data if needed."""
    if 'db_initialized' not in st.session_state:
        with st.spinner("Initializing database..."):
            try:
                # Initialize database schema
                init_database()
                
                # Check if database is empty
                SessionLocal = get_session_factory()
                db = SessionLocal()
                employee_count = db.query(Employee).count()
                db.close()
                
                # Seed data if empty
                if employee_count == 0:
                    seed_all_data()
                    st.success("✓ Database initialized with sample data")
                else:
                    st.success("✓ Database ready")
                
                st.session_state.db_initialized = True
                
            except Exception as e:
                st.error(f"Failed to initialize database: {e}")


def display_chat_history():
    """Display chat history from session state."""
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])


def process_user_question(question: str):
    """Process user question and display response."""
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": question})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(question)
    
    # Generate assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            start_time = time.time()
            
            # Process query
            query_service = get_query_service()
            query_result = query_service.process_query(question)
            
            # Format response
            if query_result['success']:
                response_formatter = get_response_formatter()
                response = response_formatter.format_result(query_result)
            else:
                response = query_result['error']
            
            execution_time = time.time() - start_time
            
            # Display response
            st.markdown(response)
            
            # Show debug info if enabled
            if st.session_state.get('show_debug', False):
                st.divider()
                st.caption(f"⏱️ Execution time: {execution_time:.2f}s")
                if query_result.get('sql'):
                    st.caption(f"📝 Generated SQL: `{query_result['sql']}`")
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})


def main():
    """Main application entry point."""
    
    # Initialize session state
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'show_debug' not in st.session_state:
        st.session_state.show_debug = False
    
    # Initialize database
    initialize_database_if_needed()
    
    # Sidebar
    with st.sidebar:
        st.title("🤖 Employee Knowledge Assistant")
        st.markdown("---")
        
        # Clear chat button
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        
        # Debug toggle
        st.session_state.show_debug = st.toggle("🔧 Show Debug Info", value=False)
        
        st.markdown("---")
        st.markdown("### About")
        st.markdown("""
        This AI-powered assistant helps you query employee and customer information using natural language.
        
        **Example questions:**
        - Tell me about Rahul Sharma
        - Who works in HR?
        - Which employees like cricket?
        - Show employees older than 30
        - List all software engineers
        - How many employees in IT?
        """)
    
    # Main chat interface
    st.title("💬 Chat with Employee Knowledge Assistant")
    
    # Display welcome message if no messages
    if len(st.session_state.messages) == 0:
        st.markdown("""
        👋 Welcome! I'm your AI-powered Employee Knowledge Assistant.
        
        Ask me anything about employees or customers, and I'll query the database for you.
        
        **Try asking:**
        - "Tell me about Rahul Sharma"
        - "Who works in HR?"
        - "Which employees like cricket?"
        - "Show employees older than 30"
        """)
    
    # Display chat history
    display_chat_history()
    
    # Chat input
    if question := st.chat_input("Ask a question about employees or customers..."):
        process_user_question(question)


if __name__ == "__main__":
    main()
