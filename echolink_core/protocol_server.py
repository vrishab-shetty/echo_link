# echolink_core/protocol_server.py
import socket
import ssl
import json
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
CERTFILE = 'scripts/cert.pem'
KEYFILE = 'scripts/key.pem'

def handle_client(conn, addr):
    """Handles a single client connection."""
    logging.info(f"Securely connected by {addr}")
    with conn:
        buffer = ""
        while True:
            try:
                data = conn.recv(1024)
                if not data:
                    break
                
                buffer += data.decode('utf-8')
                
                while '\n' in buffer:
                    message_str, buffer = buffer.split('\n', 1)
                    message = json.loads(message_str)
                    
                    if message.get("type") == "chat.message":
                        received_text = message.get("payload", {}).get("text")
                        logging.info(f"Client ({addr}) sent chat message: '{received_text}'")
                        conn.sendall(b'Message received and understood')
                    else:
                        logging.warning(f"Received unknown message type: {message.get('type')}")
                        conn.sendall(b'Unknown message type')
            except (ConnectionResetError, json.JSONDecodeError):
                break
    logging.info(f"Connection from {addr} closed.")

def main():
    """Sets up the protocol server and listens for connections."""
    logging.info("Starting protocol server...")
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    try:
        context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
    except FileNotFoundError:
        logging.error(f"Certificate files not found. Cert: {CERTFILE}, Key: {KEYFILE}")
        return

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        logging.info(f"Protocol server listening on {HOST}:{PORT}")

        with context.wrap_socket(server_socket, server_side=True) as secure_sock:
            try:
                while True:
                    conn, addr = secure_sock.accept()
                    client_thread = threading.Thread(target=handle_client, args=(conn, addr))
                    client_thread.daemon = True
                    client_thread.start()
            except KeyboardInterrupt:
                logging.info("Server shutting down.")

if __name__ == "__main__":
    main()
