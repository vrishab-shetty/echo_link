import socket
import sys
import os
import ssl
import json
import threading
import logging

# Add the project's root directory to the Python path FIRST.
# This ensures that imports like 'from echolink_core...' work correctly
# when running this script directly from inside the 'echolink_core' directory.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.logging_config import setup_logging
from dotenv import load_dotenv
from echolink_core.plugin_manager import PluginManager

# Load environment variables
load_dotenv()

# Setup logging
setup_logging()

# --- Configuration ---
HOST = os.getenv("HOST_IP", "0.0.0.0")
PORT = int(os.getenv("HOST_PORT", 65432))
CERTFILE = os.getenv("CERT_FILE")
KEYFILE = os.getenv("KEY_FILE")

def handle_client(connection, plugin_manager):
    """Handles a single client connection in a loop."""
    try:
        while True:
            data = connection.recv(4096)
            if not data:
                break
            
            try:
                # Assuming messages are separated by newlines
                for message_str in data.decode('utf-8').strip().split('\n'):
                    if not message_str:
                        continue
                    packet = json.loads(message_str)
                    plugin_manager.route_packet(packet, connection)
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                logging.error(f"Error processing data: {e}")

    except Exception as e:
        logging.error(f"Connection error: {e}")
    finally:
        logging.info("Client disconnected.")
        connection.close()


def create_ssl_context():
    """Creates and configures the SSL context for the server."""
    if not CERTFILE or not KEYFILE:
        logging.error("CERT_FILE or KEY_FILE not defined in the .env file.")
        sys.exit(1)
    
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    try:
        context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
    except FileNotFoundError:
        logging.error(f"Certificate files not found at the paths specified in your .env file.")
        logging.error(f"  - Cert: {CERTFILE}")
        logging.error(f"  - Key:  {KEYFILE}")
        sys.exit(1)
    return context

def start_server(plugin_manager):
    """Starts the server and listens for connections."""
    context = create_ssl_context()
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        logging.info(f"Core application server listening on {HOST}:{PORT}")
        logging.info("Press Ctrl+C to shut down.")

        with context.wrap_socket(server_socket, server_side=True) as secure_sock:
            accept_connections(secure_sock, plugin_manager)
    
    except Exception as e:
        logging.error(f"Server error: {e}")
    finally:
        server_socket.close()
        logging.info("Server shut down gracefully.")

def accept_connections(secure_sock, plugin_manager):
    """Accepts client connections in a loop."""
    try:
        while True:
            client_conn, addr = secure_sock.accept()
            logging.info(f"Accepted connection from {addr}")
            client_thread = threading.Thread(
                target=handle_client,
                args=(client_conn, plugin_manager)
            )
            client_thread.daemon = True
            client_thread.start()
    except KeyboardInterrupt:
        logging.info("\nShutdown signal received.")

def main():
    """Sets up the server and listens for connections."""
    plugin_manager = PluginManager()
    start_server(plugin_manager)


if __name__ == "__main__":
    main()
