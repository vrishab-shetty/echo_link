# echolink_core/discovery.py
import socket
import struct
import threading
import time
import json
import uuid # Import the UUID library

# --- Configuration ---
MULTICAST_GROUP = '224.1.1.1'
PORT = 65431
TTL = 2

# Generate a unique ID for this specific instance of the script
DEVICE_ID = str(uuid.uuid4())
DEVICE_NAME = socket.gethostname()

def broadcast_presence():
    """Sends a multicast message with a unique ID."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, TTL)
        
        # Include both the hostname and the unique ID in the message
        message = json.dumps({
            "name": DEVICE_NAME, 
            "id": DEVICE_ID,
            "status": "online"
        }).encode('utf-8')
        
        print(f"[{DEVICE_NAME} | {DEVICE_ID[:8]}] Starting multicast presence...")
        while True:
            try:
                sock.sendto(message, (MULTICAST_GROUP, PORT))
                time.sleep(5)
            except KeyboardInterrupt:
                break
        print("Multicast stopped.")

def listen_for_peers():
    """Listens for messages and ignores any with its own unique ID."""
    known_peers = {}
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", PORT))
        
        group = socket.inet_aton(MULTICAST_GROUP)
        mreq = struct.pack('4sL', group, socket.INADDR_ANY)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        
        print("Listening for peers via multicast...")
        while True:
            try:
                data, addr = sock.recvfrom(1024)
                message = json.loads(data.decode('utf-8'))
                
                # THE FIX: Ignore messages that have our own unique ID.
                if message.get('id') != DEVICE_ID:
                    peer_id = message.get('id')
                    # Use the unique ID as the key to track peers
                    if peer_id not in known_peers:
                        known_peers[peer_id] = {'name': message.get('name'), 'addr': addr}
                        print(f"\nDiscovered peer: {message.get('name')} (ID: {peer_id[:8]}) at {addr}")
                        print("Known peers:", [p['name'] for p in known_peers.values()])

            except (KeyboardInterrupt, json.JSONDecodeError):
                break
        print("Listener stopped.")

if __name__ == "__main__":
    print("--- EchoLink Device Discovery (Multicast with Unique ID) ---")
    listener_thread = threading.Thread(target=listen_for_peers, daemon=True)
    listener_thread.start()
    broadcast_presence()
