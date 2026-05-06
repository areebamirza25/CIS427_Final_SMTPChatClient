import socket
import threading
import time

# List to keep track of active client connections
clients = [] 
# Keep track of heartbeats
heartbeats = {}
# Use lock to prevent issues with multi-threading
client_lock = threading.Lock()


def broadcast(message, sender_socket):
    """Broadcasts message to all clients except the sender [cite: 404]"""
    
    client_lock.acquire()
    
    try:
        for client in clients:
            if client != sender_socket:
                try:
                    client.sendall(message)
                except:
                    client.close()
                    clients.remove(client)
                    if client in heartbeats:
                        del heartbeats[client]
    
    finally:
        client_lock.release()


def handle_client(client_socket):
    """Handles continuous message receiving from a specific client [cite: 403]"""
    
    # Buffer for parsing messages
    buffer = ''
    
    # While client is active
    while True:
        
        try:
            data = client_socket.recv(1024)
            
            if data:
                
                message = data.decode('utf-8')
                print(f"Message received: {message}")
                buffer = message
            
                # Handle heartbeat
                if message == "HEARTBEAT":
                    client_lock.acquire()
                    try:
                        heartbeats[client_socket] = time.time()
                    finally:
                        client_lock.release()
                    continue
            
                # Implement Message Framing: LENGTH|SENDER|MESSAGE [cite: 405]
                while '|' in buffer:
                    try:
                        # Split message based on headers/framing
                        headers = buffer.split('|', 2)
                        if len(headers) < 3:
                            break
                        msg_length, sender, rest = headers
                        length = int(msg_length)
                    
                        if len(rest) < length:
                            break
                    
                        message = rest[:length]
                        buffer = rest[length:]
                    
                        formatted_msg = f"{sender}: {message}".encode('utf-8')
                    
                        # Broadcast message
                        print(f"Broadcasting: {message}")
                        broadcast(formatted_msg, client_socket)
                
                    except:
                        break
            else:
                continue
        
        except:
            break
        
    # When client is no longer active
    client_lock.acquire()
    try:
        if client_socket in clients:
            clients.remove(client_socket)
        if client_socket in heartbeats:
            del heartbeats[client_socket]
    finally:
        client_lock.release()
    
    client_socket.close()


def heartbeat_monitor():
    """Handles heartbeats and closes clients who have missed 2 heartbeats"""

    while True:
        
        # Sleep when no active clients
        if not heartbeats:
            continue
        
        time.sleep(5)
        current_time = time.time()
        client_lock.acquire()
        
        try:
            for client in clients:
                if client not in heartbeats:
                    continue
                
                last_hb = heartbeats.get(client, 0)
                
                # When client has missed 2 heartbeats (no heartbeat sent in 20 seconds)
                if current_time - last_hb > 20:
                    print("\nClient timed out.\n")
                    client.close()
                    clients.remove(client)
                    if client in heartbeats:
                        del heartbeats[client]
        
        finally:
            client_lock.release()


def start_server():
    """Handles server start-up and connecting to new clients"""
    
    # Initialize server
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('localhost', 5555))
    server.listen()
    print("Server is listening on port 5555...")

    # Start thread to monitor heartbeats
    heartbeat_thread = threading.Thread(target=heartbeat_monitor, daemon=True)
    heartbeat_thread.start()
    
    # Check for and accept new clients
    while True:
        client_socket, addr = server.accept()
        client_lock.acquire()
        clients.append(client_socket)
        client_lock.release()
        
        # Start a new thread for each client [cite: 403, 418]
        thread = threading.Thread(target=handle_client, args=(client_socket,))
        thread.start()


if __name__ == "__main__":
    start_server()
