# EchoLink Project

This project is an educational tool to learn how to build a KDE Connect-like application from scratch. Each feature is developed on a separate Git branch.

---

## Current Branch: `feature/05-plugin-architecture`

This branch refactors the application into a modular **Plugin Architecture**. This is a crucial step for creating an extensible and maintainable application.

### Why a Plugin Architecture?

Instead of having one monolithic server that handles all logic, our application is now split into three distinct parts:
1.  A lean **Core Application** (`main_app.py`) whose only job is to manage network connections.
2.  A **Plugin Manager** that dynamically finds and loads features at startup.
3.  Individual **Plugins** (like `chat_plugin.py`) that contain the actual logic for a specific feature.

This design is like a toolbelt: the core app is the belt, and each plugin is a new tool you can attach. To add a new feature, we just create a new plugin file without ever touching the core server code. 🛠️

### How to Run This Feature

This refactor introduces a new structure and a new main entry point for the server.

#### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 2: Create Your Configuration Files

1.  **Environment File:** Copy the example `.env` file and edit it with your server's LAN IP.
    ```bash
    cp .env.example .env
    ```

2.  **Certificate Config:** Copy the example certificate config and edit it to include the same IP address.
    ```bash
    cp scripts/cert.conf.example scripts/cert.conf
    ```

#### Step 3: Generate the Certificate
```bash
openssl req -x509 -newkey rsa:2048 -keyout scripts/key.pem -out scripts/cert.pem -days 365 -nodes -config scripts/cert.conf -extensions v3_req
```

#### Step 4: Run the Application

1.  **Run the Server:** The new entry point is `main_app.py`.
    ```bash
    python echolink_core/main_app.py
    ```
    You will see the plugin manager load the `chat_plugin`.

2.  **Run the Client:** Use the updated `protocol_client.py` (which now sends a newline character with each message).
    ```bash
    python echolink_core/protocol_client.py
    ```
