# Technical Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         User Browser                         │
│                  (Next.js Frontend - React)                  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ HTTP/HTTPS
                      │ (REST API)
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                    FastAPI Backend                           │
│                   (Python 3.10+)                             │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              API Layer (main.py)                     │  │
│  │  - File upload handling                              │  │
│  │  - Request validation                                │  │
│  │  - Error handling                                    │  │
│  └──────────────────────┬───────────────────────────────┘  │
│                         │                                    │
│  ┌──────────────────────▼───────────────────────────────┐  │
│  │       AI Pipeline (ai_pipeline.py)                   │  │
│  │                                                       │  │
│  │  ┌─────────────────────────────────────────────┐    │  │
│  │  │  Face Detection (MediaPipe)                 │    │  │
│  │  └─────────────────┬───────────────────────────┘    │  │
│  │                    │                                 │  │
│  │  ┌─────────────────▼───────────────────────────┐    │  │
│  │  │  Face Extraction & Preprocessing            │    │  │
│  │  └─────────────────┬───────────────────────────┘    │  │
│  │                    │                                 │  │
│  │         ┌──────────▼──────────┐                     │  │
│  │         │  Processing Mode     │                     │  │
│  │         └──┬──────────────┬───┘                     │  │
│  │            │              │                           │  │
│  │    ┌───────▼─────┐  ┌────▼──────────┐              │  │
│  │    │   Advanced  │  │    Fallback    │              │  │
│  │    │  SDXL +     │  │    Basic       │              │  │
│  │    │  ControlNet │  │   Processing   │              │  │
│  │    └───────┬─────┘  └────┬──────────┘              │  │
│  │            │              │                           │  │
│  │            └──────┬───────┘                           │  │
│  │                   │                                   │  │
│  │  ┌────────────────▼───────────────────────────┐     │  │
│  │  │  Output Generation & Post-processing       │     │  │
│  │  └────────────────────────────────────────────┘     │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. Upload Phase
```
User → Select Files → ImageUploader Component → FormData → API Request
```

### 2. Processing Phase
```
Backend Receives Files
    ↓
Save to Temporary Storage
    ↓
Validate File Types & Sizes
    ↓
Initialize AI Pipeline
    ↓
Detect Face (MediaPipe)
    ↓
Extract Face Region
    ↓
Load Illustration
    ↓
Choose Processing Mode (GPU/CPU)
    ↓
Apply AI Personalization
    ↓
Generate Output Image
    ↓
Return to Client
```

### 3. Result Display Phase
```
API Response → Blob Conversion → Object URL → ResultDisplay Component → User Download
```

## Component Architecture

### Frontend Components

#### `app/page.tsx` (Main Page)
- State management for uploads and results
- Orchestrates upload and processing flow
- Handles error states

#### `components/ImageUploader.tsx`
- Drag-and-drop functionality
- File preview
- Validation
- Clear/reset capability

#### `components/ResultDisplay.tsx`
- Display personalized image
- Download functionality
- Reset to upload new images

### Backend Modules

#### `main.py` (API Server)
- FastAPI application setup
- CORS configuration
- Endpoint definitions
- Request/response handling
- Error management

#### `ai_pipeline.py` (AI Logic)
- Face detection using MediaPipe
- Face extraction with padding
- AI model loading (lazy)
- SDXL + ControlNet processing
- Fallback processing
- Image blending and compositing

## AI Pipeline Details

### Face Detection
**Library**: MediaPipe Face Detection
- Model: Full-range model (model_selection=1)
- Confidence threshold: 0.5
- Returns: Bounding box coordinates

### Advanced Mode (SDXL + ControlNet)
**Models**:
- Base: `stabilityai/stable-diffusion-xl-base-1.0`
- ControlNet: `diffusers/controlnet-canny-sdxl-1.0`

**Process**:
1. Extract canny edges from illustration
2. Use edges as control signal
3. Generate with prompt describing illustration style
4. Apply child's facial features
5. Maintain illustration structure

**Parameters**:
- Inference steps: 30
- ControlNet scale: 0.7
- Guidance scale: 7.5
- Scheduler: Euler Ancestral Discrete

### Fallback Mode
**Techniques**:
1. Bilateral filtering (smoothing)
2. Edge detection
3. Cartoon effect
4. Simple alpha blending

## Technology Stack

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **HTTP Client**: Fetch API
- **File Handling**: HTML5 File API

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.10+
- **Web Server**: Uvicorn
- **AI Framework**: PyTorch 2.1+
- **Diffusion**: Diffusers library
- **Face Detection**: MediaPipe
- **Image Processing**: OpenCV, PIL

### AI Models
- **Generation**: Stable Diffusion XL
- **Control**: ControlNet
- **Detection**: MediaPipe Face Detection

## Performance Optimizations

### Frontend
- Lazy loading of images
- Component memoization
- Optimistic UI updates
- Blob URL management

### Backend
- Lazy model loading
- Model CPU offloading
- VAE slicing and tiling
- Torch inference mode
- Result caching (future)

### AI Pipeline
- GPU utilization when available
- Memory-efficient processing
- Automatic fallback to CPU
- Optimized inference steps

## Security Considerations

### Frontend
- Client-side file validation
- Maximum file size enforcement
- Type checking
- HTTPS in production

### Backend
- File type validation
- Size limits
- Input sanitization
- CORS configuration
- Rate limiting (recommended)

## Scalability

### Current Design
- Stateless API
- Synchronous processing
- Single-instance deployment

### Future Enhancements
- Queue-based processing
- Redis for caching
- Horizontal scaling
- CDN for results
- Async processing

## Error Handling

### Frontend
- User-friendly error messages
- Loading states
- Retry capability
- Validation feedback

### Backend
- Try-catch blocks
- Graceful degradation
- Detailed logging
- HTTP status codes

## Monitoring Points

### Metrics to Track
- Request latency
- Processing time
- Error rates
- Memory usage
- GPU utilization
- Success/failure ratio

### Logging
- Request logs
- Processing pipeline steps
- Error traces
- Model loading times

## Deployment Architecture

### Development
```
Local Machine
├── Frontend (localhost:3000)
└── Backend (localhost:8000)
```

### Production
```
┌─────────────────┐
│   Vercel CDN    │  Frontend
│   (Edge)        │
└────────┬────────┘
         │
         │ HTTPS
         │
┌────────▼────────────┐
│  API Gateway        │
│  (Optional)         │
└────────┬────────────┘
         │
         │
┌────────▼────────────┐
│  Backend Server     │
│  (Railway/Render/   │
│   AWS/GCP)          │
└─────────────────────┘
```

## File Structure
```
/
├── app/                    # Next.js app
│   ├── page.tsx           # Main page
│   ├── layout.tsx         # Root layout
│   └── globals.css        # Global styles
├── components/            # React components
│   ├── ImageUploader.tsx
│   └── ResultDisplay.tsx
├── backend/               # Python backend
│   ├── main.py           # FastAPI app
│   ├── ai_pipeline.py    # AI logic
│   ├── requirements.txt
│   └── uploads/          # Temp storage
├── public/               # Static assets
└── package.json          # Frontend deps
```

## API Contract

### Request Format
```
POST /api/personalize
Content-Type: multipart/form-data

child_photo: <binary>
illustration: <binary>
```

### Response Format
```
200 OK
Content-Type: image/png

<binary image data>
```

### Error Format
```
400/500 Error
Content-Type: application/json

{
  "detail": "Error message"
}
```

## Development Workflow

1. **Local Development**
   - Frontend: Hot reload with Next.js
   - Backend: Auto-reload with uvicorn
   
2. **Testing**
   - Manual testing via UI
   - API testing with curl/Postman
   - Test script: `backend/test_api.py`

3. **Deployment**
   - Frontend: Push to GitHub → Auto-deploy via Vercel
   - Backend: Deploy to chosen platform
   - Update environment variables

## Future Enhancements

### Technical
- [ ] WebSocket for real-time progress
- [ ] Queue system for batch processing
- [ ] Result caching with Redis
- [ ] CDN integration
- [ ] Database for user history
- [ ] API rate limiting
- [ ] Metrics dashboard

### Features
- [ ] Multiple face support
- [ ] Style customization
- [ ] Batch processing
- [ ] Video support
- [ ] User accounts
- [ ] Gallery feature
