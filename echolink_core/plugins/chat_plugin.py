# echolink_core/plugins/chat_plugin.py

def get_supported_types():
    """Returns the message types this plugin can handle."""
    return ["chat.message"]

def handle_packet(packet, client_connection):
    """
    Handles an incoming packet.
    
    Args:
        packet (dict): The parsed JSON packet.
        client_connection (socket): The client's socket for sending replies.
    """
    # Extract the text from the payload
    received_text = packet.get("payload", {}).get("text")
    print(f"Chat Plugin: Received '{received_text}'")
    
    # Send a confirmation back to the client
    client_connection.sendall(b'Chat message handled by plugin.')
