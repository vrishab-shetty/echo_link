# EchoLink Project

This project is an educational tool to learn how to build a KDE Connect-like application from scratch. Each feature is developed on a separate Git branch.

---

## Current Branch: `feature/06-file-transfer`

This is the final feature module, which implements **file transfer**. It demonstrates a more advanced networking protocol where a second, temporary communication channel is opened to handle large data streams without blocking the main command channel.

### The File Transfer Protocol

To prevent a large file from monopolizing the connection, we use a two-channel approach:

1.  **Request (Main Channel):** The client sends a `file.transfer.request` JSON message on the primary connection. This message contains the filename, size, and a unique transfer ID.
2.  **Preparation (Server):** The server's `file_transfer_plugin` receives the request. It immediately opens a *new, temporary, secure TCP port* just for this file.
3.  **Response (Main Channel):** The server sends a `file.transfer.ready` message back to the client on the primary connection, telling it which temporary port to use for the upload.
4.  **Data Transfer (New Channel):** The client receives the response and starts a new thread. This thread opens a *second, separate, secure connection* to the server on the new port and sends the raw file data.
5.  **Completion:** Once the file is sent, the temporary connection is closed. The main connection remains open for chat and clipboard updates.



### How to Test This Feature

You can easily test this on a single machine.

#### Step 1: Prepare the Environment

1.  **Configuration:** Make sure your `.env` and `scripts/cert.conf` files are correctly configured for your testing environment (e.g., using `127.0.0.1` for local testing).
2.  **Generate Certificate:** If you changed the config, regenerate your certificate with the `openssl` command.
3.  **Create a Test File:** On the machine that will run the client, create a file to send. For example:
    ```bash
    echo "This is a test file for EchoLink." > testfile.txt
    ```

#### Step 2: Run the Server and Client

1.  **Start the Server:** In your first terminal, run the main application.
    ```bash
    python echolink_core/main_app.py
    ```
2.  **Start the Client:** In a second terminal, run the peer client.
    ```bash
    python echolink_core/peer_client.py
    ```

#### Step 3: Send the File

1.  In the client's terminal, type the `sendfile` command followed by the path to your test file.
    ```
    You: sendfile ./testfile.txt
    ```
2.  Observe the logs in both terminals. You will see the request, the port assignment, and the upload/reception progress.

#### Step 4: Verify the Transfer

1.  On the machine running the server, a new directory named **`downloads/`** will be created in your project folder.
2.  Inside this directory, you will find `testfile.txt`. Check its contents to confirm the transfer was successful.
