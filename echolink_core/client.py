import socket

# The server's hostname or IP address.
HOST = '127.0.0.1' 
PORT = 65432  # The same port as the server.

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    try:
        s.connect((HOST, PORT))
        print(f"Connected to server at {HOST}:{PORT}")
        print("Type 'exit' to close the connection.")
        
        while True:
            message = input("You: ")
            
            # If the user types 'exit', break the loop to close the connection.
            if message.lower() == 'exit':
                break
            
            s.sendall(message.encode('utf-8'))
            data = s.recv(1024)
            print(f"Server: {data.decode('utf-8')}")
            
    except ConnectionRefusedError:
        print("Connection failed. Is the server running?")
    except Exception as e:
        print(f"An error occurred: {e}")

# The 'with' block automatically closes the socket here.
print("Connection closed.")
