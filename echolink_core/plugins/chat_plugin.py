# echolink_core/plugins/chat_plugin.py
import json
import logging
import sys
import os

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.plugin_base import PluginBase

class ChatPlugin(PluginBase):
    """A plugin for handling chat messages."""

    def get_supported_types(self):
        """Returns the message types this plugin can handle."""
        return ["chat.message"]

    def handle_packet(self, packet, client_connection):
        """
        Handles an incoming packet.

        Args:
            packet (dict): The parsed JSON packet.
            client_connection (socket): The client's socket for sending replies.
        """
        # Extract the text from the payload
        received_text = packet.get("payload", {}).get("text")
        logging.info(f"Chat Plugin: Received '{received_text}'")

        # Send a JSON confirmation back to the client
        response = {
            "type": "chat.acknowledgment",
            "payload": {
                "status": "received",
                "message": "Chat message handled by plugin"
            }
        }
        client_connection.sendall((json.dumps(response) + '\n').encode('utf-8'))
