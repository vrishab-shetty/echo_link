# echolink_core/server.py
import socket

# Define the host and port the server will listen on.
# '0.0.0.0' means it will listen on all available network interfaces.
HOST = '0.0.0.0'
PORT = 65432

print("Starting server...")

# Create a new socket object using the AF_INET address family (for IPv4)
# and SOCK_STREAM socket type (for TCP).
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    # Bind the socket to the host and port.
    s.bind((HOST, PORT))
    
    # Enable the server to accept connections.
    # The argument specifies the maximum number of queued connections.
    s.listen(1)
    
    print(f"Server listening on {HOST}:{PORT}")
    
    # Accept a new connection. This is a blocking call, meaning it waits here
    # until a client connects. It returns a new socket object representing
    # the connection and the client's address.
    conn, addr = s.accept()
    
    # Use a with statement to automatically close the connection socket.
    with conn:
        print(f"Connected by {addr}")
        while True:
            # Receive data from the client (up to 1024 bytes).
            # This is also a blocking call.
            data = conn.recv(1024)
            
            # If recv() returns an empty byte string, the client has closed
            # the connection, so we break the loop.
            if not data:
                break
            
            # Decode the received bytes into a string and print it.
            print(f"Client: {data.decode('utf-8')}")
            
            # Send a response back to the client.
            conn.sendall(b'Message received')

print("Connection closed.")
