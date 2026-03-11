#!/usr/bin/env python3
"""
Test the disease classifier with REAL retinal images from MIRAGE dataset
"""

import os
import base64
import requests
import glob
from pathlib import Path

def test_with_real_images():
    """Test classifier with actual retinal images"""
    dataset_path = r"C:\Users\admin\Desktop\macular-edema\research\Dataset"
    
    diseases = ['WNL', 'ARMD', 'CATARACT', 'DR', 'GL', 'RB']
    
    print("=" * 80)
    print("TESTING WITH REAL MIRAGE DATASET IMAGES")
    print("=" * 80)
    
    results = {}
    
    for disease in diseases:
        disease_path = os.path.join(dataset_path, disease)
        
        if not os.path.exists(disease_path):
            print(f"\n❌ {disease}: Folder not found at {disease_path}")
            continue
        
        # Get first image from the disease folder
        images = glob.glob(os.path.join(disease_path, "*.jpg"))
        
        if not images:
            print(f"\n❌ {disease}: No images found in {disease_path}")
            continue
        
        image_path = images[0]
        
        print(f"\n{'='*80}")
        print(f"Testing: {disease}")
        print(f"Image: {Path(image_path).name}")
        print("-" * 80)
        
        try:
            # Read and encode image
            with open(image_path, 'rb') as f:
                image_base64 = base64.b64encode(f.read()).decode()
            
            image_data = f"data:image/jpeg;base64,{image_base64}"
            
            # Send to API
            response = requests.post(
                'http://localhost:5000/api/predict',
                json={'image': image_data},
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                predicted = result['severity']
                confidence = result['confidence']
                predictions = result['predictions']
                
                # Sort predictions by probability
                sorted_predictions = sorted(predictions.items(), key=lambda x: -x[1])
                
                print(f"✅ Prediction: {predicted} (Confidence: {confidence:.1%})")
                print(f"\nAll predictions:")
                for dis, prob in sorted_predictions:
                    marker = "▶ " if dis == predicted else "  "
                    print(f"{marker}{dis:10} : {prob:6.1%}")
                
                # Analysis
                print(f"\nClinical Analysis:")
                print(f"  {result['analysis'][:100]}...")
                print(f"\nAffected Regions: {result['affected_regions']}")
                print(f"Recommendation: {result['recommendation'][:60]}...")
                
                # Check if correct
                if predicted == disease:
                    print(f"\n✅ CORRECT DIAGNOSIS!")
                    results[disease] = True
                else:
                    print(f"\n⚠️  Predicted {predicted}, but expected {disease}")
                    results[disease] = False
                    
            else:
                print(f"❌ Error: {response.status_code}")
                print(response.text)
                results[disease] = False
                
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
            results[disease] = False
    
    # Summary
    print("\n" + "=" * 80)
    print("FINAL SUMMARY")
    print("=" * 80)
    
    if results:
        correct = sum(1 for v in results.values() if v)
        total = len(results)
        accuracy = correct / total * 100 if total > 0 else 0
        
        print(f"\nAccuracy: {correct}/{total} ({accuracy:.1f}%)")
        print(f"\nDetailed Results:")
        for disease, is_correct in results.items():
            status = "✅" if is_correct else "❌"
            print(f"  {status} {disease}")
        
        if accuracy == 100:
            print("\n🎉 PERFECT! All diseases classified correctly!")
        elif accuracy >= 50:
            print(f"\n✅ Good performance! {accuracy:.0f}% accuracy achieved.")
        else:
            print(f"\n📊 Classifier is learning. {accuracy:.0f}% accuracy - fine-tuning recommended.")
    else:
        print("\n❌ No test results obtained. Check dataset paths and API connectivity.")

if __name__ == "__main__":
    try:
        test_with_real_images()
    except ConnectionError:
        print("❌ Cannot connect to AI API at localhost:5000")
        print("Make sure the Flask server is running: python ai_api.py")
