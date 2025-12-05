#!/usr/bin/env python3
import json
import sys
import re

def convert_colab_to_local(input_file, output_file):
    """Convert Google Colab notebook to local Jupyter notebook"""

    with open(input_file, 'r') as f:
        notebook = json.load(f)

    modified_cells = []

    for cell in notebook['cells']:
        if cell['cell_type'] == 'code':
            source = cell.get('source', [])
            new_source = []

            for line in source:
                # Convert Colab-specific commands
                if line.strip().startswith('!'):
                    # Convert shell commands to comments with instructions
                    cmd = line.strip()[1:].strip()
                    new_source.append(f"# Colab command: {cmd}\n")
                    new_source.append(f"# To run locally, use: import subprocess\n")
                    new_source.append(f"# subprocess.run('{cmd}', shell=True)\n")
                elif line.strip().startswith('%'):
                    # Convert magic commands
                    new_source.append(f"# Magic command: {line.strip()}\n")
                elif 'drive.mount' in line:
                    # Handle Google Drive mounting
                    new_source.append("# Google Drive mounting removed for local execution\n")
                    new_source.append("# Use gdown to download files instead\n")
                elif 'google.colab' in line:
                    # Remove Colab-specific imports
                    new_source.append("# Colab-specific import removed\n")
                else:
                    new_source.append(line)

            cell['source'] = new_source

        modified_cells.append(cell)

    notebook['cells'] = modified_cells

    # Add a setup cell at the beginning
    setup_cell = {
        'cell_type': 'code',
        'execution_count': None,
        'metadata': {},
        'outputs': [],
        'source': [
            '# Setup cell for local execution\n',
            'import sys\n',
            'import os\n',
            'sys.path.append(os.getcwd())\n',
            'print("Environment ready!")\n'
        ]
    }

    notebook['cells'].insert(0, setup_cell)

    with open(output_file, 'w') as f:
        json.dump(notebook, f, indent=2)

    print(f"Converted {input_file} to {output_file}")
    return True

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python convert_colab.py <input.ipynb> <output.ipynb>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    convert_colab_to_local(input_file, output_file)
