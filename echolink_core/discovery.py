# echolink_core/discovery.py
import socket
import struct
import threading
import time
import json
import uuid # Import the UUID library
import logging
import sys
import os

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.logging_config import setup_logging

# --- Configuration ---
MULTICAST_GROUP = '224.1.1.1'
PORT = 65431
TTL = 2

# Generate a unique ID for this specific instance of the script
DEVICE_ID = str(uuid.uuid4())
DEVICE_NAME = socket.gethostname()

# Setup logging
setup_logging()

def broadcast_presence(stop_event):
    """Sends a multicast message with a unique ID."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, TTL)
        
        # Include both the hostname and the unique ID in the message
        message = json.dumps({
            "name": DEVICE_NAME, 
            "id": DEVICE_ID,
            "status": "online"
        }).encode('utf-8')
        
        logging.info(f"[{DEVICE_NAME} | {DEVICE_ID[:8]}] Starting multicast presence...")
        while not stop_event.is_set():
            sock.sendto(message, (MULTICAST_GROUP, PORT))
            time.sleep(5)
        logging.info("Multicast stopped.")

def manage_peers(known_peers, lock, stop_event):
    """Periodically checks for and removes stale peers."""
    while not stop_event.is_set():
        time.sleep(10)
        with lock:
            stale_peers = []
            for peer_id, peer_info in known_peers.items():
                if time.time() - peer_info['last_seen'] > 15:
                    stale_peers.append(peer_id)
            
            for peer_id in stale_peers:
                logging.info(f"Peer {known_peers[peer_id]['name']} timed out.")
                del known_peers[peer_id]

def listen_for_peers(stop_event):
    """Listens for messages and ignores any with its own unique ID."""
    known_peers = {}
    peers_lock = threading.Lock()

    # Start the peer management thread
    manager_thread = threading.Thread(target=manage_peers, args=(known_peers, peers_lock, stop_event), daemon=True)
    manager_thread.start()

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", PORT))
        
        group = socket.inet_aton(MULTICAST_GROUP)
        mreq = struct.pack('4sL', group, socket.INADDR_ANY)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)
        sock.settimeout(1)
        
        logging.info("Listening for peers via multicast...")
        while not stop_event.is_set():
            try:
                data, addr = sock.recvfrom(1024)
                message = json.loads(data.decode('utf-8'))
                
                # THE FIX: Ignore messages that have our own unique ID.
                if message.get('id') != DEVICE_ID:
                    peer_id = message.get('id')
                    with peers_lock:
                        if peer_id not in known_peers:
                            logging.info(f"\nDiscovered peer: {message.get('name')} (ID: {peer_id[:8]}) at {addr}")
                        known_peers[peer_id] = {
                            'name': message.get('name'),
                            'addr': addr,
                            'last_seen': time.time()
                        }
                        logging.info(f"Known peers: {[p['name'] for p in known_peers.values()]}")
            except socket.timeout:
                continue
            except (json.JSONDecodeError):
                pass
        logging.info("Listener stopped.")

if __name__ == "__main__":
    logging.info("--- EchoLink Device Discovery (Multicast with Unique ID) ---")
    stop_event = threading.Event()
    
    listener_thread = threading.Thread(target=listen_for_peers, args=(stop_event,), daemon=True)
    listener_thread.start()
    
    broadcast_thread = threading.Thread(target=broadcast_presence, args=(stop_event,), daemon=True)
    broadcast_thread.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Shutting down...")
        stop_event.set()
        listener_thread.join()
        broadcast_thread.join()
        logging.info("Shutdown complete.")
