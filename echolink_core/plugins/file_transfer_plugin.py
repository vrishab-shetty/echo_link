import socket
import ssl
import threading
import json
import os
import uuid
import logging
import sys

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.plugin_base import PluginBase

# --- Configuration ---
CERTFILE = os.getenv("CERT_FILE")
KEYFILE = os.getenv("KEY_FILE")
DOWNLOAD_DIR = "downloads"

# Ensure the download directory exists
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

class FileTransferPlugin(PluginBase):
    """A plugin for handling file transfers."""

    def get_supported_types(self):
        return ["file.transfer.request"]

    def handle_packet(self, packet, client_connection):
        """Handles an incoming file transfer request packet."""
        payload = packet.get("payload", {})
        filename = payload.get("filename")
        filesize = payload.get("filesize")
        transfer_id = payload.get("transfer_id")
        
        if all([filename, filesize, transfer_id]):
            # Start a new thread to handle the file reception
            thread = threading.Thread(
                target=self._receive_file_thread, 
                args=(client_connection, filename, filesize, transfer_id),
                daemon=True
            )
            thread.start()
        else:
            logging.warning("File Transfer: Invalid file transfer request (missing fields).")

    def _receive_file_thread(self, client_connection, filename, filesize, transfer_id):
        """This function runs in a new thread to handle a single file reception."""
        
        if not CERTFILE or not KEYFILE:
            logging.error("File Transfer Error: CERT_FILE or KEY_FILE not defined in .env file. Cannot start transfer thread.")
            return

        try:
            # 1. Create a new, temporary, secure socket for the file transfer
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
            
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener_sock:
                listener_sock.bind(('0.0.0.0', 0))
                _, port = listener_sock.getsockname()
                listener_sock.listen(1)
                
                # 2. Send the port number back to the client
                ready_packet = {
                    "type": "file.transfer.ready",
                    "payload": { "port": port, "transfer_id": transfer_id }
                }
                client_connection.sendall((json.dumps(ready_packet) + '\n').encode('utf-8'))
                
                logging.info(f"File Transfer: Told client to use port {port} for '{filename}'")
                
                # 3. Accept the new connection from the client
                with context.wrap_socket(listener_sock, server_side=True) as secure_listener:
                    file_conn, _ = secure_listener.accept()
                    with file_conn:
                        filepath = os.path.join(DOWNLOAD_DIR, os.path.basename(filename))
                        bytes_received = 0
                        logging.info(f"File Transfer: Receiving '{filename}'...")
                        
                        # 4. Receive the file data in chunks
                        with open(filepath, 'wb') as f:
                            while bytes_received < filesize:
                                data = file_conn.recv(4096)
                                if not data:
                                    break
                                f.write(data)
                                bytes_received += len(data)
                        
                        logging.info(f"File Transfer: Successfully received '{filename}' ({bytes_received} bytes).")
        except Exception as e:
            logging.error(f"File Transfer Error in thread for {transfer_id}: {e}")
