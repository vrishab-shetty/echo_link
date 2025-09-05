# echolink_core/secure_client.py
import socket
import ssl

# Use 'localhost' to match the certificate's common name for proper validation
HOST = 'localhost' 
PORT = 65432
CERTFILE = 'scripts/cert.pem' # The server's public certificate

# Create an SSL context for the client
# PROTOCOL_TLS_CLIENT is a modern, secure setting.
context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)

# Load the server's certificate to use for validation. This tells the
# client to trust this specific self-signed certificate.
context.load_verify_locations(CERTFILE)

# Create a standard TCP socket
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
    # Wrap the socket with the SSL context before connecting.
    # server_hostname must match the common name in the server's certificate.
    with context.wrap_socket(sock, server_hostname=HOST) as ssock:
        try:
            ssock.connect((HOST, PORT))
            print(f"Securely connected to server at {HOST}:{PORT}")
            print("Type 'exit' to close the connection.")
            
            while True:
                message = input("You: ")
                if message.lower() == 'exit':
                    break
                ssock.sendall(message.encode('utf-8'))
                data = ssock.recv(1024)
                print(f"Server: {data.decode('utf-8')}")
                
        except ssl.SSLCertVerificationError:
            print("Certificate verification failed. The server's certificate is not trusted.")
        except ConnectionRefusedError:
            print("Connection failed. Is the server running?")

print("Connection closed.")
