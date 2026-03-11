#!/usr/bin/env python3
"""
Test script for the improved disease classifier
Generates synthetic retinal images for each disease class and tests predictions
"""

import numpy as np
import base64
from io import BytesIO
from PIL import Image
import requests
import json

# Create synthetic retinal images for testing
def create_synthetic_image(disease_type):
    """Generate a synthetic retinal image with disease markers"""
    img_array = np.ones((224, 224, 3), dtype=np.uint8) * 120  # Base retina color
    
    if disease_type == 'WNL':
        # Healthy: good contrast, normal patterns
        center = 112
        # Add optic disc
        cv2.circle(img_array, (60, 60), 30, (140, 100, 80), -1)
        # Add foveal region
        img_array[center-20:center+20, center-20:center+20] = 130
        
    elif disease_type == 'ARMD':
        # Drusen and pigment changes
        center = 112
        for _ in range(8):
            x, y = np.random.randint(50, 174, 2)
            cv2.circle(img_array, (x, y), 3, (90, 80, 70), -1)  # Drusen (dark spots)
        img_array[100:150, 100:150] += np.random.randint(-20, 20, (50, 50, 3))
        
    elif disease_type == 'CATARACT':
        # Lens opacity - hazy overall image
        img_array = (img_array * 0.6 + 100).astype(np.uint8)  # Reduced brightness
        # Add uniform haziness
        noise = np.random.normal(0, 10, (224, 224, 3))
        img_array = np.clip(img_array + noise, 0, 255).astype(np.uint8)
        
    elif disease_type == 'DR':
        # Hemorrhages and exudates
        center = 112
        # Dark hemorrhages
        for _ in range(6):
            x, y = np.random.randint(50, 174, 2)
            cv2.circle(img_array, (x, y), 5, (40, 30, 20), -1)  # Dark hemorrhages
        # Bright exudates
        for _ in range(5):
            x, y = np.random.randint(50, 174, 2)
            cv2.circle(img_array, (x, y), 3, (200, 180, 150), -1)  # Bright exudates
            
    elif disease_type == 'GL':
        # Optic disc cupping (darker disc)
        # Add darkened optic disc with cupping
        cv2.circle(img_array, (60, 60), 35, (80, 60, 40), -1)  # Dark disc
        cv2.circle(img_array, (60, 60), 20, (100, 80, 60), -1)  # Cup
        
    elif disease_type == 'RB':
        # Retinal tumor/mass (bright region)
        center = 112
        cv2.circle(img_array, (center, center), 30, (220, 200, 180), -1)  # Bright tumor
        cv2.circle(img_array, (center, center), 25, (240, 220, 200), -1)  # Tumor interior
    
    # Convert to PIL image
    img = Image.fromarray(img_array.astype(np.uint8))
    
    # Convert to base64
    buffered = BytesIO()
    img.save(buffered, format='PNG')
    img_base64 = base64.b64encode(buffered.getvalue()).decode()
    
    return f"data:image/png;base64,{img_base64}"

# Test the API
def test_disease_classification():
    """Test classifier with synthetic images"""
    diseases = ['WNL', 'ARMD', 'CATARACT', 'DR', 'GL', 'RB']
    
    print("=" * 80)
    print("TESTING IMPROVED DISEASE CLASSIFIER")
    print("=" * 80)
    
    results = {}
    
    for disease in diseases:
        # Generate synthetic image - simple numpy approach without cv2
        img_array = np.ones((224, 224, 3), dtype=np.uint8) * 120
        
        if disease == 'WNL':
            # Healthy: good contrast, normal brightness
            img_array[:, :] = np.random.randint(110, 140, (224, 224, 3)).astype(np.uint8)
            
        elif disease == 'ARMD':
            # Darker drusen spots
            img_array[:, :] = np.random.randint(100, 130, (224, 224, 3)).astype(np.uint8)
            for i in range(10):
                x, y = np.random.randint(50, 174, 2)
                img_array[max(0,y-5):min(224,y+5), max(0,x-5):min(224,x+5)] = 60
                
        elif disease == 'CATARACT':
            # Reduced brightness, low contrast
            img_array[:, :] = np.random.randint(90, 110, (224, 224, 3)).astype(np.uint8)
            
        elif disease == 'DR':
            # Bright spots (exudates) and dark spots (hemorrhages)
            img_array[:, :] = np.random.randint(110, 140, (224, 224, 3)).astype(np.uint8)
            # Add bright exudates
            for i in range(5):
                x, y = np.random.randint(50, 174, 2)
                img_array[max(0,y-3):min(224,y+3), max(0,x-3):min(224,x+3)] = 220
            # Add dark hemorrhages
            for i in range(6):
                x, y = np.random.randint(50, 174, 2)
                img_array[max(0,y-5):min(224,y+5), max(0,x-5):min(224,x+5)] = 30
                
        elif disease == 'GL':
            # Darkened edges, normal center
            img_array[:50, :] = 80  # Dark top
            img_array[-50:, :] = 80  # Dark bottom
            img_array[:, :50] = 80  # Dark left
            img_array[:, -50:] = 80  # Dark right
            img_array[50:174, 50:174] = 130  # Normal center
            
        elif disease == 'RB':
            # Bright central mass
            img_array[:, :] = np.random.randint(110, 130, (224, 224, 3)).astype(np.uint8)
            center_y, center_x = 112, 112
            for y in range(max(0, center_y-30), min(224, center_y+30)):
                for x in range(max(0, center_x-30), min(224, center_x+30)):
                    dist = np.sqrt((x-center_x)**2 + (y-center_y)**2)
                    if dist < 30:
                        img_array[y, x] = int(220 - dist*2)
        
        # Convert to PIL image
        img = Image.fromarray(img_array.astype(np.uint8))
        
        # Convert to base64
        buffered = BytesIO()
        img.save(buffered, format='PNG')
        img_str = base64.b64encode(buffered.getvalue()).decode()
        img_base64 = f"data:image/png;base64,{img_str}"
        
        # Send to API
        try:
            print(f"\nTesting: {disease}")
            print("-" * 80)
            
            response = requests.post(
                'http://localhost:5000/api/predict',
                json={'image': img_base64},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                predicted = result['severity']
                confidence = result['confidence']
                predictions = result['predictions']
                
                print(f"Predicted: {predicted} (Confidence: {confidence:.1%})")
                print(f"Predictions:")
                for dis, prob in sorted(predictions.items(), key=lambda x: -x[1]):
                    print(f"  {dis:10} : {prob:6.1%}")
                
                results[disease] = {
                    'predicted': predicted,
                    'confidence': confidence,
                    'correct': predicted == disease
                }
                
                if predicted == disease:
                    print("✅ CORRECT")
                else:
                    print(f"❌ WRONG (Expected {disease})")
            else:
                print(f"❌ Error: {response.status_code}")
                print(response.text)
                
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    
    correct = sum(1 for r in results.values() if r['correct'])
    total = len(results)
    accuracy = correct / total * 100 if total > 0 else 0
    
    print(f"Accuracy: {correct}/{total} ({accuracy:.1f}%)")
    print("\nPer-disease results:")
    for disease, result in results.items():
        status = "✅" if result['correct'] else "❌"
        print(f"  {status} {disease:10} -> {result['predicted']:10} (Conf: {result['confidence']:.1%})")

if __name__ == "__main__":
    try:
        test_disease_classification()
    except ConnectionError:
        print("❌ Cannot connect to AI API at localhost:5000")
        print("Make sure the Flask server is running: python ai_api.py")
