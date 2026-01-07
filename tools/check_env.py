import sys
import shutil
import urllib.request
import json

def check_python_imports():
    print("Checking Python dependencies...")
    status = True

    libs = [
        ("cv2", "opencv-python"),
        ("mss", "mss"),
        ("numpy", "numpy"),
        ("ollama", "ollama")
    ]

    for lib_name, package in libs:
        try:
            __import__(lib_name)
            print(f"✅ {lib_name} installed.")
        except ImportError:
            print(f"❌ Missing dependency: {package}")
            status = False
        except Exception as e:
             print(f"⚠️ Error importing {lib_name}: {e}")
             status = False

    # PyAutoGUI checks display on import, so we handle it separately
    try:
        import pyautogui
        print("✅ pyautogui installed.")
    except Exception as e:
        print(f"❌ Error importing pyautogui (Display issue?): {e}")
        status = False

    return status

def check_ollama():
    print("Checking Ollama connection...")
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags") as response:
            if response.status == 200:
                print("✅ Ollama is running.")
                data = json.loads(response.read().decode())
                models = [m['name'] for m in data.get('models', [])]
                print(f"   Available models: {models}")
                if not any('llava' in m for m in models):
                     print("⚠️  Warning: 'llava' model not found. Run 'ollama pull llava'")
                return True
    except Exception as e:
        print(f"❌ Ollama check failed: {e}")
        print("   Run 'curl -fsSL https://ollama.com/install.sh | sh' and 'ollama serve'")
        return False
    return False

def check_tools():
    print("Checking system tools...")
    if shutil.which("xdotool"):
        print("✅ xdotool found (needed for window detection).")
    else:
        print("❌ xdotool not found. Install it: sudo apt install xdotool")
        return False
    return True

def main():
    print("=== AI Agent Environment Check ===\n")
    checks = [
        check_python_imports(),
        check_tools(),
        check_ollama()
    ]

    if all(checks):
        print("\n✅ Environment is ready!")
    else:
        print("\n❌ Setup incomplete. Please fix the errors above.")

if __name__ == "__main__":
    main()
