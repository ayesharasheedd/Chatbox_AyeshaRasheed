import socket
import json
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import serialization, hashes

HOST = '127.0.0.1'
PORT = 5000

# Load Bob's private key
with open("bob_private.pem", "rb") as f:
    bob_private_key = serialization.load_pem_private_key(f.read(), password=None)

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect((HOST, PORT))
client.recv(1024)  # Receive USERNAME? prompt
client.send(b"bob")  # Send username

# Receive encrypted AES session key from Alice
encrypted_session_key = client.recv(4096)
session_key = bob_private_key.decrypt(
    encrypted_session_key,
    padding.OAEP(
        mgf=padding.MGF1(algorithm=hashes.SHA256()),
        algorithm=hashes.SHA256(),
        label=None
    )
)
print("🔐 AES session key received and decrypted.")

messages = []

def decrypt_message(ciphertext):
    iv = ciphertext[:16]
    ct = ciphertext[16:]
    cipher = Cipher(algorithms.AES(session_key), modes.CFB(iv))
    decryptor = cipher.decryptor()
    return (decryptor.update(ct) + decryptor.finalize()).decode()

while True:
    data = client.recv(4096)
    if not data:
        break
    print(f"[Encrypted]: {data.hex()}")
    plaintext = decrypt_message(data)
    print(f"[Decrypted]: {plaintext}")

    # Log messages
    messages.append({
        "ciphertext": data.hex(),
        "plaintext": plaintext
    })
    with open("bob_messages.json", "w") as f:
        json.dump(messages, f, indent=4)
