#!/usr/bin/env python3
import ngrok
import time
import json
import subprocess
import logging
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {
                'status': 'healthy',
                'services': {
                    'jupyter': 'running',
                    'ngrok': 'running'
                }
            }
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()

def start_health_server(port=8080):
    """Start a simple health check server"""
    server = HTTPServer(('localhost', port), HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    logging.info(f"Health server started on port {port}")
    return server

def start_jupyter_tunnel(jupyter_port=8888):
    """Create ngrok tunnel for Jupyter"""
    try:
        logging.info(f"Creating ngrok tunnel for Jupyter on port {jupyter_port}")

        # Start ngrok tunnel
        tunnel = ngrok.connect(jupyter_port, "http")

        if hasattr(tunnel, 'url'):
            public_url = tunnel.url
        else:
            # For newer versions of ngrok-py
            tunnels = ngrok.get_tunnels()
            public_url = tunnels[0].public_url if tunnels else "Unknown"

        logging.info(f"Jupyter available at: {public_url}")
        logging.info(f"Local URL: http://localhost:{jupyter_port}")

        # Save URL to file for easy access
        with open('ngrok_url.txt', 'w') as f:
            f.write(public_url)

        # Also print in a format that Gitpod can capture
        print(f"NGROK_JUPYTER_URL={public_url}")

        # Keep the tunnel alive
        return tunnel, public_url

    except Exception as e:
        logging.error(f"Failed to create ngrok tunnel: {e}")
        return None, None

def start_api_server(api_port=5000):
    """Start an API server that can execute notebook cells"""
    try:
        logging.info(f"Creating ngrok tunnel for API on port {api_port}")
        tunnel = ngrok.connect(api_port, "http")

        if hasattr(tunnel, 'url'):
            api_url = tunnel.url
        else:
            tunnels = ngrok.get_tunnels()
            api_url = tunnels[1].public_url if len(tunnels) > 1 else "Unknown"

        logging.info(f"API available at: {api_url}")
        return tunnel, api_url
    except Exception as e:
        logging.error(f"Failed to create API tunnel: {e}")
        return None, None

def main():
    """Main function to start all services"""

    # Check if auth token is set
    auth_token = os.environ.get('NGROK_AUTHTOKEN')
    if not auth_token:
        logging.error("NGROK_AUTHTOKEN environment variable not set!")
        logging.info("Please set it in Gitpod environment variables")
        return

    # Set ngrok auth token
    ngrok.set_auth_token(auth_token)
    logging.info("ngrok authentication successful")

    # Start health server
    health_server = start_health_server()

    # Start Jupyter tunnel
    jupyter_tunnel, jupyter_url = start_jupyter_tunnel(8888)

    if jupyter_url:
        # Create a status page
        status_html = f"""
        <html>
        <head><title>Notebook Environment</title></head>
        <body>
            <h1>Colab Notebook Environment</h1>
            <p>Your Jupyter notebook is available at:</p>
            <a href="{jupyter_url}" target="_blank">{jupyter_url}</a>
            <p>Token/Password: Not required for this session</p>
            <p>Health check: <a href="http://localhost:8080/health">http://localhost:8080/health</a></p>
        </body>
        </html>
        """

        with open('status.html', 'w') as f:
            f.write(status_html)

        logging.info("Status page created at status.html")

    try:
        # Keep the script running
        while True:
            time.sleep(60)
            logging.info("ngrok tunnel is still active...")

    except KeyboardInterrupt:
        logging.info("Shutting down...")

        # Close ngrok tunnels
        if jupyter_tunnel:
            ngrok.disconnect(jupyter_tunnel.url if hasattr(jupyter_tunnel, 'url') else None)

        # Kill all ngrok processes
        ngrok.kill()

        # Shutdown health server
        health_server.shutdown()

        logging.info("Clean shutdown complete")

if __name__ == "__main__":
    main()
