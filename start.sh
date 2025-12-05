#!/bin/bash

# Start script for Gitpod + ngrok + Jupyter

echo "========================================="
echo "Gitpod Colab Environment"
echo "========================================="

# Check for ngrok token
if [ -z "$NGROK_AUTHTOKEN" ]; then
    echo "ERROR: NGROK_AUTHTOKEN not set!"
    echo "Please set it in Gitpod environment variables"
    exit 1
fi

echo "Setting up environment..."

# Install dependencies
pip3 install -r requirements.txt

# Download Colab notebook if not exists
if [ ! -f "colab_notebook.ipynb" ]; then
    echo "Downloading Colab notebook..."
    gdown 1JzVxXivt1rbqFHFAnnjyyX44W7RrOF0Q -O colab_notebook.ipynb
fi

# Convert notebook
if [ -f "colab_notebook.ipynb" ]; then
    echo "Converting notebook for local execution..."
    python3 convert_colab.py colab_notebook.ipynb local_notebook.ipynb
fi

echo "Starting services..."
echo ""

# Start in parallel
python3 start_ngrok.py &
jupyter notebook --ip=0.0.0.0 --port=8888 --no-browser --allow-root --NotebookApp.token='' &

# Wait for services
sleep 5

echo ""
echo "========================================="
echo "Services are running!"
echo ""
echo "To access your notebook:"
echo "1. Check the ngrok output above for the public URL"
echo "2. Or open the 'Remote Explorer' in VS Code"
echo "3. Or check the 'Ports' tab for forwarded ports"
echo "========================================="

# Keep the script running
wait
