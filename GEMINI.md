# EchoLink: Instructional Context

EchoLink is a modular, secure, peer-to-peer (P2P) desktop communication suite built in Python. It demonstrates core software engineering concepts like TLS-encrypted communication, UDP multicast discovery, and a dynamic plugin architecture.

## Project Overview

- **Core Technologies:** Python 3, `socket`, `ssl` (TLS 1.3), `threading`, `json`, `multiprocessing`.
- **Key Features:**
    - **Secure Messaging:** All traffic is encrypted using TLS with self-signed certificates.
    - **Automatic Discovery:** Uses UDP multicast (`224.1.1.1:65431`) to find other EchoLink instances on the local network.
    - **Plugin Architecture:** A lightweight core that dynamically loads features (chat, clipboard sync, file transfer) from the `plugins/` directory.
    - **Clipboard Sync:** Synchronizes clipboard content across connected devices using `pyperclip`.
    - **File Transfer:** Uses a dedicated TCP socket for out-of-band file transfers to prevent blocking the main control channel.

## Architecture

### 1. Core Application (`echolink_core/`)
- `main_app.py`: The primary server entry point. It initializes the `PluginManager` and listens for secure TLS connections.
- `peer_client.py`: The client-side logic, handling user input, clipboard monitoring, and server message processing.
- `plugin_manager.py`: Dynamically discovers and loads plugins from `echolink_core/plugins/` that subclass `PluginBase`.
- `discovery.py`: Implements the UDP multicast "heartbeat" and listener for peer discovery.
- `protocol_server.py` / `protocol_client.py`: Define the underlying secure communication wrappers.

### 2. Plugin System
Plugins are located in `echolink_core/plugins/` and must follow these conventions:
- Inherit from `echolink_core.plugin_base.PluginBase`.
- Implement `get_supported_types()` to return a list of message types (e.g., `["clipboard.update"]`).
- Implement `handle_packet(packet, connection)` to process incoming JSON packets.
- Naming convention: `*_plugin.py`.

### 3. Messaging Protocol
EchoLink uses a JSON-over-TCP protocol where each message is a single line ending in a newline (`\n`).
**Standard Packet Structure:**
```json
{
  "type": "plugin.action",
  "payload": {
    "key": "value"
  }
}
```

## Building and Running

### Prerequisites
- Python 3.8+
- OpenSSL (for certificate generation)

### Installation
1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Configuration
1. **Environment:** Copy `.env.example` to `.env` and configure `HOST_IP`, `HOST_PORT`, and certificate paths.
2. **Certificates:**
   - Copy `scripts/cert.conf.example` to `scripts/cert.conf`.
   - Generate self-signed certificates:
     ```bash
     openssl req -x509 -newkey rsa:2048 -keyout scripts/key.pem -out scripts/cert.pem -days 365 -nodes -config scripts/cert.conf -extensions v3_req
     ```

### Execution
- **Start the Server:** `python echolink_core/main_app.py`
- **Start the Client:** `python echolink_core/peer_client.py`
- **Run Discovery (Standalone):** `python echolink_core/discovery.py`

## Development Conventions

- **Imports:** Most scripts include a boilerplate to add the project root to `sys.path`. Always use absolute imports starting from `echolink_core`.
- **Concurrency:** The project relies heavily on `threading`. Be mindful of race conditions, especially when accessing shared state like `known_peers`.
- **Security:** Never send sensitive data over unencrypted channels. Ensure all `socket` objects are wrapped with an `SSLContext`.
- **Logging:** Use the centralized logger via `from echolink_core.logging_config import setup_logging`.
- **Error Handling:** Gracefully handle `ConnectionResetError` and `ssl.SSLError` which are common in network-unstable environments.
