"""
Image-Based Claim Verification (Stage 4)

Uses OpenCV to analyze claim images for duplicates and damage assessment.
"""

import os
import numpy as np

# Optional imports - graceful fallback if not installed
try:
    import cv2
    CV2_AVAILABLE = True
except ImportError:
    cv2 = None
    CV2_AVAILABLE = False

try:
    import imagehash
    from PIL import Image
    IMAGEHASH_AVAILABLE = True
except ImportError:
    imagehash = None
    Image = None
    IMAGEHASH_AVAILABLE = False


class ImageAnalyzer:
    """Image verification using OpenCV"""
    
    def __init__(self):
        """Initialize image analyzer"""
        self.similarity_threshold = 0.9  # Threshold for duplicate detection
    
    def calculate_image_hash(self, image_path):
        """Calculate perceptual hash for duplicate detection"""
        if not IMAGEHASH_AVAILABLE:
            return None
        try:
            img = Image.open(image_path)
            return imagehash.average_hash(img)
        except Exception as e:
            print(f"Error calculating hash: {e}")
            return None
    
    def detect_duplicate_images(self, claim):
        """Check for duplicate images in claim"""
        images = claim.images.all()
        
        if images.count() < 2:
            return {
                'has_duplicates': False,
                'duplicate_count': 0,
                'risk_score': 0
            }
        
        # Calculate hashes for all images
        hashes = []
        for img in images:
            if os.path.exists(img.image.path):
                img_hash = self.calculate_image_hash(img.image.path)
                if img_hash:
                    hashes.append((img.id, img_hash))
        
        # Check for duplicates
        duplicates = []
        for i in range(len(hashes)):
            for j in range(i + 1, len(hashes)):
                hash_diff = hashes[i][1] - hashes[j][1]
                if hash_diff < 5:  # Very similar images
                    duplicates.append((hashes[i][0], hashes[j][0]))
        
        if duplicates:
            return {
                'has_duplicates': True,
                'duplicate_count': len(duplicates),
                'risk_score': min(100, len(duplicates) * 40),
                'description': f'Found {len(duplicates)} duplicate/similar images (Possible manipulation)'
            }
        
        return {
            'has_duplicates': False,
            'duplicate_count': 0,
            'risk_score': 0
        }
    
    def assess_damage_severity(self, image_path):
        """Assess damage in image using edge detection"""
        if not CV2_AVAILABLE:
            return 5  # Return neutral score if cv2 not available
        try:
            # Read image
            img = cv2.imread(image_path)
            if img is None:
                return 0
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur
            blurred = cv2.GaussianBlur(gray, (5, 5), 0)
            
            # Edge detection
            edges = cv2.Canny(blurred, 50, 150)
            
            # Calculate edge density (proxy for damage)
            edge_density = np.sum(edges > 0) / edges.size
            
            # Normalize to 0-10 scale
            damage_score = min(10, edge_density * 100)
            
            return damage_score
        
        except Exception as e:
            print(f"Error assessing damage: {e}")
            return 0
    
    def verify_damage_consistency(self, claim):
        """Check if damage level matches claimed amount"""
        images = claim.images.all()
        
        if not images:
            return {
                'consistent': False,
                'risk_score': 30,
                'description': 'No damage images provided'
            }
        
        # Calculate average damage score
        damage_scores = []
        for img in images:
            if os.path.exists(img.image.path):
                score = self.assess_damage_severity(img.image.path)
                damage_scores.append(score)
        
        if not damage_scores:
            return {
                'consistent': False,
                'risk_score': 20,
                'description': 'Could not analyze images'
            }
        
        avg_damage = np.mean(damage_scores)
        
        # Estimate expected damage based on claim amount
        amount = float(claim.claim_amount)
        
        # Simple heuristic: higher amounts should show more damage
        expected_damage = min(10, amount / 2000)
        
        # Check consistency
        damage_diff = abs(avg_damage - expected_damage)
        
        if damage_diff > 5:
            return {
                'consistent': False,
                'risk_score': min(100, damage_diff * 15),
                'avg_damage_score': avg_damage,
                'expected_damage': expected_damage,
                'description': f'Damage level ({avg_damage:.1f}) inconsistent with claim amount ${amount:,.2f}'
            }
        
        return {
            'consistent': True,
            'risk_score': 0,
            'avg_damage_score': avg_damage,
            'expected_damage': expected_damage
        }
    
    def analyze_claim_images(self, claim):
        """Run complete image analysis"""
        # Check for duplicates
        duplicate_result = self.detect_duplicate_images(claim)
        
        # Verify damage consistency
        consistency_result = self.verify_damage_consistency(claim)
        
        # Calculate overall image risk score
        image_risk_score = (duplicate_result['risk_score'] * 0.6 + 
                           consistency_result['risk_score'] * 0.4)
        
        flags = []
        if duplicate_result.get('has_duplicates'):
            flags.append(duplicate_result['description'])
        if not consistency_result.get('consistent'):
            flags.append(consistency_result['description'])
        
        return {
            'image_risk_score': min(100, image_risk_score),
            'duplicate_detection': duplicate_result,
            'damage_consistency': consistency_result,
            'flags': flags,
            'total_images': claim.images.count()
        }
