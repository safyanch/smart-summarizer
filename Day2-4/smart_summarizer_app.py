import streamlit as st
import requests
from bs4 import BeautifulSoup
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import json
import time
from urllib.parse import urlparse
import re
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO
import base64

# Load environment variables
load_dotenv()

class WebArticleSummarizer:
    """
    A web-based article summarizer that can extract and summarize content from URLs
    """
    
    def __init__(self, model_name: str = "gpt-4o-mini", temperature: float = 0.3):
        """
        Initialize the Web Article Summarizer
        
        Args:
            model_name: The LLM model to use
            temperature: Temperature for response generation
        """
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=temperature,
            max_tokens=2000
        )
        
        # Text splitter for handling long articles
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=4000,
            chunk_overlap=200,
            length_function=len
        )
        
        # Different prompt templates for different summary types
        self.prompts = {
            "brief": ChatPromptTemplate.from_template("""
            Provide a brief summary of the following article in 2-3 sentences:
            
            Article: {text}
            
            Summary:
            """),
            
            "detailed": ChatPromptTemplate.from_template("""
            Provide a detailed summary of the following article, including:
            - Main points and key arguments
            - Important details and examples
            - Conclusions or recommendations
            
            Article: {text}
            
            Detailed Summary:
            """),
            
            "bullet_points": ChatPromptTemplate.from_template("""
            Summarize the following article as bullet points, highlighting the key information:
            
            Article: {text}
            
            Key Points:
            """),
            
            "executive": ChatPromptTemplate.from_template("""
            Create an executive summary of the following article suitable for business executives:
            - Start with a one-sentence overview
            - Include key findings and implications
            - End with actionable recommendations
            
            Article: {text}
            
            Executive Summary:
            """)
        }
    
    def extract_article_content(self, url: str) -> dict:
        """
        Extract article content from a URL
        
        Args:
            url: The URL to extract content from
            
        Returns:
            Dictionary containing title, content, and metadata
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Try to find the main content
            title = ""
            content = ""
            
            # Try different selectors for title
            title_selectors = ['h1', 'title', '.article-title', '.post-title', '.entry-title']
            for selector in title_selectors:
                title_elem = soup.select_one(selector)
                if title_elem:
                    title = title_elem.get_text().strip()
                    break
            
            # Try different selectors for content
            content_selectors = [
                'article', '.article-content', '.post-content', '.entry-content',
                '.content', 'main', '.main-content', '.article-body'
            ]
            
            for selector in content_selectors:
                content_elem = soup.select_one(selector)
                if content_elem:
                    content = content_elem.get_text().strip()
                    break
            
            # If no specific content found, try to get all paragraphs
            if not content:
                paragraphs = soup.find_all('p')
                content = ' '.join([p.get_text().strip() for p in paragraphs])
            
            # Clean up the content
            content = re.sub(r'\s+', ' ', content).strip()
            
            return {
                'title': title,
                'content': content,
                'url': url,
                'word_count': len(content.split()),
                'char_count': len(content)
            }
            
        except Exception as e:
            raise Exception(f"Error extracting content from URL: {str(e)}")
    
    def summarize_article(self, article_content: str, summary_type: str = "brief") -> str:
        """
        Summarize article content using the specified summary type
        
        Args:
            article_content: The article content to summarize
            summary_type: Type of summary (brief, detailed, bullet_points, executive)
            
        Returns:
            The generated summary
        """
        if summary_type not in self.prompts:
            raise ValueError(f"Invalid summary type. Choose from: {list(self.prompts.keys())}")
        
        # Create the chain
        chain = self.prompts[summary_type] | self.llm | StrOutputParser()
        
        # Generate summary
        summary = chain.invoke({"text": article_content})
        return summary
    
    def summarize_long_article(self, article_content: str, summary_type: str = "detailed") -> str:
        """
        Summarize a long article by splitting it into chunks and summarizing each chunk,
        then creating a final summary
        
        Args:
            article_content: The article content to summarize
            summary_type: Type of summary to use for each chunk
            
        Returns:
            The final summary of the entire article
        """
        # Split the content into chunks
        chunks = self.text_splitter.split_text(article_content)
        
        if len(chunks) == 1:
            # If only one chunk, use regular summarization
            return self.summarize_article(article_content, summary_type)
        
        # Summarize each chunk
        chunk_summaries = []
        for i, chunk in enumerate(chunks):
            chunk_summary = self.summarize_article(chunk, summary_type)
            chunk_summaries.append(f"Section {i+1} Summary:\n{chunk_summary}\n")
        
        # Combine all chunk summaries
        combined_summaries = "\n".join(chunk_summaries)
        
        # Create a final summary of all chunk summaries
        final_prompt = ChatPromptTemplate.from_template("""
        Create a comprehensive summary based on the following section summaries:
        
        {combined_summaries}
        
        Provide a coherent final summary that captures the main themes and key points:
        """)
        
        final_chain = final_prompt | self.llm | StrOutputParser()
        final_summary = final_chain.invoke({"combined_summaries": combined_summaries})
        
        return final_summary
    
    def extract_key_insights(self, article_content: str) -> dict:
        """
        Extract key insights, themes, and important information from article
        
        Args:
            article_content: The article content to analyze
            
        Returns:
            Dictionary containing key insights and themes
        """
        insights_prompt = ChatPromptTemplate.from_template("""
        Analyze the following article and extract key insights in JSON format:
        {{
            "main_themes": ["theme1", "theme2", "theme3"],
            "key_insights": ["insight1", "insight2", "insight3"],
            "important_facts": ["fact1", "fact2", "fact3"],
            "actionable_items": ["action1", "action2", "action3"],
            "sentiment": "positive/negative/neutral",
            "complexity_level": "low/medium/high"
        }}
        
        Article: {text}
        
        Analysis:
        """)
        
        chain = insights_prompt | self.llm | StrOutputParser()
        analysis = chain.invoke({"text": article_content})
        
        try:
            # Try to parse as JSON
            return json.loads(analysis)
        except json.JSONDecodeError:
            # If JSON parsing fails, return the raw analysis
            return {"raw_analysis": analysis}
    
    def generate_pdf_report(self, article_data: dict, summary: str, insights: dict = None) -> bytes:
        """
        Generate a PDF report of the article summary
        
        Args:
            article_data: Dictionary containing article metadata
            summary: The generated summary
            insights: Dictionary containing key insights
            
        Returns:
            PDF content as bytes
        """
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # Get styles
        styles = getSampleStyleSheet()
        
        # Create custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            textColor=colors.darkblue,
            alignment=1  # Center alignment
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.darkblue
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            leading=14
        )
        
        # Build content
        story = []
        
        # Title
        story.append(Paragraph("Smart Summarizer Report", title_style))
        story.append(Spacer(1, 20))
        
        # Article metadata
        story.append(Paragraph("Article Information", heading_style))
        story.append(Paragraph(f"<b>Title:</b> {article_data.get('title', 'Unknown Title')}", body_style))
        story.append(Paragraph(f"<b>URL:</b> {article_data.get('url', 'N/A')}", body_style))
        story.append(Paragraph(f"<b>Word Count:</b> {article_data.get('word_count', 0):,}", body_style))
        story.append(Paragraph(f"<b>Character Count:</b> {article_data.get('char_count', 0):,}", body_style))
        story.append(Spacer(1, 20))
        
        # Summary
        story.append(Paragraph("Summary", heading_style))
        story.append(Paragraph(summary, body_style))
        story.append(Spacer(1, 20))
        
        # Key Insights
        if insights and 'raw_analysis' not in insights:
            story.append(Paragraph("Key Insights", heading_style))
            
            for key, value in insights.items():
                if isinstance(value, list) and value:
                    story.append(Paragraph(f"<b>{key.replace('_', ' ').title()}:</b>", body_style))
                    for item in value:
                        story.append(Paragraph(f"• {item}", body_style))
                    story.append(Spacer(1, 10))
                elif isinstance(value, str) and value:
                    story.append(Paragraph(f"<b>{key.replace('_', ' ').title()}:</b> {value}", body_style))
                    story.append(Spacer(1, 10))
        
        # Footer
        story.append(PageBreak())
        story.append(Paragraph("Generated by Smart Summarizer", 
                               ParagraphStyle('Footer', parent=styles['Normal'], 
                                             fontSize=8, textColor=colors.grey, alignment=1)))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()


def main():
    """
    Streamlit web application for Smart Article Summarizer
    """
    # Page configuration
    st.set_page_config(
        page_title="Smart Summarizer - AI-powered Web Article Summarization",
        page_icon="📰",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .summary-box {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 0.75rem;
        border-left: 5px solid #1f77b4;
        margin: 1.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        line-height: 1.6;
        font-size: 1.1rem;
    }
    .insight-card {
        background-color: #e8f4fd;
        padding: 0.75rem;
        border-radius: 0.5rem;
        margin: 0.75rem 0;
        border-left: 3px solid #1f77b4;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .summary-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #1f77b4;
        margin-bottom: 1rem;
        border-bottom: 2px solid #1f77b4;
        padding-bottom: 0.5rem;
    }
    .insight-section {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
        border: 1px solid #d0e7ff;
    }
    .metadata-box {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 0.5rem;
        border: 1px solid #ddd;
        margin: 1rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<h1 class="main-header">📰 Smart Summarizer</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">AI-powered Web Article Summarization Tool</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Model selection
        model_choice = st.selectbox(
            "Select AI Model",
            ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
            help="Choose the OpenAI model for summarization"
        )
        
        # Temperature setting
        temperature = st.slider(
            "Creativity Level",
            min_value=0.0,
            max_value=1.0,
            value=0.3,
            step=0.1,
            help="Higher values make responses more creative but less focused"
        )
        
        # Summary type
        summary_type = st.selectbox(
            "Summary Type",
            ["brief", "detailed", "bullet_points", "executive"],
            help="Choose the type of summary you want"
        )
        
        # Advanced options
        st.header("🔧 Advanced Options")
        extract_insights = st.checkbox("Extract Key Insights", value=True)
        show_metadata = st.checkbox("Show Article Metadata", value=True)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📝 Input")
        
        # URL input
        url = st.text_input(
            "Article URL",
            placeholder="https://example.com/article",
            help="Enter the URL of the article you want to summarize"
        )
        
        # Text input (alternative)
        st.subheader("Or Paste Article Text")
        article_text = st.text_area(
            "Article Content",
            height=200,
            placeholder="Paste your article content here...",
            help="Alternative to URL: paste the article content directly"
        )
    
    with col2:
        st.header("📊 Quick Stats")
        if 'article_data' in st.session_state:
            data = st.session_state.article_data
            st.metric("Word Count", f"{data.get('word_count', 0):,}")
            st.metric("Character Count", f"{data.get('char_count', 0):,}")
            st.metric("Reading Time", f"{data.get('word_count', 0) // 200} min")
    
    # Process button
    if st.button("🚀 Summarize Article", type="primary", use_container_width=True):
        if not url and not article_text:
            st.error("Please provide either a URL or paste article content.")
        else:
            try:
                # Initialize summarizer
                summarizer = WebArticleSummarizer(
                    model_name=model_choice,
                    temperature=temperature
                )
                
                # Extract content
                with st.spinner("Extracting article content..."):
                    if url:
                        article_data = summarizer.extract_article_content(url)
                        content = article_data['content']
                        st.session_state.article_data = article_data
                    else:
                        content = article_text
                        st.session_state.article_data = {
                            'title': 'Custom Article',
                            'content': content,
                            'word_count': len(content.split()),
                            'char_count': len(content)
                        }
                
                if not content.strip():
                    st.error("No content found. Please check the URL or try a different article.")
                else:
                    # Show article info
                    if show_metadata and 'article_data' in st.session_state:
                        data = st.session_state.article_data
                        st.success(f"✅ Successfully extracted: {data.get('title', 'Unknown Title')}")
                    
                    # Generate summary
                    with st.spinner("Generating summary..."):
                        if len(content.split()) > 2000:  # Long article
                            summary = summarizer.summarize_long_article(content, summary_type)
                        else:
                            summary = summarizer.summarize_article(content, summary_type)
                    
                    # Display summary with improved formatting
                    st.markdown('<h2 class="summary-header">📋 Summary</h2>', unsafe_allow_html=True)
                    st.markdown(f'<div class="summary-box">{summary}</div>', unsafe_allow_html=True)
                    
                    # Extract insights if requested
                    if extract_insights:
                        with st.spinner("Extracting key insights..."):
                            insights = summarizer.extract_key_insights(content)
                        
                        st.markdown('<h2 class="summary-header">🔍 Key Insights</h2>', unsafe_allow_html=True)
                        
                        if 'raw_analysis' in insights:
                            st.markdown(f'<div class="summary-box">{insights["raw_analysis"]}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="insight-section">', unsafe_allow_html=True)
                            col1, col2 = st.columns(2)
                            
                            with col1:
                                if 'main_themes' in insights:
                                    st.markdown('<h3 style="color: #1f77b4; margin-bottom: 1rem;">🎯 Main Themes</h3>', unsafe_allow_html=True)
                                    for theme in insights['main_themes']:
                                        st.markdown(f'<div class="insight-card">• {theme}</div>', unsafe_allow_html=True)
                                
                                if 'key_insights' in insights:
                                    st.markdown('<h3 style="color: #1f77b4; margin-bottom: 1rem;">💡 Key Insights</h3>', unsafe_allow_html=True)
                                    for insight in insights['key_insights']:
                                        st.markdown(f'<div class="insight-card">• {insight}</div>', unsafe_allow_html=True)
                            
                            with col2:
                                if 'important_facts' in insights:
                                    st.markdown('<h3 style="color: #1f77b4; margin-bottom: 1rem;">📊 Important Facts</h3>', unsafe_allow_html=True)
                                    for fact in insights['important_facts']:
                                        st.markdown(f'<div class="insight-card">• {fact}</div>', unsafe_allow_html=True)
                                
                                if 'actionable_items' in insights:
                                    st.markdown('<h3 style="color: #1f77b4; margin-bottom: 1rem;">✅ Actionable Items</h3>', unsafe_allow_html=True)
                                    for action in insights['actionable_items']:
                                        st.markdown(f'<div class="insight-card">• {action}</div>', unsafe_allow_html=True)
                            
                            # Sentiment and complexity
                            if 'sentiment' in insights or 'complexity_level' in insights:
                                st.markdown('<div style="margin-top: 1rem;">', unsafe_allow_html=True)
                                col1, col2 = st.columns(2)
                                if 'sentiment' in insights:
                                    col1.metric("Sentiment", insights['sentiment'].title())
                                if 'complexity_level' in insights:
                                    col2.metric("Complexity", insights['complexity_level'].title())
                                st.markdown('</div>', unsafe_allow_html=True)
                            
                            st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Download options
                    st.markdown('<h2 class="summary-header">💾 Download Options</h2>', unsafe_allow_html=True)
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Text download
                        summary_text = f"Article Summary\n{'='*50}\n\n{summary}\n\n"
                        if extract_insights and 'raw_analysis' not in insights:
                            summary_text += f"Key Insights\n{'='*50}\n\n"
                            for key, value in insights.items():
                                if isinstance(value, list):
                                    summary_text += f"{key.replace('_', ' ').title()}:\n"
                                    for item in value:
                                        summary_text += f"• {item}\n"
                                    summary_text += "\n"
                        
                        st.download_button(
                            label="📄 Download as Text",
                            data=summary_text,
                            file_name=f"article_summary_{int(time.time())}.txt",
                            mime="text/plain",
                            use_container_width=True
                        )
                    
                    with col2:
                        # PDF download
                        try:
                            pdf_data = summarizer.generate_pdf_report(
                                st.session_state.article_data, 
                                summary, 
                                insights if extract_insights else None
                            )
                            
                            st.download_button(
                                label="📋 Download as PDF",
                                data=pdf_data,
                                file_name=f"article_summary_{int(time.time())}.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )
                        except Exception as e:
                            st.error(f"PDF generation failed: {str(e)}")
                            st.info("Please try the text download option instead.")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.info("Please check your OpenAI API key in the .env file and ensure the URL is accessible.")
    
    # GitHub Push Section
    st.markdown("---")
    st.markdown('<h2 class="summary-header">🚀 Deploy to GitHub</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="metadata-box">
    <h3>📋 Steps to Deploy Your Smart Summarizer:</h3>
    <ol>
        <li><strong>Create GitHub Repository:</strong> Go to <a href="https://github.com/new" target="_blank">GitHub</a> and create a new repository</li>
        <li><strong>Initialize Git:</strong> Run these commands in your terminal:</li>
    </ol>
    </div>
    """, unsafe_allow_html=True)
    
    # GitHub commands
    st.code("""
# Initialize git repository
git init

# Add all files
git add .

# Commit changes
git commit -m "Initial commit: Smart Summarizer App"

# Add remote origin (replace with your GitHub repo URL)
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Push to GitHub
git push -u origin main
    """, language="bash")
    
    st.markdown("""
    <div class="metadata-box">
    <h3>🔑 GitHub Credentials Setup:</h3>
    <p><strong>Option 1: Personal Access Token (Recommended)</strong></p>
    <ol>
        <li>Go to GitHub Settings → Developer settings → Personal access tokens</li>
        <li>Generate new token with 'repo' permissions</li>
        <li>Use token as password when prompted</li>
    </ol>
    <p><strong>Option 2: SSH Key (Advanced)</strong></p>
    <ol>
        <li>Generate SSH key: <code>ssh-keygen -t ed25519 -C "your_email@example.com"</code></li>
        <li>Add to GitHub: Settings → SSH and GPG keys</li>
        <li>Use SSH URL: <code>git@github.com:USERNAME/REPO.git</code></li>
    </ol>
    </div>
    """, unsafe_allow_html=True)
    
    # Deployment options
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="insight-section">
        <h3>🌐 Streamlit Cloud Deployment:</h3>
        <ol>
            <li>Push code to GitHub</li>
            <li>Go to <a href="https://share.streamlit.io" target="_blank">share.streamlit.io</a></li>
            <li>Connect your GitHub repository</li>
            <li>Add secrets: <code>OPENAI_API_KEY</code></li>
            <li>Deploy!</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="insight-section">
        <h3>🐳 Docker Deployment:</h3>
        <ol>
            <li>Create Dockerfile</li>
            <li>Build image: <code>docker build -t smart-summarizer .</code></li>
            <li>Run container: <code>docker run -p 8501:8501 smart-summarizer</code></li>
            <li>Deploy to cloud provider</li>
        </ol>
        </div>
        """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
        <p>Built with ❤️ using Streamlit, LangChain, and OpenAI</p>
        <p>Perfect for professionals, researchers, and content creators</p>
        <p><strong>Ready to deploy? Follow the steps above! 🚀</strong></p>
        </div>
        """,
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
