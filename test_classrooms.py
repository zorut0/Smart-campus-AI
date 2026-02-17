import requests
import time

API = "http://localhost:8000"

print("Testing both classrooms...\n")

# Test A101
print("A101 Emotion Test:")
try:
    r = requests.get(f"{API}/emotion/A101", timeout=60)
    print(f"  Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        print(f"  Total faces: {data.get('total_faces', 0)}")
except Exception as e:
    print(f"  Error: {e}")

# Test A102
print("\nA102 Emotion Test:")
try:
    r = requests.get(f"{API}/emotion/A102", timeout=60)
    print(f"  Status: {r.status_code}")
    if r.status_code == 200:
        data = r.json()
        print(f"  Total faces: {data.get('total_faces', 0)}")
except Exception as e:
    print(f"  Error: {e}")

# Test video stream response time
print("\nVideo Streaming Performance:")
start = time.time()
try:
    r = requests.get(f"{API}/video/A101", timeout=3, stream=True)
    elapsed = time.time() - start
    print(f"  A101 Stream: {r.status_code} (first chunk in {elapsed:.2f}s)")
except Exception as e:
    print(f"  A101 Error: {e}")

start = time.time()
try:
    r = requests.get(f"{API}/video/A102", timeout=3, stream=True)
    elapsed = time.time() - start
    print(f"  A102 Stream: {r.status_code} (first chunk in {elapsed:.2f}s)")
except Exception as e:
    print(f"  A102 Error: {e}")

print("\nTest complete!")
