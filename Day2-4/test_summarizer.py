#!/usr/bin/env python3
"""
Test script for the Smart Summarizer Agent
"""

import os
from dotenv import load_dotenv
from smart_summarizer_app import WebArticleSummarizer

# Load environment variables
load_dotenv()

def test_summarizer():
    """
    Test the Smart Summarizer with a sample article
    """
    print("🧪 Testing Smart Summarizer Agent...")
    
    # Check if API key is available
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY not found in environment variables")
        print("Please create a .env file with your OpenAI API key:")
        print("OPENAI_API_KEY=your_api_key_here")
        return False
    
    try:
        # Initialize the summarizer
        summarizer = WebArticleSummarizer()
        print("✅ Summarizer initialized successfully")
        
        # Sample article text
        sample_text = """
        Artificial Intelligence (AI) has revolutionized numerous industries in recent years. 
        From healthcare to finance, AI technologies are being implemented to improve efficiency, 
        accuracy, and decision-making processes. Machine learning algorithms can now analyze 
        vast amounts of data to identify patterns and make predictions that were previously 
        impossible for humans to achieve. However, the rapid advancement of AI also brings 
        challenges such as ethical considerations, job displacement, and the need for proper 
        regulation. Organizations must balance the benefits of AI implementation with 
        responsible development practices to ensure positive outcomes for society.
        """
        
        print("\n📝 Testing different summary types...")
        
        # Test brief summary
        print("\n1. Brief Summary:")
        brief_summary = summarizer.summarize_article(sample_text, "brief")
        print(f"   {brief_summary}")
        
        # Test bullet points
        print("\n2. Bullet Points Summary:")
        bullet_summary = summarizer.summarize_article(sample_text, "bullet_points")
        print(f"   {bullet_summary}")
        
        # Test insights extraction
        print("\n3. Key Insights Extraction:")
        insights = summarizer.extract_key_insights(sample_text)
        print(f"   {insights}")
        
        print("\n✅ All tests completed successfully!")
        print("🚀 The Smart Summarizer is ready to use!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_summarizer()
    if success:
        print("\n🎉 Smart Summarizer is working perfectly!")
        print("You can now run the Streamlit app with:")
        print("streamlit run Day2-4/smart_summarizer_app.py")
    else:
        print("\n🔧 Please check your setup and try again.")
