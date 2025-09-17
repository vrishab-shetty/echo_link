import socket
import ssl
import json
import os
import logging
import sys
from dotenv import load_dotenv

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.logging_config import setup_logging

# Load environment variables
load_dotenv()

# Setup logging
setup_logging()

# --- Configuration ---
HOST = os.getenv("HOST_IP")
PORT = int(os.getenv("HOST_PORT", 65432))
CERTFILE = os.getenv("CERT_FILE")
SERVER_HOSTNAME = os.getenv("SERVER_HOSTNAME")

def main():
    """Sets up and runs the secure client, sending JSON messages."""

    if not all([HOST, CERTFILE, SERVER_HOSTNAME]):
        logging.error("HOST_IP, CERT_FILE, or SERVER_HOSTNAME not defined in .env file.")
        return

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    try:
        context.load_verify_locations(CERTFILE)
    except FileNotFoundError:
        logging.error(f"Certificate file '{CERTFILE}' not found.")
        return

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            with context.wrap_socket(sock, server_hostname=SERVER_HOSTNAME) as ssock:
                ssock.connect((HOST, PORT))
                logging.info(f"Securely connected to server at {HOST}:{PORT}")
                logging.info("Type a message and press Enter to send. Type 'exit' to close.")

                while True:
                    text_message = input("You: ")
                    if text_message.lower() == 'exit':
                        break

                    message = {
                        "type": "chat.message",
                        "payload": {"text": text_message}
                    }
                    
                    full_message = json.dumps(message) + '\n'
                    ssock.sendall(full_message.encode('utf-8'))

                    data = ssock.recv(1024)
                    if data:
                        logging.info(f"Server says: {data.decode('utf-8')}")

    except ssl.SSLCertVerificationError:
        logging.error("Certificate verification failed.")
    except ConnectionRefusedError:
        logging.error("Connection failed. Is the server running?")
    except Exception as e:
        logging.error(f"An unexpected error occurred: {e}")
    finally:
        logging.info("Connection closed.")


if __name__ == "__main__":
    main()
