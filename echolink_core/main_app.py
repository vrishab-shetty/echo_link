# echolink_core/main_app.py
import socket
import ssl
import json
import os
from dotenv import load_dotenv
from plugin_manager import PluginManager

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
            data = connection.recv(4096) # Increased buffer size
            if not data:
                break
            
            try:
                # Assuming messages are separated by newlines
                for message_str in data.decode('utf-8').strip().split('\n'):
                    if not message_str:
                        continue
                    packet = json.loads(message_str)
                    # Route the packet to the correct plugin
                    plugin_manager.route_packet(packet, connection)
            except (json.JSONDecodeError, UnicodeDecodeError) as e:
                print(f"Error processing data: {e}")

    except Exception as e:
        print(f"Connection error: {e}")
    finally:
        print("Client disconnected.")
        connection.close()


def main():

    if not CERTFILE or not KEYFILE:
        print("Error: HOST_IP, CERT_FILE, or SERVER_HOSTNAME not defined in .env file.")
        print("Please create a .env file from the .env.example template.")
        return

    """Sets up the server and listens for connections."""
    plugin_manager = PluginManager()
    
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    

    try:
        context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)

        server_socket.bind((HOST, PORT))
        server_socket.listen(5)
        print(f"Core application server listening on {HOST}:{PORT}")

        with context.wrap_socket(server_socket, server_side=True) as secure_sock:
            while True:
                client_conn, addr = secure_sock.accept()
                print(f"Accepted connection from {addr}")
                # For simplicity, we handle one client at a time.
                # A real app would use threading here for multiple clients.
                handle_client(client_conn, plugin_manager)
    
    except FileNotFoundError:
        print(f"Error: Certificate files not found at the paths specified in your .env file.")
        print(f"  - Cert: {CERTFILE}")
        print(f"  - Key:  {KEYFILE}")
    except Exception as e:
        print(f"Server error: {e}")
    finally:
        server_socket.close()
        print("Server shut down.")


if __name__ == "__main__":
    main()
