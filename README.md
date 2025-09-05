# EchoLink Project

This project is an educational tool to learn how to build a KDE Connect-like application from scratch. Each feature is developed on a separate Git branch.

---

## Current Branch: feature/03-secure-channel

This branch implements a secure, encrypted chat application using **TLS/SSL (Transport Layer Security)**.

### What is TLS?

TLS is the standard technology for keeping an internet connection secure and safeguarding any sensitive data that is being sent between two systems. It's the same technology that powers HTTPS for secure websites. It wraps our simple TCP communication in a layer of encryption, turning it from a "postcard" that anyone can read into a "sealed, tamper-proof envelope." 🔒

To do this, we use a **self-signed certificate**, which acts as a digital ID card that the client and server use to verify each other's identity before starting their conversation.

### How to Run This Feature

1.  **Generate the Certificate:**
    First, you need to generate the self-signed certificate and private key. Run the following command from the project's root directory:
    ```bash
    openssl req -x509 -newkey rsa:2048 -keyout scripts/key.pem -out scripts/cert.pem -days 365 -nodes -subj "/CN=localhost"
    ```

2.  **Start the Secure Server:**
    In your first terminal, make sure your virtual environment is active and run:
    ```bash
    python echolink_core/secure_server.py
    ```

3.  **Start the Secure Client:**
    In a second terminal, activate the virtual environment and run:
    ```bash
    python echolink_core/secure_client.py
    ```
    You can now chat securely. To close the connection, type `exit` in the client terminal.
