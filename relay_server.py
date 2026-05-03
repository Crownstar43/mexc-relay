# relay_server.py
# Deploy this FREE on render.com
# Both sender (VPS) and receiver (your PC) connect OUT to this relay
# Relay just pipes messages between them
#
# Deploy steps:
#   1. Create free account on render.com
#   2. New > Web Service > paste this file
#   3. Runtime: Python, Start command: python relay_server.py
#   4. Get your URL e.g. https://mexc-relay.onrender.com

import socket
import threading
import os

HOST = "0.0.0.0"
PORT = int(os.environ.get("PORT", 9000))

clients = []
clients_lock = threading.Lock()

def handle_client(conn, addr):
    print(f"[Relay] Connected: {addr}")
    with clients_lock:
        clients.append(conn)
    try:
        while True:
            data = conn.recv(1024)
            if not data:
                break
            msg = data.decode().strip()
            print(f"[Relay] Received from {addr}: {msg}")
            # Broadcast to all OTHER clients
            with clients_lock:
                dead = []
                for c in clients:
                    if c is not conn:
                        try:
                            c.sendall((msg + "\n").encode())
                        except:
                            dead.append(c)
                for c in dead:
                    clients.remove(c)
    except:
        pass
    finally:
        print(f"[Relay] Disconnected: {addr}")
        with clients_lock:
            if conn in clients:
                clients.remove(conn)
        conn.close()

def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(10)
    print(f"[Relay] Listening on port {PORT}")
    while True:
        conn, addr = server.accept()
        t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
        t.start()

if __name__ == "__main__":
    main()
