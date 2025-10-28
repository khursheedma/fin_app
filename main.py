# ============================================================================
# FILE 8: main.py - Application Entry Point
# ============================================================================

from app import FinnieApp
from config import Config
import streamlit as st


def main():
    """Main entry point"""
    try:
        # Validate configuration
        Config.validate()
        
        # Initialize and run app
        app = FinnieApp()
        app.run()
        
    except ValueError as e:
        st.error(f"Configuration Error: {e}")
        st.info("Please set OPENAI_API_KEY in your environment variables or .env file")
        st.stop()
    except Exception as e:
        st.error(f"Application Error: {e}")
        st.stop()

if __name__ == "__main__":
    main()

