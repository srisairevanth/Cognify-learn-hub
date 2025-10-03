// Teacher Dashboard JavaScript

let currentFeature = null;
let uploadedProjects = [];
let assessmentData = {};

// Feature Selection
function selectFeature(feature) {
    currentFeature = feature;
    
    // Hide feature cards
    document.querySelector('.features-section').style.display = 'none';
    
    if (feature === 'assessment') {
        document.getElementById('assessmentTool').style.display = 'block';
        resetAssessmentTool();
    } else if (feature === 'presentation') {
        document.getElementById('presentationTool').style.display = 'block';
        resetPresentationTool();
    }
}

function closeFeature() {
    currentFeature = null;
    
    // Show feature cards
    document.querySelector('.features-section').style.display = 'block';
    
    // Hide tools
    document.getElementById('assessmentTool').style.display = 'none';
    document.getElementById('presentationTool').style.display = 'none';
}

// Assessment Tool Functions
function resetAssessmentTool() {
    // Reset to step 1
    document.getElementById('gradingSetup').style.display = 'block';
    document.getElementById('projectUpload').style.display = 'none';
    document.getElementById('assessmentResults').style.display = 'none';
    
    // Clear data
    uploadedProjects = [];
    assessmentData = {};
    document.getElementById('uploadedFiles').innerHTML = '';
    document.getElementById('startAssessmentBtn').disabled = true;
}

function nextAssessmentStep() {
    // Validate step 1
    const totalMarks = document.getElementById('totalMarks').value;
    if (!totalMarks || totalMarks < 1) {
        alert('Please enter valid total marks');
        return;
    }
    
    // Store assessment parameters
    assessmentData.totalMarks = parseInt(totalMarks);
    assessmentData.gradingCriteria = document.getElementById('gradingCriteria').value;
    assessmentData.subjectArea = document.getElementById('subjectArea').value;
    
    // Move to step 2
    document.getElementById('gradingSetup').style.display = 'none';
    document.getElementById('projectUpload').style.display = 'block';
    
    setupProjectUpload();
}

function previousAssessmentStep() {
    document.getElementById('projectUpload').style.display = 'none';
    document.getElementById('gradingSetup').style.display = 'block';
}

function setupProjectUpload() {
    const projectInput = document.getElementById('projectInput');
    const multiUploadBox = document.getElementById('multiUploadBox');
    const uploadedFiles = document.getElementById('uploadedFiles');
    
    // Drag and drop functionality
    multiUploadBox.addEventListener('dragover', (e) => {
        e.preventDefault();
        multiUploadBox.classList.add('dragover');
    });
    
    multiUploadBox.addEventListener('dragleave', () => {
        multiUploadBox.classList.remove('dragover');
    });
    
        multiUploadBox.addEventListener('drop', (e) => {
            e.preventDefault();
            multiUploadBox.classList.remove('dragover');
            const files = Array.from(e.dataTransfer.files).filter(file => {
                const allowedTypes = [
                    'application/pdf',
                    'application/msword',
                    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    'application/vnd.ms-powerpoint',
                    'application/vnd.openxmlformats-officedocument.presentationml.presentation',
                    'text/plain',
                    'application/json',
                    'text/markdown'
                ];
                return allowedTypes.includes(file.type) || 
                       file.name.toLowerCase().endsWith('.pdf') ||
                       file.name.toLowerCase().endsWith('.doc') ||
                       file.name.toLowerCase().endsWith('.docx') ||
                       file.name.toLowerCase().endsWith('.ppt') ||
                       file.name.toLowerCase().endsWith('.pptx') ||
                       file.name.toLowerCase().endsWith('.txt') ||
                       file.name.toLowerCase().endsWith('.json') ||
                       file.name.toLowerCase().endsWith('.md');
            });
            handleProjectFiles(files);
        });
    
    projectInput.addEventListener('change', (e) => {
        const files = Array.from(e.target.files);
        handleProjectFiles(files);
    });
}

function handleProjectFiles(files) {
    files.forEach(file => {
        const allowedExtensions = ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.txt', '.json', '.md'];
        const fileName = file.name.toLowerCase();
        const isAllowed = allowedExtensions.some(ext => fileName.endsWith(ext));
        
        if (isAllowed) {
            const fileId = Date.now() + Math.random();
            uploadedProjects.push({
                id: fileId,
                file: file,
                name: file.name,
                size: file.size,
                type: getFileType(file.name)
            });
            
            addFileToDisplay(fileId, file);
        } else {
            alert(`File "${file.name}" is not supported. Please upload PDF, DOC, PPT, TXT, JSON, or MD files.`);
        }
    });
    
    updateStartButton();
}

function getFileType(filename) {
    const ext = filename.toLowerCase().split('.').pop();
    const typeMap = {
        'pdf': 'PDF Document',
        'doc': 'Word Document',
        'docx': 'Word Document',
        'ppt': 'PowerPoint',
        'pptx': 'PowerPoint',
        'txt': 'Text File',
        'json': 'JSON File',
        'md': 'Markdown File'
    };
    return typeMap[ext] || 'Document';
}

function getFileIcon(filename) {
    const ext = filename.toLowerCase().split('.').pop();
    const iconMap = {
        'pdf': 'fa-file-pdf',
        'doc': 'fa-file-word',
        'docx': 'fa-file-word',
        'ppt': 'fa-file-powerpoint',
        'pptx': 'fa-file-powerpoint',
        'txt': 'fa-file-alt',
        'json': 'fa-file-code',
        'md': 'fa-file-alt'
    };
    return iconMap[ext] || 'fa-file';
}

function addFileToDisplay(fileId, file) {
    const uploadedFiles = document.getElementById('uploadedFiles');
    const fileItem = document.createElement('div');
    fileItem.className = 'file-item';
    fileItem.id = `file-${fileId}`;
    
    const fileSize = (file.size / 1024 / 1024).toFixed(2);
    
    const fileIcon = getFileIcon(file.name);
    const fileType = getFileType(file.name);
    
    fileItem.innerHTML = `
        <div class="file-info">
            <i class="fas ${fileIcon}"></i>
            <div class="file-details">
                <h5>${file.name}</h5>
                <p>${fileType} • ${fileSize} MB</p>
            </div>
        </div>
        <button class="remove-file-btn" onclick="removeFile(${fileId})">
            <i class="fas fa-times"></i>
        </button>
    `;
    
    uploadedFiles.appendChild(fileItem);
}

function removeFile(fileId) {
    // Remove from array
    uploadedProjects = uploadedProjects.filter(project => project.id !== fileId);
    
    // Remove from display
    const fileElement = document.getElementById(`file-${fileId}`);
    if (fileElement) {
        fileElement.remove();
    }
    
    updateStartButton();
}

function updateStartButton() {
    const startBtn = document.getElementById('startAssessmentBtn');
    startBtn.disabled = uploadedProjects.length === 0;
}

function startAssessment() {
    if (uploadedProjects.length === 0) {
        alert('Please upload at least one project');
        return;
    }
    
    // Move to results step
    document.getElementById('projectUpload').style.display = 'none';
    document.getElementById('assessmentResults').style.display = 'block';
    
    // Start assessment process
    processProjects();
}

async function processProjects() {
    const resultsContainer = document.getElementById('resultsContainer');
    resultsContainer.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i><p>Processing projects with AI...</p></div>';
    
    try {
        const formData = new FormData();
        
        // Add assessment parameters
        formData.append('totalMarks', assessmentData.totalMarks);
        formData.append('gradingCriteria', assessmentData.gradingCriteria);
        formData.append('subjectArea', assessmentData.subjectArea);
        
        // Add all project files
        uploadedProjects.forEach((project, index) => {
            formData.append(`project_${index}`, project.file);
        });
        
        const response = await fetch('/assess_projects', {
            method: 'POST',
            body: formData
        });
        
        const results = await response.json();
        
        if (results.success) {
            displayAssessmentResults(results.assessments);
        } else {
            throw new Error(results.error || 'Assessment failed');
        }
        
    } catch (error) {
        resultsContainer.innerHTML = `<div class="error">Error: ${error.message}</div>`;
    }
}

function displayAssessmentResults(assessments) {
    const resultsContainer = document.getElementById('resultsContainer');
    
    resultsContainer.innerHTML = assessments.map(assessment => `
        <div class="result-item">
            <div class="result-header">
                <h4>${assessment.filename}</h4>
                <span class="confidence-badge confidence-${assessment.confidence}">
                    ${assessment.confidence === 'green' ? 'High Confidence' : 
                      assessment.confidence === 'yellow' ? 'Review Recommended' : 'Manual Review Required'}
                </span>
            </div>
            
            <div class="score-display">
                ${assessment.score}/${assessmentData.totalMarks}
            </div>
            
            <div class="score-breakdown">
                <h5>Score Breakdown:</h5>
                ${assessment.breakdown.map(item => `
                    <div class="breakdown-item">
                        <span>${item.criteria}</span>
                        <span>${item.score}/${item.maxScore}</span>
                    </div>
                `).join('')}
            </div>
            
            <div class="ai-feedback">
                <h6>AI Feedback:</h6>
                <p>${assessment.feedback}</p>
            </div>
            
            ${assessment.confidence === 'red' ? `
                <div class="manual-review">
                    <h6>Manual Review Required:</h6>
                    <p>${assessment.reviewReason}</p>
                </div>
            ` : ''}
        </div>
    `).join('');
}

// Presentation Tool Functions
function resetPresentationTool() {
    document.getElementById('presentationOutput').style.display = 'none';
    document.getElementById('generatedImages').style.display = 'none';
    
    // Clear inputs
    document.getElementById('topicInput').value = '';
    document.getElementById('detailsInput').value = '';
    document.getElementById('gradeLevel').value = 'elementary';
    document.getElementById('imageCount').value = 'auto';
}

async function generatePresentation() {
    const topic = document.getElementById('topicInput').value.trim();
    const details = document.getElementById('detailsInput').value.trim();
    const gradeLevel = document.getElementById('gradeLevel').value;
    const imageCount = document.getElementById('imageCount').value;
    
    if (!topic) {
        alert('Please enter a topic');
        return;
    }
    
    // Show progress
    document.getElementById('presentationOutput').style.display = 'block';
    document.getElementById('generationProgress').style.display = 'block';
    document.getElementById('generatedImages').style.display = 'none';
    
    try {
        // Step 1: Analyze topic and create descriptions
        updateProgress(20, 'Analyzing topic and creating detailed descriptions...');
        
        const response1 = await fetch('/analyze_topic', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                topic: topic,
                details: details,
                gradeLevel: gradeLevel,
                imageCount: imageCount
            })
        });
        
        const analysis = await response1.json();
        
        if (!analysis.success) {
            throw new Error(analysis.error);
        }
        
        // Step 2: Generate images
        updateProgress(40, 'Generating educational images with AI...');
        
        const images = [];
        for (let i = 0; i < analysis.descriptions.length; i++) {
            updateProgress(40 + (i + 1) * (50 / analysis.descriptions.length), 
                          `Generating image ${i + 1} of ${analysis.descriptions.length}...`);
            
            const imageResponse = await fetch('/generate_image', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    description: analysis.descriptions[i].description,
                    title: analysis.descriptions[i].title
                })
            });
            
            const imageResult = await imageResponse.json();
            if (imageResult.success) {
                images.push({
                    ...analysis.descriptions[i],
                    imageUrl: imageResult.imageUrl
                });
            }
        }
        
        updateProgress(100, 'Complete! Your presentation is ready.');
        
        // Display results
        setTimeout(() => {
            document.getElementById('generationProgress').style.display = 'none';
            displayGeneratedImages(images);
        }, 1000);
        
    } catch (error) {
        document.getElementById('progressText').textContent = `Error: ${error.message}`;
        document.getElementById('progressFill').style.background = '#ff6b6b';
    }
}

function updateProgress(percentage, text) {
    document.getElementById('progressFill').style.width = percentage + '%';
    document.getElementById('progressText').textContent = text;
}

function displayGeneratedImages(images) {
    const generatedImages = document.getElementById('generatedImages');
    
    generatedImages.innerHTML = images.map((image, index) => `
        <div class="image-card">
            <img src="${image.imageUrl}" alt="${image.title}" class="generated-image">
            <h4>${image.title}</h4>
            <p>${image.description.substring(0, 100)}...</p>
            <div class="image-controls">
                <button class="control-btn regenerate-btn" onclick="regenerateImage(${index})">
                    <i class="fas fa-redo"></i> Regenerate
                </button>
                <button class="control-btn edit-btn" onclick="toggleEditInput(${index})">
                    <i class="fas fa-edit"></i> Edit
                </button>
            </div>
            <div class="edit-input" id="edit-input-${index}">
                <input type="text" placeholder="Describe changes you want..." id="edit-text-${index}">
                <button onclick="editImage(${index})">Apply Changes</button>
            </div>
        </div>
    `).join('');
    
    generatedImages.style.display = 'grid';
}

function regenerateImage(index) {
    // Implementation for regenerating image
    console.log('Regenerating image', index);
}

function toggleEditInput(index) {
    const editInput = document.getElementById(`edit-input-${index}`);
    editInput.style.display = editInput.style.display === 'none' ? 'block' : 'none';
}

function editImage(index) {
    const editText = document.getElementById(`edit-text-${index}`).value;
    if (!editText.trim()) {
        alert('Please enter your changes');
        return;
    }
    
    // Implementation for editing image
    console.log('Editing image', index, 'with changes:', editText);
}
