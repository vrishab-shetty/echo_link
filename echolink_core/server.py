# echolink_core/server.py
import socket
import threading
import logging
import sys
import os

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.logging_config import setup_logging

# Setup logging
setup_logging()

HOST = '0.0.0.0'
PORT = 65432

def handle_client(conn, addr):
    """Handles a single client connection."""
    logging.info(f"Connected by {addr}")
    with conn:
        while True:
            try:
                data = conn.recv(1024)
                if not data:
                    break
                logging.info(f"Client ({addr}): {data.decode('utf-8')}")
                conn.sendall(b'Message received')
            except ConnectionResetError:
                break
    logging.info(f"Connection from {addr} closed.")

def main():
    """Sets up the server and listens for connections."""
    logging.info("Starting server...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        logging.info(f"Server listening on {HOST}:{PORT}")
        
        try:
            while True:
                conn, addr = s.accept()
                client_thread = threading.Thread(target=handle_client, args=(conn, addr))
                client_thread.daemon = True
                client_thread.start()
        except KeyboardInterrupt:
            logging.info("Server shutting down.")

if __name__ == "__main__":
    main()
