# Smart Summarizer - AI-powered Web Article Summarization Tool

A powerful web application that uses AI to summarize online articles into concise key points. Built with Streamlit, LangChain, and OpenAI's GPT models.

## 🚀 Features

- **Web Article Extraction**: Automatically extract content from any URL
- **Multiple Summary Types**: Brief, detailed, bullet points, and executive summaries
- **Key Insights Extraction**: Automatically identify themes, insights, and actionable items
- **Long Article Support**: Handles articles of any length with intelligent chunking
- **Interactive UI**: Beautiful, responsive web interface
- **Download Support**: Export summaries as text files
- **Real-time Processing**: Live progress indicators and status updates

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone [your-repo-url]
   cd smart-summarizer
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the application**:
   ```bash
   streamlit run Day2-4/smart_summarizer_app.py
   ```

## 📖 Usage

1. **Open the web app** in your browser (usually `http://localhost:8501`)

2. **Choose your input method**:
   - **URL Input**: Paste any article URL
   - **Text Input**: Paste article content directly

3. **Configure settings** in the sidebar:
   - Select AI model (GPT-4o-mini, GPT-4o, GPT-3.5-turbo)
   - Choose summary type (brief, detailed, bullet points, executive)
   - Adjust creativity level
   - Enable/disable key insights extraction

4. **Click "Summarize Article"** and wait for processing

5. **View results**:
   - Read the generated summary
   - Explore key insights and themes
   - Download the summary as a text file

## 🎯 Summary Types

- **Brief**: 2-3 sentence overview
- **Detailed**: Comprehensive summary with main points and examples
- **Bullet Points**: Key information in bullet format
- **Executive**: Business-focused summary with recommendations

## 🔧 Advanced Features

- **Smart Content Extraction**: Automatically detects article content from various website structures
- **Long Article Handling**: Intelligently chunks long articles for better processing
- **Metadata Display**: Shows word count, reading time, and other statistics
- **Error Handling**: Graceful error handling with helpful messages
- **Responsive Design**: Works on desktop, tablet, and mobile devices

## 📊 Key Insights Extraction

The app automatically extracts:
- **Main Themes**: Primary topics discussed
- **Key Insights**: Important takeaways
- **Important Facts**: Notable data points
- **Actionable Items**: Specific recommendations
- **Sentiment Analysis**: Overall tone of the article
- **Complexity Level**: Reading difficulty assessment

## 🚀 Deployment

### Local Development
```bash
streamlit run Day2-4/smart_summarizer_app.py
```

### Streamlit Cloud
1. Push your code to GitHub
2. Connect your repository to Streamlit Cloud
3. Add your `OPENAI_API_KEY` in the secrets section
4. Deploy!

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "Day2-4/smart_summarizer_app.py"]
```

## 🔑 API Key Setup

1. Get your OpenAI API key from [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a `.env` file in your project root:
   ```env
   OPENAI_API_KEY=sk-your-api-key-here
   ```
3. Make sure the `.env` file is in your `.gitignore` for security

## 📁 Project Structure

```
smart-summarizer/
├── Day2-4/
│   ├── smart_summarizer_app.py    # Main Streamlit application
│   ├── Smart_Summarizer_Agent.py # Core summarization logic
│   └── README.md                  # This file
├── requirements.txt               # Python dependencies
├── .env                          # Environment variables (create this)
└── test.py                       # Basic LLM test script
```

## 🎨 Customization

### Adding New Summary Types
Edit the `prompts` dictionary in `smart_summarizer_app.py`:

```python
"custom": ChatPromptTemplate.from_template("""
Your custom prompt here:
{text}
""")
```

### Styling
Modify the CSS in the `st.markdown()` section to customize the appearance.

### Adding New Features
The modular design makes it easy to add new features like:
- PDF processing
- Multiple language support
- Custom output formats
- Integration with other APIs

## 🐛 Troubleshooting

### Common Issues

1. **API Key Error**: Make sure your OpenAI API key is correctly set in the `.env` file
2. **URL Not Working**: Some websites block automated requests; try a different article
3. **Content Not Found**: The app tries multiple selectors; some sites may not be compatible
4. **Long Processing Time**: Large articles take longer; this is normal

### Getting Help

- Check the Streamlit documentation for UI issues
- Review LangChain documentation for AI model issues
- Ensure all dependencies are installed correctly

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For support, please open an issue on GitHub or contact the development team.

---

**Built with ❤️ using Streamlit, LangChain, and OpenAI**
