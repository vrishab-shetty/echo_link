# echolink_core/protocol_client.py
import socket
import ssl
import json # Import the json library

HOST = 'localhost'
PORT = 65432
CERTFILE = 'scripts/cert.pem'

context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
context.load_verify_locations(CERTFILE)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    with context.wrap_socket(sock, server_hostname=HOST) as ssock:
        try:
            ssock.connect((HOST, PORT))
            print(f"Securely connected to server at {HOST}:{PORT}")
            print("Type 'exit' to close the connection.")
            
            while True:
                text_message = input("You: ")
                if text_message.lower() == 'exit':
                    break
                
                # 1. Create the message as a Python dictionary
                message = {
                    "type": "chat.message",
                    "payload": {
                        "text": text_message
                    }
                }
                
                # 2. Convert the dictionary to a JSON string and encode it to bytes
                ssock.sendall(json.dumps(message).encode('utf-8'))
                
                # Receive and decode the server's response
                data = ssock.recv(1024)
                print(f"Server: {data.decode('utf-8')}")
                
        except ssl.SSLCertVerificationError:
            print("Certificate verification failed.")
        except ConnectionRefusedError:
            print("Connection failed. Is the server running?")

print("Connection closed.")
