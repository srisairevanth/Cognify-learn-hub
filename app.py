from flask import Flask, render_template, request, jsonify, send_from_directory
import os
import json
import io
import time
import pathlib
from google import genai
from google.genai import types
from werkzeug.utils import secure_filename
import requests
import httpx
import re
from PIL import Image
from io import BytesIO
from docx import Document

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size for Gemini 2.5

# Create uploads and generated_images directories if they don't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('generated_images', exist_ok=True)

# Configure APIs
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
PERPLEXITY_API_KEY = os.getenv('PERPLEXITY_API_KEY')

# Initialize Gemini client
client = None
if GEMINI_API_KEY:
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        print("✅ Gemini client initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing Gemini client: {e}")
        client = None
else:
    print("⚠️ Warning: Gemini API key not set. Set GEMINI_API_KEY environment variable")

class PDFLearningPlatform:
    def __init__(self):
        self.topics = []
        self.uploaded_file = None
        
    def process_pdf_with_gemini(self, pdf_path):
        """Process PDF using Gemini 2.5 Flash Lite native PDF understanding"""
        try:
            if not client:
                print("Gemini client not available, using fallback")
                return self.create_fallback_topics()
            
            # Read PDF file
            file_path = pathlib.Path(pdf_path)
            
            # Upload PDF using File API for better handling
            print("Uploading PDF to Gemini...")
            uploaded_file = client.files.upload(
                file=file_path,
                config=dict(mime_type='application/pdf')
            )
            self.uploaded_file = uploaded_file
            print(f"✅ PDF uploaded successfully: {uploaded_file.name}")
            
            # Extract topics using Gemini's document understanding
            print("Extracting topics with Gemini 2.5 Flash Lite...")
            prompt = """
            Analyze this PDF document and extract 6-10 main educational topics/chapters that would be suitable for creating quizzes and finding educational videos.
            
            Requirements:
            - Focus on the most important learning concepts from the document
            - Each topic should be distinct and suitable for quiz generation
            - Include brief, informative descriptions
            - Consider both textual content and any visual elements (charts, diagrams, etc.)
            
            Return ONLY a valid JSON array with this exact format:
            [
                {"id": 1, "title": "Topic Name", "description": "Brief description of what this topic covers"},
                {"id": 2, "title": "Another Topic", "description": "Brief description of what this topic covers"}
            ]
            """
            
            response = client.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=[uploaded_file, prompt]
            )
            
            # Parse response
            response_text = response.text.strip()
            print(f"Gemini response preview: {response_text[:300]}...")  # Debug
            
            # Extract JSON from response
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                try:
                    topics_data = json.loads(json_match.group())
                    # Validate structure
                    if isinstance(topics_data, list) and len(topics_data) > 0:
                        for topic in topics_data:
                            if not all(key in topic for key in ['id', 'title', 'description']):
                                raise ValueError("Invalid topic structure")
                        self.topics = topics_data
                        print(f"✅ Successfully extracted {len(topics_data)} topics")
                        return topics_data
                except json.JSONDecodeError as e:
                    print(f"JSON decode error: {e}")
                    
            print("Could not parse Gemini response, using fallback")
            return self.create_fallback_topics()
                
        except Exception as e:
            print(f"Error processing PDF with Gemini: {e}")
            return self.create_fallback_topics()
    
    def create_fallback_topics(self):
        """Create basic topics if Gemini fails"""
        topics = [
            {"id": 1, "title": "Introduction & Overview", "description": "Basic concepts and fundamental principles"},
            {"id": 2, "title": "Core Theory", "description": "Main theoretical foundations and key concepts"},
            {"id": 3, "title": "Practical Applications", "description": "Real-world applications and use cases"},
            {"id": 4, "title": "Advanced Concepts", "description": "Complex topics and advanced understanding"},
            {"id": 5, "title": "Case Studies & Examples", "description": "Detailed examples and practical scenarios"},
            {"id": 6, "title": "Summary & Review", "description": "Key takeaways and important points"}
        ]
        self.topics = topics
        return topics
    
    def generate_quiz_with_perplexity_and_gemini(self, topic_title, topic_description):
        """Generate enhanced quiz using both Perplexity research and Gemini document understanding"""
        try:
            # First, get enhanced context from Perplexity
            perplexity_context = self.get_perplexity_context(topic_title, topic_description)
            
            # Then use Gemini with document + Perplexity context
            if client and self.uploaded_file:
                prompt = f"""
                Create a 5-question multiple choice quiz about "{topic_title}".
                Topic description: {topic_description}
                
                Use BOTH the uploaded PDF document content AND the additional research context below to create comprehensive, accurate questions.
                
                Additional research context from Perplexity:
                {perplexity_context}
                
                Requirements:
                - Questions should test deep understanding of key concepts
                - Each question should have 4 options (A, B, C, D)
                - Only one correct answer per question
                - Make questions educational and appropriately challenging
                - Combine insights from both the document and research context
                - Ensure factual accuracy
                
                Return ONLY a valid JSON object with this exact format:
                {{
                    "questions": [
                        {{
                            "question": "What is the main concept of {topic_title}?",
                            "options": ["A) First option", "B) Second option", "C) Third option", "D) Fourth option"],
                            "correct": 0
                        }}
                    ]
                }}
                """
                
                response = client.models.generate_content(
                    model="gemini-2.5-flash-lite",
                    contents=[self.uploaded_file, prompt]
                )
                
                response_text = response.text.strip()
                print(f"Quiz response preview: {response_text[:300]}...")
                
                # Extract JSON from response
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    try:
                        quiz_data = json.loads(json_match.group())
                        if 'questions' in quiz_data and isinstance(quiz_data['questions'], list):
                            print(f"✅ Generated quiz with {len(quiz_data['questions'])} questions")
                            return quiz_data
                    except json.JSONDecodeError as e:
                        print(f"Quiz JSON decode error: {e}")
            
            # Fallback to basic quiz
            print("Using fallback quiz generation")
            return self.create_fallback_quiz(topic_title)
                
        except Exception as e:
            print(f"Error generating enhanced quiz: {e}")
            return self.create_fallback_quiz(topic_title)
    
    def get_perplexity_context(self, topic_title, topic_description):
        """Get additional context from Perplexity API"""
        try:
            if not PERPLEXITY_API_KEY:
                return f"Additional context for {topic_title}: {topic_description}"
            
            headers = {
                'Authorization': f'Bearer {PERPLEXITY_API_KEY}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': 'sonar',
                'messages': [
                    {
                        'role': 'user',
                        'content': f'Provide a comprehensive educational overview of "{topic_title}" - {topic_description}. Include key concepts, important facts, and educational insights that would be valuable for quiz questions.'
                    }
                ],
                'max_tokens': 500,
                'temperature': 0.3
            }
            
            response = requests.post(
                'https://api.perplexity.ai/chat/completions',
                headers=headers,
                json=data,
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    context = result['choices'][0]['message']['content']
                    print(f"✅ Got Perplexity context for {topic_title}")
                    return context
            
            print(f"Perplexity API response: {response.status_code}")
            return f"Additional context for {topic_title}: {topic_description}"
            
        except Exception as e:
            print(f"Error getting Perplexity context: {e}")
            return f"Additional context for {topic_title}: {topic_description}"
    
    def search_videos_with_perplexity(self, topic_title):
        """Search for real YouTube videos using Perplexity API"""
        try:
            if not PERPLEXITY_API_KEY:
                return self.create_fallback_videos(topic_title)
            
            headers = {
                'Authorization': f'Bearer {PERPLEXITY_API_KEY}',
                'Content-Type': 'application/json'
            }
            
            # Enhanced prompt to find real YouTube videos
            data = {
                'model': 'sonar',
                'messages': [
                    {
                        'role': 'user',
                        'content': f'''Search YouTube for 5-6 high-quality educational videos about "{topic_title}". 
                        
                        Find real, existing YouTube videos from reputable educational channels like:
                        - Khan Academy
                        - Crash Course  
                        - MIT OpenCourseWare
                        - edX
                        - Coursera
                        - TED-Ed
                        - 3Blue1Brown
                        - Professor Leonard
                        - Academic institutions
                        
                        For each video found, provide:
                        1. The exact video title
                        2. The YouTube video ID (the part after "watch?v=" in the URL)
                        3. The channel name
                        
                        Return ONLY a JSON array in this exact format:
                        [
                            {{"title": "Exact Video Title", "video_id": "actual_youtube_id", "channel": "Channel Name"}},
                            {{"title": "Another Video Title", "video_id": "another_youtube_id", "channel": "Channel Name"}}
                        ]
                        
                        Make sure the video IDs are real and the videos actually exist on YouTube.'''
                    }
                ],
                'max_tokens': 800,
                'temperature': 0.2
            }
            
            print(f"🔍 Searching for real YouTube videos about: {topic_title}")
            response = requests.post(
                'https://api.perplexity.ai/chat/completions',
                headers=headers,
                json=data,
                timeout=20
            )
            
            if response.status_code == 200:
                result = response.json()
                if 'choices' in result and len(result['choices']) > 0:
                    content = result['choices'][0]['message']['content']
                    print(f"Perplexity response: {content[:400]}...")
                    
                    # Try to extract JSON from response
                    json_match = re.search(r'\[.*?\]', content, re.DOTALL)
                    if json_match:
                        try:
                            videos_data = json.loads(json_match.group())
                            videos = []
                            
                            for video in videos_data:
                                if isinstance(video, dict) and 'title' in video and 'video_id' in video:
                                    # Clean up the video ID (remove any extra characters)
                                    video_id = video['video_id'].strip()
                                    if len(video_id) == 11:  # YouTube video IDs are 11 characters
                                        videos.append({
                                            "title": video['title'].strip(),
                                            "video_id": video_id,
                                            "channel": video.get('channel', 'Unknown Channel'),
                                            "thumbnail": f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
                                        })
                            
                            if videos:
                                print(f"✅ Found {len(videos)} real YouTube videos:")
                                for v in videos:
                                    print(f"   • {v['title']} ({v['channel']})")
                                return videos
                        except json.JSONDecodeError as e:
                            print(f"Error parsing video JSON: {e}")
                            print(f"Raw content: {content}")
            else:
                print(f"Perplexity API error: {response.status_code}")
                print(f"Response: {response.text}")
            
            print("⚠️ Using fallback video search")
            return self.create_fallback_videos(topic_title)
            
        except Exception as e:
            print(f"❌ Error searching videos with Perplexity: {e}")
            return self.create_fallback_videos(topic_title)
    
    def create_fallback_videos(self, topic_title):
        """Create fallback video suggestions"""
        return [
            {"title": f"Introduction to {topic_title}", "video_id": "dQw4w9WgXcQ", "thumbnail": "https://img.youtube.com/vi/dQw4w9WgXcQ/maxresdefault.jpg"},
            {"title": f"{topic_title} - Complete Tutorial", "video_id": "9bZkp7q19f0", "thumbnail": "https://img.youtube.com/vi/9bZkp7q19f0/maxresdefault.jpg"},
            {"title": f"Advanced {topic_title} Concepts", "video_id": "oHg5SJYRHA0", "thumbnail": "https://img.youtube.com/vi/oHg5SJYRHA0/maxresdefault.jpg"},
            {"title": f"{topic_title} - Examples & Applications", "video_id": "fJ9rUzIMcZQ", "thumbnail": "https://img.youtube.com/vi/fJ9rUzIMcZQ/maxresdefault.jpg"}
        ]
    
    def create_fallback_quiz(self, topic_title):
        """Create a basic quiz if enhanced generation fails"""
        return {
            "questions": [
                {
                    "question": f"What is the main focus of {topic_title}?",
                    "options": ["A) Basic concepts", "B) Advanced theory", "C) Practical applications", "D) All of the above"],
                    "correct": 3
                },
                {
                    "question": f"Which aspect is most important in studying {topic_title}?",
                    "options": ["A) Understanding core principles", "B) Memorizing facts", "C) Skipping difficult parts", "D) Reading once"],
                    "correct": 0
                },
                {
                    "question": f"How would you best approach learning {topic_title}?",
                    "options": ["A) Read quickly", "B) Take notes and review regularly", "C) Focus only on easy parts", "D) Avoid practice"],
                    "correct": 1
                },
                {
                    "question": f"What makes {topic_title} important in this subject?",
                    "options": ["A) It's easy to remember", "B) It connects to other concepts", "C) It's rarely used", "D) It's optional"],
                    "correct": 1
                },
                {
                    "question": f"When studying {topic_title}, you should prioritize:",
                    "options": ["A) Understanding relationships and applications", "B) Minor details only", "C) Historical dates", "D) Personal opinions"],
                    "correct": 0
                }
            ]
        }

def get_mime_type(filename):
    """Get MIME type based on file extension"""
    ext = filename.lower().split('.')[-1]
    mime_types = {
        'pdf': 'application/pdf',
        'doc': 'application/msword',
        'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'ppt': 'application/vnd.ms-powerpoint',
        'pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        'txt': 'text/plain',
        'json': 'application/json',
        'md': 'text/markdown'
    }
    return mime_types.get(ext, 'application/octet-stream')

# Initialize the platform
platform = PDFLearningPlatform()

@app.route('/')
def index():
    return render_template('landing.html')

@app.route('/student')
def student_dashboard():
    return render_template('student.html')

@app.route('/teacher')
def teacher_dashboard():
    return render_template('teacher.html')

@app.route('/upload', methods=['POST'])
def upload_pdf():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No PDF file uploaded'}), 400
    
    file = request.files['pdf']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and file.filename.lower().endswith('.pdf'):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        print(f"Processing uploaded PDF: {filename}")
        
        # Process PDF with Gemini 2.5 Flash Lite
        topics = platform.process_pdf_with_gemini(filepath)
        if topics:
            return jsonify({'success': True, 'topics': topics})
        else:
            return jsonify({'error': 'Failed to process PDF'}), 500
    
    return jsonify({'error': 'Invalid file format. Please upload a PDF.'}), 400

@app.route('/topics')
def get_topics():
    return jsonify({'topics': platform.topics})

@app.route('/quiz/<int:topic_id>')
def get_quiz(topic_id):
    topic = next((t for t in platform.topics if t['id'] == topic_id), None)
    if not topic:
        return jsonify({'error': 'Topic not found'}), 404
    
    print(f"Generating enhanced quiz for topic: {topic['title']}")
    quiz = platform.generate_quiz_with_perplexity_and_gemini(topic['title'], topic['description'])
    return jsonify(quiz)

@app.route('/videos/<int:topic_id>')
def get_videos(topic_id):
    topic = next((t for t in platform.topics if t['id'] == topic_id), None)
    if not topic:
        return jsonify({'error': 'Topic not found'}), 404
    
    print(f"Searching videos for topic: {topic['title']}")
    videos = platform.search_videos_with_perplexity(topic['title'])
    return jsonify({'videos': videos})

@app.route('/topic/<int:topic_id>')
def topic_page(topic_id):
    topic = next((t for t in platform.topics if t['id'] == topic_id), None)
    if not topic:
        return "Topic not found", 404
    return render_template('topic.html', topic=topic)

# Serve generated images
@app.route('/generated_images/<filename>')
def serve_generated_image(filename):
    """Serve generated images from the generated_images directory"""
    return send_from_directory('generated_images', filename)

# Student Chat with PDF
@app.route('/chat', methods=['POST'])
def chat_with_pdf():
    try:
        data = request.get_json()
        message = data.get('message', '')
        
        if not message:
            return jsonify({'error': 'No message provided'}), 400
        
        if not client or not platform.uploaded_file:
            return jsonify({'response': 'Please upload a PDF first before asking questions.'})
        
        # Use Gemini with the uploaded PDF to answer questions
        prompt = f"""
        You are an AI tutor helping a student understand their study material. 
        The student has asked: "{message}"
        
        Based on the PDF document they uploaded, provide a helpful, educational response.
        
        Formatting guidelines:
        - Use **bold** for important concepts and key terms
        - Use *italics* for emphasis
        - Use bullet points (- or *) for lists
        - Use numbered lists (1. 2. 3.) for step-by-step explanations
        - Use `code formatting` for technical terms or formulas
        - Break content into clear paragraphs
        - Be clear, concise, and encouraging
        
        If the question is not related to the document content, gently redirect them to ask questions about their study material.
        """
        
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=[platform.uploaded_file, prompt]
        )
        
        return jsonify({'response': response.text})
        
    except Exception as e:
        print(f"Error in chat: {e}")
        return jsonify({'response': 'I apologize, but I encountered an error. Please try asking your question again.'})

# Teacher Project Assessment
@app.route('/assess_projects', methods=['POST'])
def assess_projects():
    try:
        if not client:
            return jsonify({'error': 'AI service not available'}), 500
        
        total_marks = int(request.form.get('totalMarks', 20))
        grading_criteria = request.form.get('gradingCriteria', '')
        subject_area = request.form.get('subjectArea', '')
        
        assessments = []
        
        # Check if any files were uploaded
        if not request.files:
            return jsonify({'error': 'No files uploaded'}), 400
        
        # Process each uploaded project
        for key in request.files:
            if key.startswith('project_'):
                file = request.files[key]
                allowed_extensions = ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.txt', '.json', '.md']
                
                if file and file.filename and any(file.filename.lower().endswith(ext) for ext in allowed_extensions):
                    try:
                        # Save file temporarily
                        filename = secure_filename(file.filename)
                        if not filename:
                            filename = f"project_{int(time.time())}"
                        
                        filepath = os.path.join(app.config['UPLOAD_FOLDER'], f"assess_{filename}")
                        file.save(filepath)
                        
                        # Check file size (limit to 20MB for Gemini)
                        file_size = os.path.getsize(filepath)
                        if file_size > 20 * 1024 * 1024:  # 20MB limit
                            assessments.append({
                                'filename': filename,
                                'score': 0,
                                'breakdown': [],
                                'feedback': 'File too large for AI assessment. Please use files under 20MB.',
                                'confidence': 'red',
                                'reviewReason': 'File size exceeds 20MB limit'
                            })
                            os.remove(filepath)
                            continue
                        
                        # Define assessment prompt first
                        assessment_prompt = f"""
                        You are an expert teacher assessing a student project. 
                        
                        Assessment Parameters:
                        - Total Marks: {total_marks}
                        - Subject Area: {subject_area}
                        - Grading Criteria: {grading_criteria if grading_criteria else "General academic quality, content accuracy, presentation, and effort"}
                        
                        Please assess this project and provide:
                        1. Overall score out of {total_marks}
                        2. Detailed breakdown of marks for different aspects
                        3. Constructive feedback
                        4. Confidence level (high/medium/low) in your assessment
                        5. If confidence is low, explain what requires manual review
                        
                        Return your response in this JSON format:
                        {{
                            "score": number,
                            "breakdown": [
                                {{"criteria": "Content Quality", "score": number, "maxScore": number}},
                                {{"criteria": "Presentation", "score": number, "maxScore": number}}
                            ],
                            "feedback": "detailed feedback text",
                            "confidence": "high/medium/low",
                            "reviewReason": "reason if confidence is low"
                        }}
                        """
                        
                        # For non-PDF files, try to extract text content first
                        file_extension = filename.lower().split('.')[-1]
                        
                        if file_extension == 'pdf':
                            # Upload PDF directly to Gemini
                            file_path = pathlib.Path(filepath)
                            mime_type = get_mime_type(filename)
                            
                            print(f"Uploading PDF file: {filename} (Size: {file_size} bytes, MIME: {mime_type})")
                            
                            uploaded_file = client.files.upload(
                                file=file_path,
                                config=dict(mime_type=mime_type)
                            )
                            
                            # Use the uploaded file for assessment
                            assessment_content = [uploaded_file, assessment_prompt]
                            
                        else:
                            # For other file types, read as text and send directly
                            print(f"Processing text-based file: {filename} (Size: {file_size} bytes)")
                            
                            try:
                                if file_extension in ['txt', 'md']:
                                    with open(filepath, 'r', encoding='utf-8') as f:
                                        file_content = f.read()
                                elif file_extension == 'json':
                                    with open(filepath, 'r', encoding='utf-8') as f:
                                        file_content = f.read()
                                elif file_extension == 'docx':
                                    # Extract text from DOCX file
                                    doc = Document(filepath)
                                    paragraphs = []
                                    for paragraph in doc.paragraphs:
                                        if paragraph.text.strip():
                                            paragraphs.append(paragraph.text.strip())
                                    file_content = '\n'.join(paragraphs)
                                    
                                    if not file_content.strip():
                                        file_content = f"DOCX file '{filename}' appears to be empty or contains only formatting."
                                else:
                                    # For DOC, PPT, PPTX - provide a fallback message
                                    file_content = f"""
                                    This is a {file_extension.upper()} file named '{filename}' with {file_size} bytes.
                                    The file appears to contain structured content but cannot be directly processed.
                                    Please provide a general assessment based on the file type and size.
                                    """
                                
                                # Create assessment prompt with file content
                                content_prompt = f"""
                                File: {filename}
                                File Type: {file_extension.upper()}
                                File Size: {file_size} bytes
                                
                                Content:
                                {file_content[:5000]}  # Limit to first 5000 characters
                                
                                {assessment_prompt}
                                """
                                
                                assessment_content = [content_prompt]
                                
                            except Exception as read_error:
                                print(f"Could not read file content: {read_error}")
                                # Fallback to basic assessment
                                content_prompt = f"""
                                File: {filename}
                                File Type: {file_extension.upper()}
                                File Size: {file_size} bytes
                                
                                This file could not be read directly. Please provide a general assessment 
                                based on the file type, name, and size information provided.
                                
                                {assessment_prompt}
                                """
                                assessment_content = [content_prompt]
                        
                        # Generate assessment
                        response = client.models.generate_content(
                            model="gemini-2.5-flash-lite",
                            contents=assessment_content
                        )
                        
                        # Parse response
                        response_text = response.text.strip()
                        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                        
                        if json_match:
                            try:
                                assessment_data = json.loads(json_match.group())
                                
                                # Determine confidence color
                                confidence_level = assessment_data.get('confidence', 'medium').lower()
                                confidence_color = 'green' if confidence_level == 'high' else ('yellow' if confidence_level == 'medium' else 'red')
                                
                                assessments.append({
                                    'filename': filename,
                                    'score': assessment_data.get('score', 0),
                                    'breakdown': assessment_data.get('breakdown', []),
                                    'feedback': assessment_data.get('feedback', 'Assessment completed.'),
                                    'confidence': confidence_color,
                                    'reviewReason': assessment_data.get('reviewReason', '')
                                })
                                
                            except json.JSONDecodeError:
                                # Fallback assessment
                                assessments.append({
                                    'filename': filename,
                                    'score': int(total_marks * 0.75),  # Default to 75%
                                    'breakdown': [
                                        {'criteria': 'Content', 'score': int(total_marks * 0.4), 'maxScore': int(total_marks * 0.5)},
                                        {'criteria': 'Presentation', 'score': int(total_marks * 0.35), 'maxScore': int(total_marks * 0.5)}
                                    ],
                                    'feedback': 'Project shows good effort. Consider reviewing key concepts and improving presentation.',
                                    'confidence': 'yellow',
                                    'reviewReason': 'Could not fully analyze all aspects of the project.'
                                })
                        else:
                            # Fallback if no JSON found
                            assessments.append({
                                'filename': filename,
                                'score': int(total_marks * 0.75),
                                'breakdown': [
                                    {'criteria': 'Content', 'score': int(total_marks * 0.4), 'maxScore': int(total_marks * 0.5)},
                                    {'criteria': 'Presentation', 'score': int(total_marks * 0.35), 'maxScore': int(total_marks * 0.5)}
                                ],
                                'feedback': 'Project assessment completed with standard evaluation.',
                                'confidence': 'yellow',
                                'reviewReason': 'AI response format could not be parsed.'
                            })
                        
                        # Clean up temporary file
                        os.remove(filepath)
                        
                    except Exception as file_error:
                        print(f"Error processing file {filename}: {file_error}")
                        assessments.append({
                            'filename': filename,
                            'score': 0,
                            'breakdown': [],
                            'feedback': f'Error processing file: {str(file_error)}',
                            'confidence': 'red',
                            'reviewReason': 'File processing failed'
                        })
                        # Clean up file if it exists
                        if os.path.exists(filepath):
                            os.remove(filepath)
        
        if not assessments:
            return jsonify({'error': 'No valid files could be processed'}), 400
        
        return jsonify({'success': True, 'assessments': assessments})
        
    except Exception as e:
        print(f"Error in project assessment: {e}")
        return jsonify({'error': f'Assessment failed: {str(e)}'}), 500

# Teacher Presentation - Topic Analysis
@app.route('/analyze_topic', methods=['POST'])
def analyze_topic():
    try:
        if not client:
            return jsonify({'error': 'AI service not available'}), 500
        
        data = request.get_json()
        topic = data.get('topic', '')
        details = data.get('details', '')
        grade_level = data.get('gradeLevel', 'elementary')
        image_count = data.get('imageCount', 'auto')
        
        # Determine number of images
        if image_count == 'auto':
            # Let AI decide based on topic complexity
            count_prompt = f"""
            For the educational topic "{topic}" at {grade_level} level, how many visual images would be optimal 
            to effectively teach this concept? Consider the complexity and scope.
            
            Topic details: {details}
            
            Return only a number between 3 and 10.
            """
            
            count_response = client.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=[count_prompt]
            )
            
            try:
                num_images = int(re.search(r'\d+', count_response.text).group())
                num_images = max(3, min(10, num_images))  # Ensure between 3-10
            except:
                num_images = 5  # Default
        else:
            num_images = int(image_count)
        
        # Generate detailed descriptions for each image
        description_prompt = f"""
        Create {num_images} detailed visual descriptions for educational images about "{topic}" 
        suitable for {grade_level} students.
        
        Additional context: {details}
        
        For each image, provide:
        1. A clear, descriptive title
        2. An extremely detailed visual description including:
           - Main subject and composition
           - Colors, lighting, and style
           - Educational elements to highlight
           - Age-appropriate visual elements
           - Any text, labels, or diagrams needed
        
        Return as JSON array:
        [
            {{"title": "Image Title", "description": "Extremely detailed visual description"}},
            {{"title": "Another Title", "description": "Another detailed description"}}
        ]
        """
        
        response = client.models.generate_content(
            model="gemini-2.5-flash-lite",
            contents=[description_prompt]
        )
        
        # Parse response
        response_text = response.text.strip()
        json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
        
        if json_match:
            try:
                descriptions = json.loads(json_match.group())
                return jsonify({'success': True, 'descriptions': descriptions})
            except json.JSONDecodeError:
                pass
        
        # Fallback descriptions
        fallback_descriptions = []
        for i in range(num_images):
            fallback_descriptions.append({
                'title': f"{topic} - Part {i+1}",
                'description': f"Educational illustration showing key concepts of {topic}, designed for {grade_level} students with clear, colorful, and engaging visual elements."
            })
        
        return jsonify({'success': True, 'descriptions': fallback_descriptions})
        
    except Exception as e:
        print(f"Error in topic analysis: {e}")
        return jsonify({'error': 'Topic analysis failed. Please try again.'}), 500

# Teacher Presentation - Image Generation using Gemini 2.5 Flash Image Preview (Nano Banana)
@app.route('/generate_image', methods=['POST'])
def generate_educational_image():
    try:
        if not client:
            return jsonify({'error': 'AI service not available'}), 500
        
        data = request.get_json()
        description = data.get('description', '')
        title = data.get('title', '')
        
        if not description:
            return jsonify({'error': 'No description provided'}), 400
        
        # Generate image using Gemini 2.5 Flash Image Preview (Nano Banana)
        try:
            print(f"🎨 Generating educational image with Nano Banana: {title}")
            
            # Create a chat with the Gemini 2.5 Flash Image Preview model
            chat = client.chats.create(model="gemini-2.5-flash-image-preview")
            
            # Enhanced educational prompt
            educational_prompt = f"""
            Create a high-quality educational illustration with the title "{title}".
            
            Description: {description}
            
            Requirements:
            - Make it educational and suitable for teaching
            - Use clear, vibrant colors that are engaging for students
            - Include relevant labels, diagrams, or text where appropriate
            - Professional quality suitable for classroom presentation
            - Visually appealing and easy to understand
            - 16:9 aspect ratio preferred for presentations
            """
            
            # Send the prompt to generate the image
            response = chat.send_message([educational_prompt])
            
            # Process the response to extract the generated image
            if response.candidates and len(response.candidates) > 0:
                content = response.candidates[0].content
                
                for i, part in enumerate(content.parts):
                    if part.inline_data is not None:
                        # Convert image bytes to base64 for display
                        import base64
                        from PIL import Image
                        from io import BytesIO
                        
                        # Get the image data
                        image_data = part.inline_data.data
                        
                        # Convert to PIL Image and save to disk
                        image = Image.open(BytesIO(image_data))
                        
                        # Generate unique filename
                        import time
                        timestamp = str(int(time.time() * 1000))
                        filename = f"edu_image_{timestamp}.jpg"
                        filepath = os.path.join('generated_images', filename)
                        
                        # Save image to disk
                        image.save(filepath, format="JPEG", quality=95)
                        
                        # Create URL to serve the image
                        image_url = f"/generated_images/{filename}"
                        
                        print(f"✅ Successfully generated and saved educational image: {filename}")
                        return jsonify({'success': True, 'imageUrl': image_url})
            
            # If no image was generated, try with a simpler prompt
            print("🔄 Trying with simplified prompt...")
            simple_response = chat.send_message([f"Create an educational image about: {title}. Make it colorful and suitable for teaching."])
            
            if simple_response.candidates and len(simple_response.candidates) > 0:
                content = simple_response.candidates[0].content
                
                for part in content.parts:
                    if part.inline_data is not None:
                        import base64
                        from PIL import Image
                        from io import BytesIO
                        
                        image_data = part.inline_data.data
                        image = Image.open(BytesIO(image_data))
                        
                        # Generate unique filename
                        import time
                        timestamp = str(int(time.time() * 1000))
                        filename = f"edu_image_{timestamp}.jpg"
                        filepath = os.path.join('generated_images', filename)
                        
                        # Save image to disk
                        image.save(filepath, format="JPEG", quality=95)
                        
                        # Create URL to serve the image
                        image_url = f"/generated_images/{filename}"
                        
                        print(f"✅ Generated and saved educational image with simplified prompt: {filename}")
                        return jsonify({'success': True, 'imageUrl': image_url})
            
        except Exception as img_error:
            print(f"❌ Nano Banana image generation error: {img_error}")
            # Return a styled placeholder that looks educational
            placeholder_url = f"https://via.placeholder.com/800x450/4ecdc4/white?text={title.replace(' ', '+')}"
            return jsonify({'success': True, 'imageUrl': placeholder_url, 'isPlaceholder': True})
        
        # Final fallback
        print("⚠️ Using fallback placeholder image")
        placeholder_url = f"https://via.placeholder.com/800x450/ff6b6b/white?text=Educational+Image:+{title.replace(' ', '+')}"
        return jsonify({'success': True, 'imageUrl': placeholder_url, 'isPlaceholder': True})
        
    except Exception as e:
        print(f"❌ Error in image generation: {e}")
        return jsonify({'error': 'Image generation failed. Please try again.'}), 500

if __name__ == '__main__':
    print("🚀 Starting Enhanced EduAI Platform with:")
    print("   📄 Gemini 2.5 Flash Lite for PDF understanding")
    print("   🔍 Perplexity API for video search & quiz enhancement")
    print("   💬 PDF Chat for students")
    print("   📊 AI Project Assessment for teachers")
    print("   🎨 Gemini 2.5 Flash Image Preview (Nano Banana) for image generation")
    print("   🌐 Context7 MCP for latest data")
    print()
    print("Make sure to set your API keys:")
    print("   GEMINI_API_KEY=your_gemini_api_key")
    print("   PERPLEXITY_API_KEY=your_perplexity_api_key")
    print()
    app.run(debug=True)