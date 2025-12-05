#!/usr/bin/env python3
import papermill as pm
import json
import sys
import os

def run_colab_notebook(notebook_path, output_path=None):
    """Execute a Jupyter notebook programmatically"""

    if output_path is None:
        output_path = notebook_path.replace('.ipynb', '_executed.ipynb')

    try:
        # Execute the notebook
        pm.execute_notebook(
            notebook_path,
            output_path,
            parameters=dict(),
            log_output=True
        )

        print(f"Notebook executed successfully: {output_path}")
        return True

    except Exception as e:
        print(f"Error executing notebook: {e}")

        # Try to execute cell by cell
        try:
            with open(notebook_path, 'r') as f:
                notebook = json.load(f)

            import nbformat
            from nbconvert.preprocessors import ExecutePreprocessor

            ep = ExecutePreprocessor(timeout=600, kernel_name='python3')
            ep.preprocess(notebook, {'metadata': {'path': '.'}})

            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(notebook, f)

            print(f"Notebook executed successfully (fallback method): {output_path}")
            return True

        except Exception as e2:
            print(f"Fallback execution also failed: {e2}")
            return False

if __name__ == "__main__":
    notebook = 'local_notebook.ipynb'

    if os.path.exists(notebook):
        run_colab_notebook(notebook)
    else:
        print(f"Notebook {notebook} not found!")
        print("Downloading from Google Drive...")

        # Try to download
        import subprocess
        subprocess.run(['gdown', '1JzVxXivt1rbqFHFAnnjyyX44W7RrOF0Q', '-O', 'colab_notebook.ipynb'])

        if os.path.exists('colab_notebook.ipynb'):
            # Convert it
            subprocess.run(['python3', 'convert_colab.py', 'colab_notebook.ipynb', 'local_notebook.ipynb'])
            run_colab_notebook('local_notebook.ipynb')
