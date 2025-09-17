# echolink_core/secure_client.py
import socket
import ssl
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

HOST = 'localhost' 
PORT = 65432
CERTFILE = 'scripts/cert.pem'

def main():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(CERTFILE)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        with context.wrap_socket(sock, server_hostname=HOST) as ssock:
            try:
                ssock.connect((HOST, PORT))
                logging.info(f"Securely connected to server at {HOST}:{PORT}")
                logging.info("Type 'exit' to close the connection.")
                
                while True:
                    message = input("You: ")
                    if message.lower() == 'exit':
                        break
                    ssock.sendall(message.encode('utf-8'))
                    data = ssock.recv(1024)
                    logging.info(f"Server: {data.decode('utf-8')}")
                    
            except ssl.SSLCertVerificationError:
                logging.error("Certificate verification failed. The server's certificate is not trusted.")
            except ConnectionRefusedError:
                logging.error("Connection failed. Is the server running?")
            except Exception as e:
                logging.error(f"An unexpected error occurred: {e}")

    logging.info("Connection closed.")

if __name__ == "__main__":
    main()
