# 📸 Photo Personalizer - AI-Powered Illustration Personalization

An end-to-end prototype that allows users to upload a child's photo and personalize illustrations using cutting-edge AI technology.

![Demo](https://img.shields.io/badge/Status-Prototype-blue)
![Next.js](https://img.shields.io/badge/Next.js-14-black)
![Python](https://img.shields.io/badge/Python-3.10-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Latest-green)

## 🎯 Features

- **Simple Upload Interface**: Intuitive drag-and-drop UI for uploading photos and illustrations
- **AI Face Detection**: Automatic face detection using MediaPipe
- **Style Preservation**: Maintains illustration style while personalizing with child's features
- **Two-Tier Processing**: 
  - Advanced: SDXL + ControlNet for high-quality results (GPU recommended)
  - Fallback: Basic image processing for CPU-only environments
- **Real-time Preview**: See results immediately
- **Download Capability**: Save personalized illustrations

## 🏗️ Architecture

### Frontend (Next.js 14 + TypeScript)
- Modern React with TypeScript
- Tailwind CSS for styling
- Drag-and-drop file upload
- Responsive design
- Real-time processing feedback

### Backend (Python + FastAPI)
- FastAPI for high-performance API
- MediaPipe for face detection
- SDXL + ControlNet for AI personalization
- OpenCV for image processing
- Fallback processing for environments without GPU

### AI Pipeline
1. **Face Detection**: MediaPipe detects facial features
2. **Face Extraction**: Crops and prepares face region
3. **Style Transfer**: 
   - **Advanced Mode**: Uses SDXL with ControlNet to preserve illustration structure while applying face features
   - **Basic Mode**: Cartoonifies face and blends into illustration
4. **Output Generation**: Combines results into final personalized image

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.10+
- (Optional) CUDA-capable GPU for faster AI processing

### Local Development Setup

#### 1️⃣ Clone and Setup Frontend

```bash
# Install frontend dependencies
npm install

# Start Next.js development server
npm run dev
```

The frontend will be available at `http://localhost:3000`

#### 2️⃣ Setup Backend

```bash
# Navigate to backend directory
cd backend

# Make setup script executable
chmod +x setup.sh

# Run setup (creates venv and installs dependencies)
./setup.sh

# Make start script executable
chmod +x start.sh

# Start the backend server
./start.sh
```

The backend API will be available at `http://localhost:8000`

#### 3️⃣ Manual Backend Setup (Alternative)

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p uploads outputs models

# Start the server
python main.py
```

## 🐳 Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Build and start all services
docker-compose up --build

# Access:
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
```

### Individual Docker Containers

**Backend:**
```bash
cd backend
docker build -t photo-personalizer-backend .
docker run -p 8000:8000 photo-personalizer-backend
```

**Frontend:**
```bash
docker build -t photo-personalizer-frontend .
docker run -p 3000:3000 photo-personalizer-frontend
```

## ☁️ Cloud Deployment

### Vercel (Frontend)

1. Install Vercel CLI:
```bash
npm i -g vercel
```

2. Deploy:
```bash
vercel
```

3. Set environment variable:
```
NEXT_PUBLIC_API_URL=https://your-backend-url.com
```

### Backend Deployment Options

#### Option 1: Railway
1. Install Railway CLI: `npm i -g @railway/cli`
2. Navigate to backend: `cd backend`
3. Login: `railway login`
4. Deploy: `railway up`

#### Option 2: Render
1. Create new Web Service on [Render](https://render.com)
2. Connect your GitHub repository
3. Configure:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

#### Option 3: AWS EC2
1. Launch EC2 instance (t2.medium or larger recommended)
2. Install dependencies and clone repository
3. Run backend with:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```
4. Configure security groups to allow port 8000

#### Option 4: Google Cloud Run
```bash
gcloud run deploy photo-personalizer-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

#### Option 5: Replicate (For AI Model Hosting)
See `backend/replicate_deploy.md` for instructions on deploying the AI pipeline to Replicate.

## 📁 Project Structure

```
photo-personalizer/
├── app/                      # Next.js app directory
│   ├── page.tsx             # Main page component
│   ├── layout.tsx           # Root layout
│   └── globals.css          # Global styles
├── components/              # React components
│   ├── ImageUploader.tsx   # File upload component
│   └── ResultDisplay.tsx   # Results display component
├── backend/                 # Python FastAPI backend
│   ├── main.py             # FastAPI application
│   ├── ai_pipeline.py      # AI personalization logic
│   ├── requirements.txt    # Python dependencies
│   ├── setup.sh            # Setup script
│   ├── start.sh            # Start script
│   └── Dockerfile          # Backend container
├── public/                  # Static assets
├── package.json            # Frontend dependencies
├── tsconfig.json           # TypeScript config
├── tailwind.config.ts      # Tailwind CSS config
├── docker-compose.yml      # Docker orchestration
├── vercel.json             # Vercel deployment config
└── README.md               # This file
```

## 🎨 AI Models Used

### Primary Model: SDXL + ControlNet
- **Base Model**: Stable Diffusion XL (stabilityai/stable-diffusion-xl-base-1.0)
- **ControlNet**: Canny edge detection for structure preservation
- **Purpose**: High-quality style-preserving face personalization
- **Requirements**: 8GB+ VRAM recommended

### Face Detection: MediaPipe
- **Library**: Google MediaPipe Face Detection
- **Purpose**: Accurate face detection and landmark extraction
- **Advantages**: Fast, lightweight, works on CPU

### Fallback Processing
- **OpenCV**: Basic image processing
- **Cartoon Filter**: Bilateral filtering + edge detection
- **Purpose**: Works on CPU-only environments

## 🔧 Configuration

### Environment Variables

**Frontend (.env.local)**:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Backend (.env)**:
```env
MODEL_CACHE_DIR=./models
UPLOAD_DIR=./uploads
OUTPUT_DIR=./outputs
DEVICE=cuda  # or cpu
```

### Model Configuration

Edit `backend/ai_pipeline.py` to customize:
- Face detection confidence threshold
- Number of inference steps
- ControlNet conditioning scale
- Guidance scale for style control

## 📊 Performance

### Processing Times (Approximate)

| Environment | Mode | Time per Image |
|------------|------|----------------|
| GPU (RTX 3090) | Advanced (SDXL) | 5-10 seconds |
| GPU (RTX 3060) | Advanced (SDXL) | 10-20 seconds |
| CPU (Intel i7) | Advanced (SDXL) | 2-5 minutes |
| CPU (Intel i7) | Fallback | 1-3 seconds |

### Memory Requirements

- **Frontend**: ~100 MB
- **Backend (Basic)**: ~500 MB
- **Backend (with SDXL)**: ~8 GB RAM + 8 GB VRAM

## 🧪 Testing

### Manual Testing

1. **Prepare Test Images**:
   - Child photo with clear, front-facing face
   - Illustration in PNG/JPG format

2. **Test Upload**:
   - Visit http://localhost:3000
   - Upload both images
   - Click "Personalize Now"

3. **Verify Output**:
   - Check for face detection
   - Verify style preservation
   - Test download functionality

### API Testing

```bash
# Health check
curl http://localhost:8000/health

# Test personalization
curl -X POST http://localhost:8000/api/personalize \
  -F "child_photo=@/path/to/child.jpg" \
  -F "illustration=@/path/to/illustration.png" \
  --output result.png
```

## 🐛 Troubleshooting

### Frontend Issues

**Issue**: "Failed to fetch" error
- **Solution**: Ensure backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`

**Issue**: Styling not loading
- **Solution**: Run `npm install` and restart dev server

### Backend Issues

**Issue**: "No face detected"
- **Solution**: Ensure photo has clear, front-facing face
- Check image quality and lighting

**Issue**: Out of memory with SDXL
- **Solution**: 
  - Use CPU mode: Set `DEVICE=cpu` in `.env`
  - Enable model CPU offloading (already configured)
  - Use fallback mode automatically activates

**Issue**: Import errors
- **Solution**: Reinstall dependencies:
```bash
pip install -r requirements.txt
```

## 🔮 Future Enhancements

- [ ] Multiple face detection and selection
- [ ] Batch processing
- [ ] Custom style selection
- [ ] Integration with InstantID for better identity preservation
- [ ] Support for video personalization
- [ ] User accounts and history
- [ ] Advanced editing tools
- [ ] Mobile app version

## 📝 Technical Decisions

### Why SDXL + ControlNet?
- **High Quality**: SDXL produces superior results compared to SD 1.5
- **Structure Preservation**: ControlNet maintains illustration composition
- **Flexibility**: Can adapt to various illustration styles
- **Active Development**: Well-supported with regular updates

### Why MediaPipe for Face Detection?
- **Accuracy**: Excellent detection rates
- **Speed**: Fast inference, even on CPU
- **Reliability**: Production-ready from Google
- **No Heavy Dependencies**: Lighter than face_recognition

### Why Fallback Mode?
- **Accessibility**: Works on CPU-only environments
- **Speed**: Instant results for quick previews
- **Reliability**: Always provides output

## 🤝 Contributing

This is a prototype project. For improvements:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is for demonstration purposes. Please ensure you have appropriate licenses for:
- AI models (SDXL, ControlNet)
- Images used for testing
- Any commercial deployment

## 🙏 Acknowledgments

- **Stability AI**: SDXL model
- **Hugging Face**: Diffusers library
- **Google**: MediaPipe face detection
- **FastAPI**: Modern Python web framework
- **Vercel**: Next.js framework

## 📧 Support

For questions or issues:
1. Check the troubleshooting section
2. Review closed issues on GitHub
3. Open a new issue with detailed description

---

**Built with ❤️ using Next.js, Python, and AI**
