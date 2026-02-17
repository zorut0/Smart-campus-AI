#!/usr/bin/env python3
import requests
import json

API_URL = "http://localhost:8000"

print("Testing endpoints...\n")

# Test 1: People detection
print("1. Testing /people/A101...")
try:
    response = requests.get(f"{API_URL}/people/A101")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
except Exception as e:
    print(f"Error: {e}\n")

# Test 2: Emotion detection
print("2. Testing /emotion/A101...")
try:
    response = requests.get(f"{API_URL}/emotion/A101")
    print(f"Status: {response.status_code}")
    data = response.json()
    if "emotions" in data:
        print(f"Emotions found: {data['emotions']}")
        print(f"Total faces: {data.get('total_faces', 0)}")
    else:
        print(f"Response: {json.dumps(data, indent=2)}")
    print()
except Exception as e:
    print(f"Error: {e}\n")

# Test 3: Crowd status
print("3. Testing /crowd/A101...")
try:
    response = requests.get(f"{API_URL}/crowd/A101")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}\n")
except Exception as e:
    print(f"Error: {e}\n")

# Test 4: Check if video streaming is available
print("4. Checking /video/A101 endpoint...")
try:
    response = requests.head(f"{API_URL}/video/A101")
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type', 'N/A')}\n")
except Exception as e:
    print(f"Error: {e}\n")

print("Tests completed!")
