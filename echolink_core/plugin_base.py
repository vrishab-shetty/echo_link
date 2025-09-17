# echolink_core/plugin_base.py

class PluginBase:
    """Base class for all plugins."""

    def get_supported_types(self):
        """Returns a list of message types that this plugin can handle."""
        raise NotImplementedError

    def handle_packet(self, packet, client_connection):
        """Handles a packet of a supported type."""
        raise NotImplementedError
