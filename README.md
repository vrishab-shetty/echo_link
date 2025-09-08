# EchoLink Project

This project is an educational tool to learn how to build a KDE Connect-like application from scratch. Each feature is developed on a separate Git branch.

---

## Current Branch: `feature/06-clipboard-sync`

This branch implements a **one-way clipboard synchronization** feature, sending clipboard content from a client device to a server device.

### Feature Overview

This module demonstrates a practical use of the plugin architecture and introduces multi-threading on the client-side to handle a background task.

The synchronization works as follows:
1.  **Multi-Threaded Client:** The `peer_client.py` uses a background thread to monitor the clipboard of the machine it's running on. When the clipboard changes, it sends an update to the server.
2.  **Server-Side Plugin:** The `clipboard_plugin.py` runs on the server. When it receives a `clipboard.update` message, it updates the **server's own system clipboard**.

This creates a one-way flow: **Client -> Server**.

### How to Test This Feature

To test this feature, you need two machines that both have a graphical desktop environment (and therefore a clipboard). The easiest way to achieve this on a single computer is by using a **Virtual Machine (VM)**.

#### Step 1: Set Up the Server (Inside a VM)

Because the server's code updates its own clipboard, it needs to run on a machine with a GUI.

1.  **Create a VM:** Use VirtualBox to create a VM with a desktop OS like **Ubuntu Desktop**.
2.  **Install `xclip`:** Inside the VM's terminal, run `sudo apt-get install xclip`. This is required for the `pyperclip` library to work on Linux desktops.
3.  **Configure and Run:**
    * Set up the project inside the VM.
    * Configure its `.env` file to bind to `0.0.0.0` or its LAN IP.
    * Configure `scripts/cert.conf` with the VM's LAN IP and generate the certificate.
    * Run the server: `python echolink_core/main_app.py`.

#### Step 2: Set Up the Client (On Your Main PC)

1.  **Configure `.env`:** On your main machine, edit the `.env` file so `HOST_IP` points to the **VM's LAN IP address**.
2.  **Copy Certificate:** Copy the `cert.pem` file that was generated *inside the VM* to your main machine's `scripts/` folder.
3.  **Run the Client:** In a terminal on your main machine, run `python echolink_core/peer_client.py`.

#### Step 3: Perform the Test

1.  **Copy** some text on your **main PC (Client)**.
2.  Move your mouse into the **Virtual Machine (Server)**.
3.  **Paste** the text into an application like a text editor.

The text from your main PC should appear. This confirms the one-way client-to-server synchronization is working correctly.
