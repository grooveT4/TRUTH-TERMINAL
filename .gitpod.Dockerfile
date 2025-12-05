FROM gitpod/workspace-python-3.9

# Install system dependencies
RUN sudo apt-get update && \
    sudo apt-get install -y \
    wget \
    curl \
    git \
    python3-pip \
    python3-dev \
    libssl-dev \
    ca-certificates

# Clean up
RUN sudo apt-get clean && \
    sudo rm -rf /var/lib/apt/lists/*

# Set environment variables
ENV NGROK_AUTHTOKEN=36RAm76Ajg1SIwvA11bCg9vS9CP_6mueNgE91HMfNJcLeanzT
ENV PYTHONPATH=/workspace:$PYTHONPATH

# Install Python packages
RUN pip3 install --upgrade pip && \
    pip3 install \
    jupyter \
    notebook \
    jupyterlab \
    pandas \
    numpy \
    matplotlib \
    seaborn \
    scikit-learn \
    gdown \
    ngrok \
    papermill \
    ipykernel
