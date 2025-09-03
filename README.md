# EchoLink Project

This project is an educational tool to learn how to build a KDE Connect-like application from scratch. Each feature is developed on a separate Git branch.

## Current Branch: feature/01-tcp-chat

This branch implements a basic command-line chat application to demonstrate the fundamentals of **TCP sockets**.

### What is TCP?

**TCP (Transmission Control Protocol)** is a core protocol of the internet that provides reliable, ordered, and error-checked delivery of a stream of bytes between applications. Think of it as a dedicated phone call: once the connection is established, you can have a two-way conversation without losing parts of it.

### How to Run This Feature

You need to run the server and the client in two separate terminals.

1.  **Start the Server:**
    In your first terminal, make sure your virtual environment is active and run:
    ```bash
    python echolink_core/server.py
    ```
    The server will start and wait for a client to connect.

2.  **Start the Client:**
    In a second terminal, activate the virtual environment and run:
    ```bash
    python echolink_core/client.py
    ```
    You can now type messages in the client terminal. To close the connection, type `exit`.
