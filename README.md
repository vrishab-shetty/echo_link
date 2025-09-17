# EchoLink: A Local Network Communication Suite

EchoLink is an educational project demonstrating how to build a modular, secure, peer-to-peer desktop application in Python, inspired by KDE Connect.

This project was built progressively, with each major feature developed on its own Git branch to teach a specific concept in software engineering.

---

## Features

* **Secure Communication:** All communication is encrypted using a TLS channel with self-signed certificates.
* **Automatic Device Discovery:** Devices automatically find each other on the local network using UDP multicast.
* **Plugin Architecture:** The core application is a lightweight server that dynamically loads features from a `plugins/` directory.
* **Clipboard Sync:** A multi-threaded client can sync its clipboard with other connected peers.
* **File Transfer:** Send files over a dedicated, temporary TCP socket to avoid blocking the main communication channel.

---

## How to Run

1.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Configure:**
    * Copy `.env.example` to `.env` and `scripts/cert.conf.example` to `scripts/cert.conf`.
    * Edit both files to include your server's IP address.

3.  **Generate Certificate:**
    ```bash
    openssl req -x509 -newkey rsa:2048 -keyout scripts/key.pem -out scripts/cert.pem -days 365 -nodes -config scripts/cert.conf -extensions v3_req
    ```

4.  **Run the Server:**
    ```bash
    python echolink_core/main_app.py
    ```

5.  **Run the Client:**
    ```bash
    python echolink_core/peer_client.py
    ```
