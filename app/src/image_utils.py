import cv2
import numpy as np
from PIL import Image
import io
from typing import Tuple, Optional
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.src.config import Config

class ImageProcessor:
    """Utility class for image processing and validation"""
    
    def __init__(self):
        self.config = Config()
    
    def validate_image(self, image_file) -> Tuple[bool, str]:
        """Validate uploaded image file"""
        try:
            # Check file size (limit to 10MB)
            if hasattr(image_file, 'size') and image_file.size > 10 * 1024 * 1024:
                return False, "Image file too large. Maximum size is 10MB."
            
            # Try to open and validate the image
            image = Image.open(image_file)
            
            # Check format
            if image.format.lower() not in ['jpeg', 'jpg', 'png', 'bmp', 'tiff']:
                return False, f"Unsupported image format: {image.format}"
            
            # Check dimensions
            if image.size[0] > 4096 or image.size[1] > 4096:
                return False, "Image dimensions too large. Maximum size is 4096x4096 pixels."
            
            return True, "Image is valid"
            
        except Exception as e:
            return False, f"Invalid image file: {str(e)}"
    
    def preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for analysis"""
        try:
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize if too large
            max_size = self.config.MAX_IMAGE_SIZE
            if image.size[0] > max_size[0] or image.size[1] > max_size[1]:
                image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            return image
            
        except Exception as e:
            raise ValueError(f"Error preprocessing image: {str(e)}")
    
    def enhance_image_for_analysis(self, image: Image.Image) -> Image.Image:
        """Enhance image quality for better damage detection"""
        try:
            # Convert PIL to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Apply CLAHE (Contrast Limited Adaptive Histogram Equalization)
            lab = cv2.cvtColor(cv_image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            l = clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            enhanced = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
            
            # Apply slight sharpening
            kernel = np.array([[-1,-1,-1], [-1,9,-1], [-1,-1,-1]])
            sharpened = cv2.filter2D(enhanced, -1, kernel)
            
            # Convert back to PIL
            enhanced_pil = Image.fromarray(cv2.cvtColor(sharpened, cv2.COLOR_BGR2RGB))
            
            return enhanced_pil
            
        except Exception as e:
            # Return original image if enhancement fails
            return image
    
    def extract_image_metadata(self, image: Image.Image) -> dict:
        """Extract metadata from image"""
        metadata = {
            "format": image.format,
            "mode": image.mode,
            "size": image.size,
            "width": image.size[0],
            "height": image.size[1]
        }
        
        # Extract EXIF data if available
        if hasattr(image, '_getexif') and image._getexif():
            exif_data = image._getexif()
            if exif_data:
                metadata["exif"] = exif_data
        
        return metadata
    
    def create_thumbnail(self, image: Image.Image, size: Tuple[int, int] = (150, 150)) -> Image.Image:
        """Create thumbnail of the image"""
        thumbnail = image.copy()
        thumbnail.thumbnail(size, Image.Resampling.LANCZOS)
        return thumbnail
