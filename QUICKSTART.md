# 🚀 Quick Start Guide - Enhanced PDF Learning Platform

## ⚡ Get Running in 5 Minutes

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get Your API Keys

**Gemini API (Required)**
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a free API key
3. Copy the key

**Perplexity API (Recommended for enhanced features)**
1. Visit [Perplexity AI](https://www.perplexity.ai/settings/api)
2. Sign up and get your API key
3. Copy the key

### 3. Set Your API Keys
**Environment Variables (Recommended)**
```bash
# Windows
set GEMINI_API_KEY=your_gemini_api_key_here
set PERPLEXITY_API_KEY=your_perplexity_api_key_here

# Mac/Linux  
export GEMINI_API_KEY=your_gemini_api_key_here
export PERPLEXITY_API_KEY=your_perplexity_api_key_here
```

**Direct in Code (Alternative)**
Edit `app.py` lines 16-17:
```python
GEMINI_API_KEY = "your_gemini_api_key_here"
PERPLEXITY_API_KEY = "your_perplexity_api_key_here"
```

### 4. Run the App
```bash
python app.py
```

### 5. Open in Browser
Visit: **http://localhost:5000**

## 🎯 How to Use

1. **Upload PDF**: Drag & drop or click to select your educational PDF (up to 50MB)
2. **Native AI Processing**: Gemini 2.5 Flash Lite analyzes the entire document (20-60 seconds)
3. **Explore Topics**: Click on any topic card to access enhanced content
4. **Enhanced Quizzes**: Test knowledge with research-backed questions
5. **Real Videos**: Watch actual educational videos found by Perplexity AI

## 🔧 Troubleshooting

**PDF not processing?**
- Check file size (max 50MB for Gemini 2.5)
- Ensure it's a valid PDF
- Check console for errors
- Verify Gemini API key is set

**No topics extracted?**
- Verify your Gemini API key is correct
- Check your internet connection
- Look at terminal output for error messages
- Try a different PDF

**Quizzes basic/repetitive?**
- Set your Perplexity API key for enhanced questions
- Check browser console (F12) for API errors
- Fallback mode uses basic questions

**Videos showing demo content?**
- Set your Perplexity API key for real video search
- Check Perplexity API quota and status
- Fallback mode uses demo video IDs

## 📁 Project Structure
```
pdf-learning-platform/
├── app.py              # Main Flask app
├── requirements.txt    # Dependencies
├── templates/
│   ├── index.html     # Upload page
│   └── topic.html     # Quiz/video page
├── static/
│   └── style.css      # All styling
├── uploads/           # PDF storage
└── test_app.py        # Test script
```

## 🎨 Enhanced Features

✅ **Native PDF Understanding** (Gemini 2.5 Flash Lite)
✅ **Vision-Based Topic Extraction** (analyzes images, charts, diagrams)
✅ **Research-Enhanced Quizzes** (Perplexity + Gemini)
✅ **Real Video Search** (Perplexity API)
✅ **Responsive Design** 
✅ **Modern UI/UX**
✅ **Fallback Modes** (works even without all APIs)

## 🚀 For Hackathons

This is hackathon-ready! It:
- Uses cutting-edge AI (Gemini 2.5 Flash Lite)
- Works without complex setup
- Has intelligent fallback modes
- Looks professional with smooth animations
- Demonstrates multi-AI integration
- Processes large PDFs (up to 50MB)

## 🔮 Next Steps

Want to enhance it? Add:
- User accounts and progress tracking
- PDF text highlighting and annotations
- More quiz question types (true/false, fill-in-blank)
- Export quiz results to PDF/CSV
- Multiple language support
- Voice narration of content
- Collaborative study rooms

**Happy Learning! 🎓**
