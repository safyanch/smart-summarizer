#!/usr/bin/env python3
"""
Test script for PDF generation functionality
"""

import os
from dotenv import load_dotenv
from smart_summarizer_app import WebArticleSummarizer

# Load environment variables
load_dotenv()

def test_pdf_generation():
    """
    Test the PDF generation functionality
    """
    print("🧪 Testing PDF Generation...")
    
    # Check if API key is available
    if not os.getenv('OPENAI_API_KEY'):
        print("❌ Error: OPENAI_API_KEY not found in environment variables")
        return False
    
    try:
        # Initialize the summarizer
        summarizer = WebArticleSummarizer()
        print("✅ Summarizer initialized successfully")
        
        # Sample article data
        article_data = {
            'title': 'Test Article',
            'url': 'https://example.com/test',
            'word_count': 150,
            'char_count': 800
        }
        
        # Sample summary
        summary = "This is a test summary of an article about artificial intelligence and its impact on modern society."
        
        # Sample insights
        insights = {
            'main_themes': ['Artificial Intelligence', 'Technology Impact', 'Society'],
            'key_insights': ['AI is transforming industries', 'Ethical considerations are important'],
            'important_facts': ['AI adoption is increasing', 'Job market is evolving'],
            'actionable_items': ['Learn AI skills', 'Stay updated with trends'],
            'sentiment': 'positive',
            'complexity_level': 'medium'
        }
        
        print("📄 Generating PDF...")
        
        # Generate PDF
        pdf_data = summarizer.generate_pdf_report(article_data, summary, insights)
        
        # Save PDF to file for testing
        with open('test_summary.pdf', 'wb') as f:
            f.write(pdf_data)
        
        print(f"✅ PDF generated successfully! Size: {len(pdf_data)} bytes")
        print("📁 Test PDF saved as 'test_summary.pdf'")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during PDF generation: {str(e)}")
        return False

if __name__ == "__main__":
    success = test_pdf_generation()
    if success:
        print("\n🎉 PDF generation is working perfectly!")
    else:
        print("\n🔧 Please check your setup and try again.")
