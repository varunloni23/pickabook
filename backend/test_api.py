#!/usr/bin/env python3
"""
Test script for the Photo Personalizer API
"""

import sys
import requests
from pathlib import Path

API_URL = "http://localhost:8000"

def test_health():
    """Test health check endpoint"""
    print("🏥 Testing health check...")
    try:
        response = requests.get(f"{API_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_personalize(child_photo_path, illustration_path):
    """Test personalization endpoint"""
    print("\n🎨 Testing personalization...")
    
    # Check if files exist
    child_photo = Path(child_photo_path)
    illustration = Path(illustration_path)
    
    if not child_photo.exists():
        print(f"❌ Child photo not found: {child_photo_path}")
        return False
    
    if not illustration.exists():
        print(f"❌ Illustration not found: {illustration_path}")
        return False
    
    print(f"📤 Uploading files...")
    print(f"   Child photo: {child_photo.name}")
    print(f"   Illustration: {illustration.name}")
    
    try:
        files = {
            'child_photo': open(child_photo, 'rb'),
            'illustration': open(illustration, 'rb')
        }
        
        response = requests.post(
            f"{API_URL}/api/personalize",
            files=files,
            timeout=120  # 2 minutes timeout
        )
        
        if response.status_code == 200:
            # Save result
            output_path = Path("test_result.png")
            with open(output_path, 'wb') as f:
                f.write(response.content)
            print(f"✅ Personalization successful!")
            print(f"   Result saved to: {output_path.absolute()}")
            return True
        else:
            error_data = response.json() if response.headers.get('content-type') == 'application/json' else response.text
            print(f"❌ Personalization failed: {response.status_code}")
            print(f"   Error: {error_data}")
            return False
            
    except requests.exceptions.Timeout:
        print("❌ Request timed out (processing may take longer)")
        return False
    except Exception as e:
        print(f"❌ Personalization error: {e}")
        return False

def main():
    print("=" * 50)
    print("Photo Personalizer API Test Suite")
    print("=" * 50)
    print()
    
    # Test 1: Health check
    health_ok = test_health()
    
    if not health_ok:
        print("\n⚠️  Backend not responding. Make sure it's running on port 8000")
        sys.exit(1)
    
    # Test 2: Personalization
    if len(sys.argv) >= 3:
        child_photo = sys.argv[1]
        illustration = sys.argv[2]
        personalize_ok = test_personalize(child_photo, illustration)
    else:
        print("\n⚠️  No test images provided")
        print("\nUsage:")
        print(f"  python {sys.argv[0]} <child_photo> <illustration>")
        print("\nExample:")
        print(f"  python {sys.argv[0]} child.jpg illustration.png")
        personalize_ok = None
    
    # Summary
    print("\n" + "=" * 50)
    print("Test Summary")
    print("=" * 50)
    print(f"Health Check: {'✅ PASS' if health_ok else '❌ FAIL'}")
    if personalize_ok is not None:
        print(f"Personalization: {'✅ PASS' if personalize_ok else '❌ FAIL'}")
    print()

if __name__ == "__main__":
    main()
