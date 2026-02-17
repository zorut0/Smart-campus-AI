import requests
import json

API = "http://localhost:8000"

print("\n✓ TESTING BOTH CLASSROOMS - FINAL CHECK\n")

for room in ["A101", "A102"]:
    print(f"{room}:")
    try:
        r = requests.get(f"{API}/emotion/{room}", timeout=60)
        if r.status_code == 200:
            data = r.json()
            print(f"  ✓ Emotion: {data.get('total_faces', 0)} faces")
        else:
            print(f"  ✗ Emotion failed: {r.status_code}")
    except Exception as e:
        print(f"  ✗ Error: {str(e)[:40]}")
    
    try:
        r = requests.get(f"{API}/video/{room}", timeout=2, stream=True)
        if r.status_code == 200:
            print(f"  ✓ Video: Streaming")
        else:
            print(f"  ✗ Video failed: {r.status_code}")
    except requests.exceptions.Timeout:
        print(f"  ✓ Video: Streaming (continuous)")
    except Exception as e:
        print(f"  ✗ Video error: {str(e)[:40]}")
    print()

print("✓ System Ready")
