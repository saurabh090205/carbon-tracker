
import sys
print(f"Executable: {sys.executable}")
print("Path:")
for p in sys.path:
    print(p)

try:
    import optuna
    print("Optuna imported successfully")
    print(f"Optuna file: {optuna.__file__}")
except ImportError as e:
    print(f"ImportError: {e}")
except Exception as e:
    print(f"Error: {e}")
