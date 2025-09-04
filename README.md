# EchoLink Project

This project is an educational tool to learn how to build a KDE Connect-like application from scratch. Each feature is developed on a separate Git branch.

---

## Current Branch: feature/02-udp-discovery

This branch implements an automatic device discovery mechanism using **UDP multicast** and **unique process IDs**.

### What is UDP Multicast?

While a **broadcast** is like shouting with a megaphone to everyone on a network, a **multicast** is more like sending a message to a private group chat. Devices must explicitly "join" a multicast group to receive messages sent to it. This is more efficient and secure, which is why firewalls are much less likely to block it.

### Why Use a Unique ID?

To allow multiple instances of the application to run on a single machine for testing, each process generates a **UUID (Universally Unique Identifier)** at startup. When a message is received, the process checks the message's ID against its own. If they match, the message is ignored. This prevents a process from "discovering" itself.

### How to Run This Feature

To test the discovery script, you need to run it in at least two different terminals.

1.  **Open two terminal windows.**
2.  **In each terminal**, make sure your virtual environment is active and run the script:
    ```bash
    python echolink_core/discovery.py
    ```
3.  After a few seconds, each terminal should discover and print the name and ID of the process in the other terminal. You can stop the script with `Ctrl + C`.
