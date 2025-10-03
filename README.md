# PDF Learning Platform

A hackathon-ready AI-powered learning platform that transforms PDFs into interactive learning experiences with enhanced quizzes and real video recommendations.

## Features

- **Native PDF Understanding**: Gemini 2.5 Flash Lite processes PDFs with vision capabilities
- **Smart Topic Extraction**: AI analyzes text, images, diagrams, and charts to identify key topics
- **Enhanced Quizzes**: Combines PDF content with Perplexity research for comprehensive questions
- **Real Video Search**: Perplexity API finds actual educational YouTube videos
- **Responsive Design**: Clean, modern UI that works on all devices

## Quick Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up API Keys**:
   - **Gemini API**: Get from [Google AI Studio](https://makersuite.google.com/app/apikey)
   - **Perplexity API**: Get from [Perplexity AI](https://www.perplexity.ai/settings/api)

3. **Set Environment Variables**:
   ```bash
   # Windows
   set GEMINI_API_KEY=your_gemini_api_key_here
   set PERPLEXITY_API_KEY=your_perplexity_api_key_here
   
   # Mac/Linux
   export GEMINI_API_KEY=your_gemini_api_key_here
   export PERPLEXITY_API_KEY=your_perplexity_api_key_here
   ```

4. **Run the Application**:
   ```bash
   python app.py
   ```

5. **Open in Browser**:
   Visit `http://localhost:5000`

## How It Works

1. **Upload PDF**: Drag and drop or select a PDF file (up to 50MB)
2. **Native AI Processing**: Gemini 2.5 Flash Lite understands the entire document including visuals
3. **Enhanced Learning**: 
   - Click on any topic to access enhanced content
   - Take research-backed quizzes with contextual questions
   - Watch real educational videos found by Perplexity AI

## Tech Stack

- **Backend**: Python Flask
- **AI Processing**: Google Gemini 2.5 Flash Lite (native PDF understanding)
- **Research & Videos**: Perplexity AI API
- **Frontend**: HTML, CSS, JavaScript
- **Icons**: Font Awesome
- **Styling**: Modern CSS with smooth animations

## Project Structure

```
pdf-learning-platform/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   ├── index.html        # Home page with upload
│   └── topic.html        # Topic page with quiz/videos
├── static/
│   └── style.css         # All styling
└── uploads/              # PDF storage (created automatically)
```

## API Endpoints

- `GET /` - Main upload page
- `POST /upload` - Upload and process PDF
- `GET /topics` - Get extracted topics
- `GET /quiz/<topic_id>` - Get quiz for specific topic
- `GET /videos/<topic_id>` - Get videos for specific topic
- `GET /topic/<topic_id>` - Topic detail page

## Customization

### Adding Real YouTube Search
Replace the demo video function in `app.py` with actual YouTube Data API integration:

```python
def search_youtube_videos(self, topic_title):
    # Use YouTube Data API v3
    youtube = build('youtube', 'v3', developerKey='YOUR_YOUTUBE_API_KEY')
    request = youtube.search().list(
        part='snippet',
        q=f"{topic_title} tutorial education",
        type='video',
        maxResults=5
    )
    response = request.execute()
    # Process and return video data
```

### Improving Topic Extraction
Enhance the Gemini prompts in `extract_topics_with_gemini()` for better topic identification based on your specific domain.

## Deployment Notes

For hackathon deployment:
- Use environment variables for API keys
- Consider using Heroku, Vercel, or similar platforms
- Ensure PDF upload limits are appropriate for your hosting

## Troubleshooting

- **PDF not processing**: Check file size (max 16MB) and format
- **No topics extracted**: Verify Gemini API key is set correctly
- **Quizzes not loading**: Check API key and internet connection
- **Videos not showing**: Currently shows demo videos; implement YouTube API for real videos

## License

MIT License - Perfect for hackathon use and further development.
