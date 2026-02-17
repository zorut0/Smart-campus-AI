from app.main import app

print("Main module imports OK")
print("\nRegistered routes:")
for route in app.routes:
    if hasattr(route, 'path'):
        print(f"  {route.path}")
