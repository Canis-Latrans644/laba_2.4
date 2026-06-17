import socket
import os

HOST = '127.0.0.1'
PORT = 5000


def upload_file(filepath):

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))

    client.send("UPLOAD".encode())

    filename = os.path.basename(filepath)

    with open(filepath, "rb") as f:
        data = f.read()

    client.send(filename.encode())
    client.send(str(len(data)).encode())
    client.sendall(data)

    result = client.recv(1024).decode()

    print("Результат:", result)

    client.close()


def list_files():

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))

    client.send("LIST".encode())

    files = client.recv(4096).decode()

    print("Файлы на сервере:")
    print(files)

    client.close()


def download_file(filename):

    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((HOST, PORT))

    client.send(f"DOWNLOAD|{filename}".encode())



    size = int(client.recv(1024).decode())

    if size == 0:
        print("Файл не найден")
        return

    client.send("OK".encode())

    data = b''

    while len(data) < size:
        data += client.recv(4096)

    with open(filename, "wb") as f:
        f.write(data)

    print("Файл получен")

    client.close()


while True:

    print("\n1 - Загрузить файл")
    print("2 - Список файлов")
    print("3 - Скачать файл")
    print("0 - Выход")

    choice = input("> ")

    if choice == "1":
        upload_file(input("Путь к файлу: "))

    elif choice == "2":
        list_files()

    elif choice == "3":
        download_file(input("Имя бинарного файла: "))

    elif choice == "0":
        break