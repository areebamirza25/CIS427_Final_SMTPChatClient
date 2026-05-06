The final programming project for CIS 427 during the Winter 2026 semester.

This project's requirements were creating the scripts for an SMTP server and an SMTP client with a focus on concurrency.
The server connects to clients using multi-threading, receives chat messages from clients, and broadcasts them to all connected clients.
The server also listens for a 'heartbeat' message from each client, and drops clients with two missed heartbeats (aka no heartbeat in over 20 seconds.
The client connects to a server and takes command-line user input for chat messages to be sent to the server, while displaying incoming messages from other clients.
The client also sends a heartbeat message to the server every 10 seconds to signal an active connection.
