import socket
import ssl
import json
import os
import sys
import threading
import time
import uuid
import logging
from dotenv import load_dotenv

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.logging_config import setup_logging

try:
    import pyperclip
    pyperclip.paste() # Check if a clipboard mechanism is available
except (ImportError, pyperclip.PyperclipException):
    pyperclip = None

# Load environment variables
load_dotenv()

# Setup logging
setup_logging()

# --- Configuration ---
HOST = os.getenv("HOST_IP")
PORT = int(os.getenv("HOST_PORT", 65432))
CERTFILE = os.getenv("CERT_FILE")
SERVER_HOSTNAME = os.getenv("SERVER_HOSTNAME")

# A dictionary to track outgoing file transfers
# Key: transfer_id, Value: local file path
pending_transfers = {}

def _send_file_thread(filepath, host, port, transfer_id):
    """This function runs in a new thread to upload a file to the temporary port."""
    try:
        logging.info(f"File Transfer: Starting upload for '{os.path.basename(filepath)}' to port {port}...")
        
        # Create a new, separate, secure connection for the file data
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_verify_locations(CERTFILE)
        
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as data_sock:
            with context.wrap_socket(data_sock, server_hostname=SERVER_HOSTNAME) as secure_data_sock:
                secure_data_sock.connect((host, port))
                
                # Open the file in binary read mode and send it in chunks
                with open(filepath, 'rb') as f:
                    while True:
                        chunk = f.read(4096)
                        if not chunk:
                            break # End of file
                        secure_data_sock.sendall(chunk)
        
        logging.info(f"File Transfer: Successfully uploaded '{os.path.basename(filepath)}'.")
    except Exception as e:
        logging.error(f"File Transfer: Upload failed for {transfer_id}. Error: {e}")
    finally:
        # Clean up the pending transfer
        if transfer_id in pending_transfers:
            del pending_transfers[transfer_id]

def clipboard_monitor(ssock):
    """Monitors the clipboard for changes and sends updates to the server."""
    if not pyperclip:
        logging.warning("Clipboard monitoring disabled: No copy/paste mechanism found.")
        return

    logging.info("Starting clipboard monitor...")
    recent_clip = pyperclip.paste()
    while True:
        try:
            current_clip = pyperclip.paste()
            if current_clip and current_clip != recent_clip:
                recent_clip = current_clip
                message = {"type": "clipboard.update", "payload": {"content": current_clip}}
                ssock.sendall((json.dumps(message) + '\n').encode('utf-8'))
            time.sleep(1)
        except (BrokenPipeError, ssl.SSLError):
            logging.warning("Connection lost. Clipboard monitor stopping.")
            break
        except Exception:
            break

def listen_for_server_messages(ssock):
    """Listens for and processes incoming messages from the server."""
    logging.info("Starting server message listener...")
    while True:
        try:
            data = ssock.recv(1024)
            if not data:
                logging.warning("Connection closed by server. Listener stopping.")
                break

            message = data.decode('utf-8')

            # Check if this looks like JSON (for file transfer responses)
            if message.strip().startswith('{'):
                try:
                    packet = json.loads(message.strip())
                    # Handle file transfer response
                    if packet.get("type") == "file.transfer.ready":
                        payload = packet.get("payload", {})
                        transfer_id = payload.get("transfer_id")
                        port = payload.get("port")

                        if transfer_id in pending_transfers:
                            filepath = pending_transfers[transfer_id]
                            # Start the upload in a new thread
                            thread = threading.Thread(target=_send_file_thread, args=(filepath, HOST, port, transfer_id), daemon=True)
                            thread.start()
                        else:
                            logging.warning(f"Received ready signal for unknown transfer: {transfer_id}")
                    else:
                        # Display other JSON messages
                        logging.info(f"Server says: {message}")
                except json.JSONDecodeError:
                    # If it looks like JSON but isn't valid, just display it
                    logging.info(f"Server says: {message}")
            else:
                # Plain text response
                logging.info(f"Server says: {message}")

        except ConnectionResetError:
            logging.warning("Connection reset by server. Listener stopping.")
            break
        except ssl.SSLError as e:
            logging.warning(f"SSL error in message listener: {e}. Stopping.")
            break
        except Exception as e:
            logging.error(f"Unexpected error in message listener: {e}. Stopping.")
            break

def handle_user_input(ssock):
    """Handles user input in a loop."""
    logging.info("Ready. Type 'exit' to close, or 'sendfile /path/to/file.txt' to send a file.")
    while True:
        user_input = input("You: ")
        if user_input.lower() == 'exit':
            break
        
        if user_input.lower().startswith("sendfile "):
            filepath = user_input[9:].strip()
            send_file_request(ssock, filepath)
        else:
            send_chat_message(ssock, user_input)

def send_file_request(ssock, filepath):
    """Sends a file transfer request to the server."""
    if os.path.exists(filepath) and os.path.isfile(filepath):
        filesize = os.path.getsize(filepath)
        filename = os.path.basename(filepath)
        transfer_id = str(uuid.uuid4())
        
        pending_transfers[transfer_id] = filepath
        
        request_packet = {
            "type": "file.transfer.request",
            "payload": {
                "filename": filename,
                "filesize": filesize,
                "transfer_id": transfer_id
            }
        }
        ssock.sendall((json.dumps(request_packet) + '\n').encode('utf-8'))
        logging.info(f"Requested to send '{filename}'...")
    else:
        logging.error(f"File not found at '{filepath}'")

def send_chat_message(ssock, message_text):
    """Sends a chat message to the server."""
    message = {"type": "chat.message", "payload": {"text": message_text}}
    ssock.sendall((json.dumps(message) + '\n').encode('utf-8'))
    

def main():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(CERTFILE)
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            with context.wrap_socket(sock, server_hostname=SERVER_HOSTNAME) as ssock:
                ssock.connect((HOST, PORT))
                logging.info(f"Securely connected to {HOST}:{PORT}")
                
                monitor_thread = threading.Thread(target=clipboard_monitor, args=(ssock,), daemon=True)
                monitor_thread.start()
                
                listener_thread = threading.Thread(target=listen_for_server_messages, args=(ssock,), daemon=True)
                listener_thread.start()

                handle_user_input(ssock)

    except Exception as e:
        logging.error(f"An error occurred: {e}")
    finally:
        logging.info("Client shutting down.")

if __name__ == "__main__":
    main()
