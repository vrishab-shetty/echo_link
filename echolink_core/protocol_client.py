import socket
import ssl
import json
import os
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

# --- Configuration ---
# Read configuration from environment variables.
# These should be set in your .env file.
HOST = os.getenv("HOST_IP")
PORT = int(os.getenv("HOST_PORT", 65432))
CERTFILE = os.getenv("CERT_FILE")
SERVER_HOSTNAME = os.getenv("SERVER_HOSTNAME")

def main():
    """Sets up and runs the secure client, sending JSON messages."""

    # Ensure all required configuration is present.
    if not all([HOST, CERTFILE, SERVER_HOSTNAME]):
        print("Error: HOST_IP, CERT_FILE, or SERVER_HOSTNAME not defined in .env file.")
        print("Please create a .env file from the .env.example template.")
        return

    # Create a secure context for the client.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.load_verify_locations(CERTFILE)

    try:
        # Create and connect the socket.
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            with context.wrap_socket(sock, server_hostname=SERVER_HOSTNAME) as ssock:
                ssock.connect((HOST, PORT))
                print(f"Securely connected to server at {HOST}:{PORT}")
                print("Type a message and press Enter to send. Type 'exit' to close.")

                while True:
                    text_message = input("You: ")
                    if text_message.lower() == 'exit':
                        break

                    # Create the message packet as a Python dictionary.
                    message = {
                        "type": "chat.message",
                        "payload": {
                            "text": text_message
                        }
                    }

                    # --- CRUCIAL CHANGE ---
                    # Convert the dictionary to a JSON string, add a newline character,
                    # and then encode it to bytes before sending.
                    # The newline acts as a message separator for the server.
                    full_message = json.dumps(message) + '\n'
                    ssock.sendall(full_message.encode('utf-8'))

                    # Wait for a response from the server.
                    data = ssock.recv(1024)
                    if data:
                        print(f"Server says: {data.decode('utf-8')}")

    except ssl.SSLCertVerificationError:
        print("Certificate verification failed. Ensure the server's certificate is valid and trusted.")
    except ConnectionRefusedError:
        print("Connection failed. Is the server running and is the IP in your .env file correct?")
    except FileNotFoundError:
        print(f"Error: Certificate file '{CERTFILE}' not found.")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
    finally:
        print("Connection closed.")


if __name__ == "__main__":
    main()
