from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
import uvicorn
import os
from pathlib import Path
import logging
from ai_pipeline import AIPersonalizationPipeline

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Photo Personalizer API",
    description="AI-powered illustration personalization service",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize directories
UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# Initialize AI pipeline (lazy loading)
ai_pipeline = None

def get_pipeline():
    global ai_pipeline
    if ai_pipeline is None:
        logger.info("Initializing AI pipeline...")
        ai_pipeline = AIPersonalizationPipeline()
    return ai_pipeline


@app.get("/")
async def root():
    return {
        "message": "Photo Personalizer API",
        "status": "running",
        "endpoints": {
            "personalize": "/api/personalize",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "pipeline_initialized": ai_pipeline is not None
    }


@app.post("/api/personalize")
async def personalize_image(
    child_photo: UploadFile = File(...),
    illustration: UploadFile = File(...)
):
    """
    Personalize an illustration with a child's photo
    
    Args:
        child_photo: The photo of the child's face
        illustration: The illustration to personalize
    
    Returns:
        The personalized image
    """
    try:
        logger.info(f"Received personalization request: {child_photo.filename}, {illustration.filename}")
        
        # Validate file types
        allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/webp"]
        if child_photo.content_type not in allowed_types:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid child photo format. Allowed: {allowed_types}"
            )
        if illustration.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid illustration format. Allowed: {allowed_types}"
            )
        
        # Save uploaded files
        child_photo_path = UPLOAD_DIR / f"child_{child_photo.filename}"
        illustration_path = UPLOAD_DIR / f"illustration_{illustration.filename}"
        
        with open(child_photo_path, "wb") as f:
            content = await child_photo.read()
            f.write(content)
        
        with open(illustration_path, "wb") as f:
            content = await illustration.read()
            f.write(content)
        
        logger.info(f"Files saved: {child_photo_path}, {illustration_path}")
        
        # Get AI pipeline and process
        pipeline = get_pipeline()
        output_path = OUTPUT_DIR / f"personalized_{child_photo.filename}"
        
        logger.info("Starting AI personalization...")
        result_path = pipeline.personalize(
            child_photo_path=str(child_photo_path),
            illustration_path=str(illustration_path),
            output_path=str(output_path)
        )
        
        logger.info(f"Personalization complete: {result_path}")
        
        # Return the image
        if os.path.exists(result_path):
            return FileResponse(
                result_path,
                media_type="image/png",
                headers={
                    "Content-Disposition": f"attachment; filename=personalized_{child_photo.filename}"
                }
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to generate personalized image")
        
    except Exception as e:
        logger.error(f"Error during personalization: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
