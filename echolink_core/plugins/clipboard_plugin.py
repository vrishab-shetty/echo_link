# echolink_core/plugins/clipboard_plugin.py
try:
    import pyperclip
except ImportError:
    pyperclip = None

# --- Globals ---
# This helps prevent an infinite echo loop. We store the last text we set
# so we don't immediately broadcast it back if we're also monitoring.
last_set_clipboard = None

def get_supported_types():
    """Returns the message types this plugin can handle."""
    return ["clipboard.update"]

def handle_packet(packet, client_connection):
    """Handles an incoming clipboard update packet."""
    global last_set_clipboard
    
    if not pyperclip:
        print("Clipboard Plugin: pyperclip library is not installed. Cannot handle clipboard.")
        return

    content = packet.get("payload", {}).get("content")
    if content is not None:
        try:
            # Update the local (server's) clipboard
            pyperclip.copy(content)
            last_set_clipboard = content
            print(f"Clipboard Plugin: Set clipboard to '{content[:30]}...'")
            # We don't need to send a response for clipboard sync
        except Exception as e:
            print(f"Clipboard Plugin: Error setting clipboard - {e}")
