# echolink_core/client.py
import socket

# The server's hostname or IP address.
# '127.0.0.1' (or 'localhost') means the server is on the same machine.
HOST = '127.0.0.1'
PORT = 65432  # The same port as the server.

# Create a socket object.
with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    try:
        # Connect to the server.
        s.connect((HOST, PORT))
        print(f"Connected to server at {HOST}:{PORT}")
        
        while True:
            # Get input from the user.
            message = input("You: ")
            
            # If the user types 'exit', break the loop.
            if message.lower() == 'exit':
                break
            
            # Send the user's message to the server after encoding it to bytes.
            s.sendall(message.encode('utf-8'))
            
            # Wait for and receive the server's response.
            data = s.recv(1024)
            
            # Print the decoded response.
            print(f"Server: {data.decode('utf-8')}")
            
    except ConnectionRefusedError:
        print("Connection failed. Is the server running?")
    except Exception as e:
        print(f"An error occurred: {e}")

print("Connection closed.")
