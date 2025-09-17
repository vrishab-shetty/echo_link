# echolink_core/plugins/clipboard_plugin.py
import json
import logging
import sys
import os

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.plugin_base import PluginBase

try:
    import pyperclip
except ImportError:
    pyperclip = None

class ClipboardPlugin(PluginBase):
    """A plugin for handling clipboard updates."""

    def __init__(self):
        # This helps prevent an infinite echo loop. We store the last text we set
        # so we don't immediately broadcast it back if we're also monitoring.
        self.last_set_clipboard = None

    def get_supported_types(self):
        """Returns the message types this plugin can handle."""
        return ["clipboard.update"]

    def handle_packet(self, packet, client_connection):
        """Handles an incoming clipboard update packet."""
        if not pyperclip:
            logging.warning("Clipboard Plugin: pyperclip library is not installed. Cannot handle clipboard.")
            return

        content = packet.get("payload", {}).get("content")
        if content is not None:
            try:
                # Update the local (server's) clipboard
                pyperclip.copy(content)
                self.last_set_clipboard = content
                logging.info(f"Clipboard Plugin: Set clipboard to '{content[:30]}...'")
                # We don't need to send a response for clipboard sync
            except Exception as e:
                logging.error(f"Clipboard Plugin: Error setting clipboard - {e}")
