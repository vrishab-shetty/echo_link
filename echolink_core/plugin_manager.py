# echolink_core/plugin_manager.py
import os
import importlib

class PluginManager:
    """Manages loading and routing packets to plugins."""

    def __init__(self, plugin_folder="echolink_core/plugins"):
        self.plugin_folder = plugin_folder
        # A dictionary to map a message type to the plugin that handles it
        self.type_handlers = {}
        self.load_plugins()

    def load_plugins(self):
        """Dynamically finds and loads plugins from the plugin folder."""
        print("Loading plugins...")
        # Ensure the plugin folder exists
        if not os.path.exists(self.plugin_folder):
            print(f"Plugin folder '{self.plugin_folder}' not found.")
            return

        for filename in os.listdir(self.plugin_folder):
            if filename.endswith("_plugin.py"):
                module_name = filename[:-3]
                # Convert path to Python's dot notation for importing
                module_path = f"{self.plugin_folder.replace('/', '.')}.{module_name}"
                
                try:
                    # Dynamically import the module
                    module = importlib.import_module(module_path)
                    print(f"  - Loaded plugin: {module_name}")
                    
                    # Register the plugin's handlers
                    supported_types = module.get_supported_types()
                    for msg_type in supported_types:
                        self.type_handlers[msg_type] = module.handle_packet
                        print(f"    - Registered handler for type: '{msg_type}'")

                except Exception as e:
                    print(f"Failed to load plugin {module_name}: {e}")

    def route_packet(self, packet, client_connection):
        """Routes a packet to the appropriate plugin based on its type."""
        msg_type = packet.get("type")
        
        # Find the handler for this message type
        handler = self.type_handlers.get(msg_type)
        
        if handler:
            # Call the handler function from the correct plugin
            handler(packet, client_connection)
        else:
            print(f"No handler found for message type: '{msg_type}'")
            client_connection.sendall(b'Unknown message type.')
