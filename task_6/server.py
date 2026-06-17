import socket
import json
import xml.etree.ElementTree as ET
import os

HOST = '127.0.0.1'
PORT = 5000

KEY = b"secretkey"

STORAGE = "storage"

if not os.path.exists(STORAGE):
    os.mkdir(STORAGE)


def encrypt(data):
    return bytes(data[i] ^ KEY[i % len(KEY)] for i in range(len(data)))


def validate_json(data):
    try:
        json.loads(data.decode())
        return True
    except:
        return False


def validate_xml(data):
    try:
        ET.fromstring(data.decode())
        return True
    except:
        return False


server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

print("Сервер запущен")

while True:
    client, addr = server.accept()

    command,message = client.recv(1024).decode()

    if command == "UPLOAD":

        filename = client.recv(1024).decode()
        size = int(client.recv(1024).decode())

        data = b''

        while len(data) < size:
            data += client.recv(4096)

        valid = False

        if filename.endswith(".json"):
            valid = validate_json(data)

        elif filename.endswith(".xml"):
            valid = validate_xml(data)

        if valid:

            encrypted = encrypt(data)

            bin_name = filename.split('.')[0] + ".bin"

            with open(os.path.join(STORAGE, bin_name), "wb") as f:
                f.write(encrypted)

            client.send("OK".encode())

        else:
            client.send("ERROR".encode())

    elif command == "LIST":

        files = os.listdir(STORAGE)

        client.send("\n".join(files).encode())



if message.startswith("DOWNLOAD|"):

    filename = message.split("|")[1]

    path = os.path.join(STORAGE, filename)

    if os.path.exists(path):

        with open(path, "rb") as f:
            data = f.read()

        client.send(str(len(data)).encode())
        client.recv(1024)

        client.sendall(data)

    else:
        client.send(b"0")

    client.close()

