import socket
import ssl
import threading
import json
import os
import uuid

# --- Configuration ---
# Load variables directly from environment. We will check them later.
CERTFILE = os.getenv("CERT_FILE")
KEYFILE = os.getenv("KEY_FILE")
DOWNLOAD_DIR = "downloads"

# Ensure the download directory exists
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def _receive_file_thread(client_connection, filename, filesize, transfer_id):
    """This function runs in a new thread to handle a single file reception."""
    
    if not CERTFILE or not KEYFILE:
        print("File Transfer Error: CERT_FILE or KEY_FILE not defined in .env file. Cannot start transfer thread.")
        return # Exit the thread gracefully

    try:
        # 1. Create a new, temporary, secure socket for the file transfer
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener_sock:
            # Bind to a random available port on all interfaces
            listener_sock.bind(('0.0.0.0', 0))
            _, port = listener_sock.getsockname()
            listener_sock.listen(1)
            
            # 2. Send the port number back to the client on the main connection
            ready_packet = {
                "type": "file.transfer.ready",
                "payload": {
                    "port": port,
                    "transfer_id": transfer_id
                }
            }
            client_connection.sendall((json.dumps(ready_packet) + '\n').encode('utf-8'))
            
            print(f"File Transfer: Told client to use port {port} for '{filename}'")
            
            # 3. Accept the new connection from the client on the temporary port
            with context.wrap_socket(listener_sock, server_side=True) as secure_listener:
                file_conn, _ = secure_listener.accept()
                with file_conn:
                    filepath = os.path.join(DOWNLOAD_DIR, os.path.basename(filename))
                    bytes_received = 0
                    print(f"File Transfer: Receiving '{filename}'...")
                    
                    # 4. Receive the file data in chunks
                    with open(filepath, 'wb') as f:
                        while bytes_received < filesize:
                            data = file_conn.recv(4096)
                            if not data:
                                break
                            f.write(data)
                            bytes_received += len(data)
                    
                    print(f"File Transfer: Successfully received '{filename}' ({bytes_received} bytes).")
    except Exception as e:
        print(f"File Transfer Error in thread for {transfer_id}: {e}")


def get_supported_types():
    return ["file.transfer.request"]

def handle_packet(packet, client_connection):
    """Handles an incoming file transfer request packet."""
    payload = packet.get("payload", {})
    filename = payload.get("filename")
    filesize = payload.get("filesize")
    transfer_id = payload.get("transfer_id")
    
    if all([filename, filesize, transfer_id]):
        # Start a new thread to handle the file reception, passing the main connection object
        thread = threading.Thread(
            target=_receive_file_thread, 
            args=(client_connection, filename, filesize, transfer_id),
            daemon=True
        )
        thread.start()
    else:
        print("File Transfer: Invalid file transfer request (missing fields).")
