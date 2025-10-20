import socket
import threading

HOST = '127.0.0.1'
PORT = 5000

clients = {}

def handle_client(conn, addr, username):
    print(f"✅ {username} connected from {addr}")
    while True:
        try:
            data = conn.recv(4096)
            if not data:
                break

            # Server logs encrypted message
            print(f"[SERVER] Encrypted message from {username}: {data.hex()}")

            # Forward to the other client
            for user, client_conn in clients.items():
                if user != username:
                    client_conn.sendall(data)
        except:
            break
    conn.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(2)
print("🖥 Server running... waiting for connections...")

# Accept two clients: Alice and Bob
for _ in range(2):
    conn, addr = server.accept()
    conn.send(b"USERNAME?")  # Ask client for username
    username = conn.recv(1024).decode()
    clients[username] = conn
    threading.Thread(target=handle_client, args=(conn, addr, username)).start()
