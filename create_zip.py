import os
import zipfile

def make_submission_zip():
    output_filename = "Gihan_Motors_Project_Submission.zip"
    print(f"Packaging project into {output_filename}...")

    # Files and folders to exclude from ZIP
    excluded_dirs = {'__pycache__', '.git', 'venv', '.idea', '.vscode'}
    excluded_extensions = {'.pyc'}

    count = 0
    with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk('.'):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in excluded_dirs]

            for file in files:
                if file == output_filename:
                    continue
                _, ext = os.path.splitext(file)
                if ext in excluded_extensions:
                    continue

                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, '.')
                zipf.write(full_path, rel_path)
                count += 1

    file_size_mb = os.path.getsize(output_filename) / (1024 * 1024)
    print(f"Successfully created {output_filename} containing {count} files ({file_size_mb:.2f} MB).")

if __name__ == '__main__':
    make_submission_zip()

