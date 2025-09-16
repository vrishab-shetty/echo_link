# echolink_core/secure_server.py
import socket
import ssl

HOST = '0.0.0.0'
PORT = 65432
CERTFILE = 'scripts/cert.pem'
KEYFILE = 'scripts/key.pem'

# Create a standard TCP socket
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(1)

print(f"Server listening on {HOST}:{PORT}")

# Create an SSL context. This holds the certificate and other security settings.
# PROTOCOL_TLS_SERVER is a modern, secure setting.
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

# Load our self-signed certificate and private key.
context.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)

# Wrap the server socket with the SSL context. All connections
# accepted through this new socket will be automatically encrypted.
secure_server_socket = context.wrap_socket(server_socket, server_side=True)

# Accept a connection. 'conn' is now a secure (encrypted) socket.
conn, addr = secure_server_socket.accept()
with conn:
    print(f"Securely connected by {addr}")
    while True:
        data = conn.recv(1024)
        if not data:
            break
        print(f"Client: {data.decode('utf-8')}")
        conn.sendall(b'Secure message received')

print("Connection closed.")
