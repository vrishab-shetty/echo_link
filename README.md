# EchoLink Project

This project is an educational tool to learn how to build a KDE Connect-like application from scratch. Each feature is developed on a separate Git branch.

## Current Branch: `feature/04-structured-messaging`

This branch establishes a **structured messaging protocol** using **JSON** to allow for flexible and extensible communication between devices.

### Why a Protocol?

Sending simple text is limiting. To handle different kinds of tasks (like sending notifications, sharing a file, or syncing a clipboard), we need a standardized message format. Using a JSON protocol is like sending a structured document with clear fields, rather than a simple postcard with a single sentence. 📜

This allows the receiving application to reliably understand the sender's intent and act accordingly.

### The EchoLink Protocol

All messages sent by the application will follow this JSON structure:

```json
{
  "type": "a.unique.message.type",
  "payload": {
    "data_key": "some_data_value"
  }
}
```

* **`type`**: A string that uniquely identifies the message's purpose (e.g., `chat.message`).
* **`payload`**: An object containing the data specific to that message type.

### How to Run This Feature

This feature builds on the secure channel from the previous module.

#### Step 1: Install Dependencies

If you haven't already, install the required Python libraries:
```bash
pip install -r requirements.txt
```

#### Step 2: Create Your Configuration Files

1. **Environment File:** Copy the example environment file and edit it with your server's LAN IP.
   ```bash
   cp .env.example .env
   ```
   Now open `.env` and set the `HOST_IP`.

2. **Certificate Config:** Copy the example certificate config and edit it to include the same IP address.
   ```bash
   cp scripts/cert.conf.example scripts/cert.conf
   ```
   Now open `scripts/cert.conf` and set `IP.1`.

#### Step 3: Generate the Certificate

Generate the certificate using your local configuration.
```bash
openssl req -x509 -newkey rsa:2048 -keyout scripts/key.pem -out scripts/cert.pem -days 365 -nodes -subj "/CN=localhost"
```

#### Step 4: Run the Application

1. **On the server machine**, run the protocol-aware server:
   ```bash
   python echolink_core/protocol_server.py
   ```

2. **On the client machine**, run the protocol-aware client:
   ```bash
   python echolink_core/protocol_client.py
   ```
