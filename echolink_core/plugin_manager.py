# echolink_core/plugin_manager.py
import json
import os
import importlib
import logging
import inspect
import sys

# Add the project's root directory to the Python path FIRST.
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from echolink_core.logging_config import setup_logging
from echolink_core.plugin_base import PluginBase

# Setup logging
setup_logging()

class PluginManager:
    """Manages loading and routing packets to plugins."""

    def __init__(self, plugin_folder="echolink_core/plugins"):
        self.plugin_folder = plugin_folder
        # A dictionary to map a message type to the plugin that handles it
        self.type_handlers = {}
        self.load_plugins()

    def load_plugins(self):
        """Dynamically finds and loads plugins from the plugin folder."""
        logging.info("Loading plugins...")
        # Ensure the plugin folder exists
        if not os.path.exists(self.plugin_folder):
            logging.error(f"Plugin folder '{self.plugin_folder}' not found.")
            return

        for filename in os.listdir(self.plugin_folder):
            if filename.endswith("_plugin.py"):
                module_name = filename[:-3]
                # Convert path to Python's dot notation for importing
                module_path = f"{self.plugin_folder.replace('/', '.')}.{module_name}"
                
                try:
                    # Dynamically import the module
                    module = importlib.import_module(module_path)
                    
                    # Find the plugin class within the module
                    for name, obj in inspect.getmembers(module):
                        if inspect.isclass(obj) and issubclass(obj, PluginBase) and obj is not PluginBase:
                            plugin_instance = obj()
                            logging.info(f"  - Loaded plugin: {name}")
                            
                            # Register the plugin's handlers
                            supported_types = plugin_instance.get_supported_types()
                            for msg_type in supported_types:
                                self.type_handlers[msg_type] = plugin_instance.handle_packet
                                logging.info(f"    - Registered handler for type: '{msg_type}'")
                            break
                    else:
                        logging.warning(f"No plugin class found in {module_name}")

                except ImportError as e:
                    logging.error(f"Failed to import plugin {module_name}: {e}")
                except Exception as e:
                    logging.error(f"An unexpected error occurred while loading plugin {module_name}: {e}")

    def route_packet(self, packet, client_connection):
        """Routes a packet to the appropriate plugin based on its type."""
        msg_type = packet.get("type")

        # Find the handler for this message type
        handler = self.type_handlers.get(msg_type)

        if handler:
            # Call the handler function from the correct plugin
            handler(packet, client_connection)
        else:
            logging.warning(f"No handler found for message type: '{msg_type}'")
            # Send a JSON error response
            error_response = {
                "type": "error.unknown_message_type",
                "payload": {
                    "message": f"Unknown message type: {msg_type}",
                    "received_type": msg_type
                }
            }
            client_connection.sendall((json.dumps(error_response) + '\n').encode('utf-8'))
