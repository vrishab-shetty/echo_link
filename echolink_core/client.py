import socket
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

# The server's hostname or IP address.
HOST = '127.0.0.1' 
PORT = 65432  # The same port as the server.

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        try:
            s.connect((HOST, PORT))
            logging.info(f"Connected to server at {HOST}:{PORT}")
            logging.info("Type 'exit' to close the connection.")
            
            while True:
                message = input("You: ")
                
                if message.lower() == 'exit':
                    break
                
                s.sendall(message.encode('utf-8'))
                data = s.recv(1024)
                logging.info(f"Server: {data.decode('utf-8')}")
                
        except ConnectionRefusedError:
            logging.error("Connection failed. Is the server running?")
        except Exception as e:
            logging.error(f"An error occurred: {e}")

    logging.info("Connection closed.")

if __name__ == "__main__":
    main()
