# echolink_core/protocol_server.py
import socket
import ssl
import json # Import the json library

HOST = '0.0.0.0'
PORT = 65432
CERTFILE = 'scripts/cert.pem'
KEYFILE = 'scripts/key.pem'

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(1)

print(f"Protocol server listening on {HOST}:{PORT}")

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
secure_server_socket = context.wrap_socket(server_socket, server_side=True)

conn, addr = secure_server_socket.accept()
with conn:
    print(f"Securely connected by {addr}")
    while True:
        data = conn.recv(1024)
        if not data:
            break
        
        # 1. Decode the bytes to a string and parse the JSON
        message = json.loads(data.decode('utf-8'))
        
        # 2. Check the message type and process the payload
        if message.get("type") == "chat.message":
            received_text = message.get("payload", {}).get("text")
            print(f"Client sent chat message: '{received_text}'")
            # Send a simple string confirmation back
            conn.sendall(b'Message received and understood')
        else:
            print(f"Received unknown message type: {message.get('type')}")
            conn.sendall(b'Unknown message type')

print("Connection closed.")
