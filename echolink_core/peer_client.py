# echolink_core/peer_client.py
import socket
import ssl
import json
import os
import threading
import time
from dotenv import load_dotenv

try:
    import pyperclip
except ImportError:
    pyperclip = None

# Load environment variables
load_dotenv()

# --- Configuration ---
HOST = os.getenv("HOST_IP")
PORT = int(os.getenv("HOST_PORT", 65432))
CERTFILE = os.getenv("CERT_FILE")
SERVER_HOSTNAME = os.getenv("SERVER_HOSTNAME")

def clipboard_monitor(ssock):
    """Monitors the clipboard for changes and sends updates to the server."""
    if not pyperclip:
        print("Clipboard monitoring disabled: pyperclip library not installed.")
        return

    print("Starting clipboard monitor...")
    recent_clip = ""
    while True:
        try:
            current_clip = pyperclip.paste()
            if current_clip and current_clip != recent_clip:
                recent_clip = current_clip
                print(f"Clipboard changed, sending update...")
                
                message = {
                    "type": "clipboard.update",
                    "payload": {"content": current_clip}
                }
                ssock.sendall((json.dumps(message) + '\n').encode('utf-8'))
            time.sleep(1) # Check every second
        except (BrokenPipeError, ssl.SSLError):
            print("Connection lost. Clipboard monitor stopping.")
            break
        except Exception as e:
            print(f"Error in clipboard monitor: {e}")
            break

def listen_for_server_messages(ssock):
    """Listens for any incoming messages from the server."""
    print("Starting server message listener...")
    while True:
        try:
            data = ssock.recv(4096)
            if not data:
                print("Connection closed by server. Listener stopping.")
                break
            # In a real app, you'd process server messages here.
            # For now, we just print them.
            print(f"\nServer response: {data.decode('utf-8')}")
        except (ConnectionResetError, ssl.SSLError):
            print("Connection lost. Message listener stopping.")
            break

def main():
    """Main function to connect and start threads."""
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(CERTFILE)
    
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            with context.wrap_socket(sock, server_hostname=SERVER_HOSTNAME) as ssock:
                ssock.connect((HOST, PORT))
                print(f"Securely connected to {HOST}:{PORT}")
                
                # Start the background threads
                monitor_thread = threading.Thread(target=clipboard_monitor, args=(ssock,), daemon=True)
                monitor_thread.start()
                
                listener_thread = threading.Thread(target=listen_for_server_messages, args=(ssock,), daemon=True)
                listener_thread.start()

                print("Ready to send chat messages. Type 'exit' to close.")
                while True:
                    # Main thread handles user input for chat
                    chat_text = input("You (chat): ")
                    if chat_text.lower() == 'exit':
                        break
                    
                    message = {
                        "type": "chat.message",
                        "payload": {"text": chat_text}
                    }
                    ssock.sendall((json.dumps(message) + '\n').encode('utf-8'))

    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        print("Client shutting down.")

if __name__ == "__main__":
    main()
