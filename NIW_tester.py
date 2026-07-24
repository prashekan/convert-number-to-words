import os
import json
import urllib.request
import sys

# Define base repository location where missing language assets are hosted
REPO_URL = "https://githubusercontent.com"

REQUIRED_KEYS = ["language_name", "zero", "digits", "compounds", "qualifiers", "errors"]
REQUIRED_ERRORS = ["invalid_integer", "exceeds_limit"]

def get_paths():
    """Calculates environment paths dynamically based on current script location."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    lang_dir = os.path.join(base_dir, "niw_languages")
    return base_dir, lang_dir

def list_installed_languages(lang_dir):
    """Scans directory and extracts active valid language JSON profiles."""
    if not os.path.exists(lang_dir):
        return []
    
    installed = []
    for file in os.listdir(lang_dir):
        if file.endswith(".json"):
            installed.append(file[:-5])  # Strip out '.json' suffix mapping
    return sorted(installed)

def validate_json_file(file_path):
    """Thoroughly checks a language JSON file for structural integrity."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Verify root schema keys
        for key in REQUIRED_KEYS:
            if key not in data:
                return False, f"Missing core key: '{key}'"
                
        # Validate critical internal structural bounds
        if len(data["digits"]) < 10:
            return False, "The 'digits' array must contain exactly 10 string values (index 0 to 9)."
            
        # Verify sub-error key maps
        for err_key in REQUIRED_ERRORS:
            if err_key not in data["errors"]:
                return False, f"Missing translation error key: 'errors.{err_key}'"
                
        return True, f"Success ({data['language_name']})"
    except json.JSONDecodeError:
        return False, "Invalid JSON structure. File contains syntax formatting errors."
    except Exception as e:
        return False, f"Read failure: {str(e)}"

def download_language(lang_name, lang_dir):
    """Attempts to pull a requested localization file down from the online repository safely."""
    target_file = f"{lang_name.strip().lower()}.json"
    download_url = f"{REPO_URL}{target_file}"
    destination_path = os.path.join(lang_dir, target_file)
    
    print(f"\nAttempting download from: {download_url}")
    try:
        # Enforce administrative environment sanity checkpoint boundaries
        if not os.path.exists(lang_dir):
            os.makedirs(lang_dir, exist_ok=True)
            
        # Execute download via stream pipes
        with urllib.request.urlopen(download_url, timeout=10) as response:
            with open(destination_path, "wb") as f:
                f.write(response.read())
        print(f"✔️ Successfully downloaded and saved '{target_file}' globally!")
        return True
    except urllib.error.HTTPError as e:
        if e.code == 404:
            print(f"❌ Error: Script '{lang_name}' does not exist inside remote repository directory.")
        else:
            print(f"❌ Network Error: Server returned HTTP Code {e.code}")
    except Exception as e:
        print(f"❌ System Write Exception: {str(e)}")
        print("Tip: Make sure you ran this command window using 'Run as Administrator' privileges.")
    return False

def run_diagnostics():
    """Executes structural system environment audit scans."""
    base_dir, lang_dir = get_paths()
    print("=" * 60)
    print("      ANCIENT INDIAN NUMBER SYSTEM UTILITY & DIAGNOSTICS      ")
    print("=" * 60)
    print(f"Core Directory: {base_dir}")
    print(f"Language Directory: {lang_dir}\n")
    
    # Check core processing module dependencies
    core_script = os.path.join(base_dir, "NIW_functions.py")
    if os.path.exists(core_script):
        print("✔️ Core Processor: 'NIW_functions.py' detected successfully.")
    else:
        print("❌ Core Processor Missing: Make sure 'NIW_functions.py' sits inside this exact path folder context.")
        
    # Check language subdirectory layout folder state bounds
    if not os.path.exists(lang_dir):
        print("⚠️ Warning: Subfolder 'niw_languages' does not exist yet. Creating path profile...")
        try:
            os.makedirs(lang_dir, exist_ok=True)
        except Exception as e:
            print(f"❌ Failed to build path folder automatically: {str(e)}")
            return
            
    languages = list_installed_languages(lang_dir)
    print(f"Installed Languages Found: {len(languages)}")
    
    # Loop audit validations checking files
    for lang in languages:
        path = os.path.join(lang_dir, f"{lang}.json")
        is_valid, msg = validate_json_file(path)
        status_icon = "✔️" if is_valid else "❌"
        print(f"  {status_icon} [{lang}]: {msg}")
        
    print("-" * 60)

if __name__ == "__main__":
    base_dir, lang_dir = get_paths()
    
    # Run full folder diagnostics map profile layout if invoked with no terminal arguments
    if len(sys.argv) < 2:
        run_diagnostics()
        print("To verify or fetch specific targets via terminal, run:")
        print("  python NIW_tester.py check <language_name>")
        sys.exit(0)
        
    action = sys.argv[1].strip().lower()
    
    if action == "check" and len(sys.argv) >= 3:
        target_lang = sys.argv[2].strip().lower()
        installed = list_installed_languages(lang_dir)
        
        if target_lang in installed:
            print(f"Language '{target_lang}' is already installed locally.")
            path = os.path.join(lang_dir, f"{target_lang}.json")
            is_valid, msg = validate_json_file(path)
            print(f"Status validation flag check result -> {msg}")
        else:
            print(f"⚠️ Language script '{target_lang}' NOT found inside local system folders.")
            choice = input(f"Would you like to try downloading it from the online repository? (y/n): ").strip().lower()
            if choice == 'y':
                download_language(target_lang, lang_dir)
    else:
        print("Unknown parameters entered. Standard use cases command syntax strings look like:")
        print("  python NIW_tester.py check hindi")