import os

# --- CONFIGURATION ---
PROJECT_DIR = '.'  # Fixed: Use current directory (where you run the script)
OUTPUT_FILE = 'full_project_code.txt'
VALID_EXTENSIONS = ('.py', '.html', '.js')
IGNORE_LIST = ['settings.py', 'asgi.py', 'wsgi.py', 'manage.py', '__init__.py']
IGNORE_DIRS = ['__pycache__', 'migrations', 'env', 'venv', '.git', 'static', 'templates']  # Added common ignores

def merge_project_files():
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as outfile:
        file_count = 0
        for root, dirs, files in os.walk(PROJECT_DIR):
            # Skip ignored directories
            dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
            
            for file in files:
                if file.endswith(VALID_EXTENSIONS) and file not in IGNORE_LIST:
                    file_path = os.path.join(root, file)
                    rel_path = os.path.relpath(file_path, PROJECT_DIR)  # Cleaner path
                    
                    outfile.write(f"\n\n{'='*80}\n")
                    outfile.write(f" FILE: {rel_path}\n")
                    outfile.write(f"{'='*80}\n\n")
                    
                    try:
                        with open(file_path, 'r', encoding='utf-8') as infile:
                            content = infile.read()
                            if content.strip():  # Only write if file has content
                                outfile.write(content)
                                file_count += 1
                            else:
                                outfile.write("# [Empty file]\n")
                    except Exception as e:
                        outfile.write(f"# Error reading file: {e}\n")
    
    print(f"Success! Merged {file_count} files into {OUTPUT_FILE}")

if __name__ == "__main__":
    merge_project_files()
