import socket
import sys
import ssl
import json
import os

# Add the project's root directory to the Python path.
# This ensures that imports like 'from echolink_core...' work correctly
# when running this script directly.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from dotenv import load_dotenv
from echolink_core.plugin_manager import PluginManager

# Load environment variables
load_dotenv()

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
                print(f"Error processing data: {e}")

    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        print("Client disconnected.")
        connection.close()


def main():
    """Sets up the server and listens for connections."""
    
    # Check that the certificate paths were actually loaded from the .env file.
    # This satisfies the type checker and prevents runtime errors.
    if not CERTFILE or not KEYFILE:
        print("Error: CERT_FILE or KEY_FILE not defined in the .env file.")
        print("Please create a .env file from the .env.example template.")
        return # Exit gracefully

    plugin_manager = PluginManager()
    
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    try:
        # Now the type checker knows CERTFILE and KEYFILE are strings, not None.
        context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
        
        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        print(f"Core application server listening on {HOST}:{PORT}")
        print("Press Ctrl+C to shut down.")

        with context.wrap_socket(server_socket, server_side=True) as secure_sock:
            # This inner try/except block specifically handles the shutdown signal
            try:
                while True:
                    client_conn, addr = secure_sock.accept()
                    print(f"Accepted connection from {addr}")
                    handle_client(client_conn, plugin_manager)
            except KeyboardInterrupt:
                print("\nShutdown signal received.")
    
    except FileNotFoundError:
        print(f"Error: Certificate files not found at the paths specified in your .env file.")
        print(f"  - Cert: {CERTFILE}")
        print(f"  - Key:  {KEYFILE}")
    except Exception as e:
        print(f"Server error: {e}")
    finally:
        # This block will now execute after a clean shutdown or an error.
        server_socket.close()
        print("Server shut down gracefully.")


if __name__ == "__main__":
    main()
