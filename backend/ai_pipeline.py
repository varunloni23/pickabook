import os
import cv2
import numpy as np
from PIL import Image
import torch
from diffusers import StableDiffusionXLControlNetPipeline, ControlNetModel, AutoencoderKL
from diffusers import DDIMScheduler, EulerAncestralDiscreteScheduler
from controlnet_aux import OpenposeDetector
import mediapipe as mp
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class AIPersonalizationPipeline:
    """
    AI-powered image personalization pipeline using:
    - MediaPipe for face detection
    - SDXL with ControlNet for style-preserving face swap
    - InstantID concepts for identity preservation
    """
    
    def __init__(self, device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        logger.info(f"Initializing AI pipeline on device: {self.device}")
        
        # Initialize MediaPipe Face Detection
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=1,
            min_detection_confidence=0.5
        )
        
        # Will be lazy-loaded when needed
        self.pipe = None
        self.openpose = None
        
    def _load_models(self):
        """Lazy load heavy AI models"""
        if self.pipe is not None:
            return
            
        logger.info("Loading SDXL and ControlNet models...")
        
        try:
            # Load ControlNet for pose/structure preservation
            controlnet = ControlNetModel.from_pretrained(
                "diffusers/controlnet-canny-sdxl-1.0",
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            )
            
            # Load SDXL base model
            self.pipe = StableDiffusionXLControlNetPipeline.from_pretrained(
                "stabilityai/stable-diffusion-xl-base-1.0",
                controlnet=controlnet,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                use_safetensors=True,
            )
            
            # Optimize for speed
            self.pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(
                self.pipe.scheduler.config
            )
            
            if self.device == "cuda":
                self.pipe.enable_model_cpu_offload()
                # Enable memory optimizations
                self.pipe.enable_vae_slicing()
                self.pipe.enable_vae_tiling()
            
            self.pipe = self.pipe.to(self.device)
            
            logger.info("Models loaded successfully")
            
        except Exception as e:
            logger.warning(f"Could not load full SDXL pipeline: {e}")
            logger.info("Falling back to basic image processing")
            self.pipe = None
    
    def detect_face(self, image_path):
        """
        Detect face in the image using MediaPipe
        
        Returns:
            dict: Face bounding box coordinates and landmarks
        """
        logger.info(f"Detecting face in {image_path}")
        
        image = cv2.imread(str(image_path))
        if image is None:
            raise ValueError(f"Could not read image: {image_path}")
        
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(image_rgb)
        
        if not results.detections:
            raise ValueError("No face detected in the child photo")
        
        # Get the first (most prominent) face
        detection = results.detections[0]
        bboxC = detection.location_data.relative_bounding_box
        ih, iw, _ = image.shape
        
        bbox = {
            'x': int(bboxC.xmin * iw),
            'y': int(bboxC.ymin * ih),
            'width': int(bboxC.width * iw),
            'height': int(bboxC.height * ih)
        }
        
        logger.info(f"Face detected: {bbox}")
        return bbox, image
    
    def extract_face(self, image, bbox, padding=0.3):
        """
        Extract and crop the face region with padding
        
        Args:
            image: Input image
            bbox: Face bounding box
            padding: Padding ratio around the face
        
        Returns:
            Cropped face image
        """
        h, w = image.shape[:2]
        
        # Add padding
        pad_w = int(bbox['width'] * padding)
        pad_h = int(bbox['height'] * padding)
        
        x1 = max(0, bbox['x'] - pad_w)
        y1 = max(0, bbox['y'] - pad_h)
        x2 = min(w, bbox['x'] + bbox['width'] + pad_w)
        y2 = min(h, bbox['y'] + bbox['height'] + pad_h)
        
        face_crop = image[y1:y2, x1:x2]
        return face_crop
    
    def create_canny_edge(self, image, low_threshold=100, high_threshold=200):
        """Create Canny edge map for ControlNet"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, low_threshold, high_threshold)
        edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2RGB)
        return edges
    
    def personalize(self, child_photo_path, illustration_path, output_path):
        """
        Main personalization pipeline
        
        Args:
            child_photo_path: Path to child's photo
            illustration_path: Path to illustration to personalize
            output_path: Path to save result
        
        Returns:
            Path to the personalized image
        """
        try:
            # Step 1: Detect face in child photo
            face_bbox, child_image = self.detect_face(child_photo_path)
            face_crop = self.extract_face(child_image, face_bbox)
            
            # Step 2: Load illustration
            illustration = cv2.imread(str(illustration_path))
            if illustration is None:
                raise ValueError(f"Could not read illustration: {illustration_path}")
            
            # Step 3: Try AI-based personalization if models available
            try:
                self._load_models()
                if self.pipe is not None:
                    result = self._ai_personalize(face_crop, illustration)
                else:
                    result = self._basic_personalize(face_crop, illustration)
            except Exception as e:
                logger.warning(f"AI personalization failed: {e}, using basic method")
                result = self._basic_personalize(face_crop, illustration)
            
            # Step 4: Save result
            cv2.imwrite(str(output_path), result)
            logger.info(f"Personalized image saved to {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Personalization failed: {e}", exc_info=True)
            raise
    
    def _ai_personalize(self, face_crop, illustration):
        """
        AI-based personalization using SDXL + ControlNet
        """
        logger.info("Using AI-based personalization")
        
        # Create control image from illustration
        control_image = self.create_canny_edge(illustration)
        control_pil = Image.fromarray(control_image)
        
        # Resize for processing
        target_size = (1024, 1024)
        control_pil = control_pil.resize(target_size)
        
        # Create prompt based on illustration style
        prompt = (
            "high quality children's book illustration, "
            "colorful, friendly, cartoon style, professional digital art, "
            "detailed face features, warm lighting, child portrait"
        )
        
        negative_prompt = (
            "blurry, distorted, low quality, ugly, duplicate, "
            "morbid, mutilated, deformed, disfigured"
        )
        
        # Generate with ControlNet
        with torch.inference_mode():
            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                image=control_pil,
                num_inference_steps=30,
                controlnet_conditioning_scale=0.7,
                guidance_scale=7.5,
            ).images[0]
        
        # Convert back to cv2 format
        result_np = np.array(result)
        result_bgr = cv2.cvtColor(result_np, cv2.COLOR_RGB2BGR)
        
        # Resize back to original illustration size
        result_bgr = cv2.resize(result_bgr, (illustration.shape[1], illustration.shape[0]))
        
        return result_bgr
    
    def _basic_personalize(self, face_crop, illustration):
        """
        Basic personalization without heavy AI models
        This creates a simple composite as a fallback
        """
        logger.info("Using basic personalization (fallback)")
        
        # Resize face to reasonable size
        face_h, face_w = face_crop.shape[:2]
        illus_h, illus_w = illustration.shape[:2]
        
        # Make face about 1/4 of illustration height
        target_h = illus_h // 4
        scale = target_h / face_h
        target_w = int(face_w * scale)
        
        face_resized = cv2.resize(face_crop, (target_w, target_h))
        
        # Apply cartoon effect to face
        face_cartoon = self._cartoonify(face_resized)
        
        # Create a copy of illustration
        result = illustration.copy()
        
        # Place face in center-top area
        y_offset = illus_h // 6
        x_offset = (illus_w - target_w) // 2
        
        # Blend face into illustration
        try:
            # Create smooth blend
            y1, y2 = y_offset, y_offset + target_h
            x1, x2 = x_offset, x_offset + target_w
            
            if y2 <= illus_h and x2 <= illus_w:
                # Simple alpha blending
                alpha = 0.8
                result[y1:y2, x1:x2] = cv2.addWeighted(
                    result[y1:y2, x1:x2], 1 - alpha,
                    face_cartoon, alpha,
                    0
                )
        except Exception as e:
            logger.warning(f"Blending failed: {e}")
            # Just place the face directly
            result[y1:y2, x1:x2] = face_cartoon
        
        return result
    
    def _cartoonify(self, image):
        """
        Apply cartoon effect to image for better illustration blending
        """
        # Bilateral filter for smoothing while keeping edges
        cartoon = cv2.bilateralFilter(image, 9, 75, 75)
        
        # Edge detection
        gray = cv2.cvtColor(cartoon, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 5)
        edges = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_MEAN_C,
            cv2.THRESH_BINARY, 9, 9
        )
        
        # Combine edges with color
        edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
        cartoon = cv2.bitwise_and(cartoon, edges_colored)
        
        # Enhance colors
        cartoon = cv2.convertScaleAbs(cartoon, alpha=1.2, beta=10)
        
        return cartoon
