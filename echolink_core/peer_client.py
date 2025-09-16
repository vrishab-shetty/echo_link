import socket
import ssl
import json
import os
import threading
import time
import uuid
from dotenv import load_dotenv

try:
    import pyperclip
    pyperclip.paste() # Check if a clipboard mechanism is available
except (ImportError, pyperclip.PyperclipException):
    pyperclip = None

# Load environment variables
load_dotenv()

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
        print(f"File Transfer: Starting upload for '{os.path.basename(filepath)}' to port {port}...")
        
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
        
        print(f"File Transfer: Successfully uploaded '{os.path.basename(filepath)}'.")
    except Exception as e:
        print(f"File Transfer: Upload failed for {transfer_id}. Error: {e}")
    finally:
        # Clean up the pending transfer
        if transfer_id in pending_transfers:
            del pending_transfers[transfer_id]

def clipboard_monitor(ssock):
    """Monitors the clipboard for changes and sends updates to the server."""
    if not pyperclip:
        print("Clipboard monitoring disabled: No copy/paste mechanism found.")
        return

    print("Starting clipboard monitor...")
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
            print("Connection lost. Clipboard monitor stopping.")
            break
        except Exception:
            break

def listen_for_server_messages(ssock):
    """Listens for and processes incoming messages from the server."""
    print("Starting server message listener...")
    buffer = ""
    while True:
        try:
            data = ssock.recv(4096)
            if not data:
                print("Connection closed by server. Listener stopping.")
                break
            
            buffer += data.decode('utf-8')
            while '\n' in buffer:
                message_str, buffer = buffer.split('\n', 1)
                packet = json.loads(message_str)
                
                # Check if this is a response to a file transfer request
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
                        print(f"Received ready signal for unknown transfer: {transfer_id}")
                else:
                    # For now, just print other messages
                    print(f"\nServer response: {packet}")

        except (ConnectionResetError, ssl.SSLError, json.JSONDecodeError):
            print("Connection lost. Message listener stopping.")
            break

def main():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(CERTFILE)
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            with context.wrap_socket(sock, server_hostname=SERVER_HOSTNAME) as ssock:
                ssock.connect((HOST, PORT))
                print(f"Securely connected to {HOST}:{PORT}")
                
                monitor_thread = threading.Thread(target=clipboard_monitor, args=(ssock,), daemon=True)
                monitor_thread.start()
                
                listener_thread = threading.Thread(target=listen_for_server_messages, args=(ssock,), daemon=True)
                listener_thread.start()

                print("Ready. Type 'exit' to close, or 'sendfile /path/to/file.txt' to send a file.")
                while True:
                    user_input = input("You: ")
                    if user_input.lower() == 'exit':
                        break
                    
                    if user_input.lower().startswith("sendfile "):
                        filepath = user_input[9:].strip()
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
                            print(f"Requested to send '{filename}'...")
                        else:
                            print(f"Error: File not found at '{filepath}'")
                    else:
                        # Default to sending a chat message
                        message = {"type": "chat.message", "payload": {"text": user_input}}
                        ssock.sendall((json.dumps(message) + '\n').encode('utf-8'))

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        print("Client shutting down.")

if __name__ == "__main__":
    main()    
