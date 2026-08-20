import socket
import threading
import json

HOST = "127.0.0.1"
PORT = 4444

clients = {}
lock = threading.Lock()


def send_json(sock, data):
    payload = json.dumps(data).encode()

    sock.sendall(
        len(payload).to_bytes(4, "big") + payload
    )


def recv_json(sock):
    header = sock.recv(4)

    if not header:
        return None

    size = int.from_bytes(header, "big")

    data = b""

    while len(data) < size:
        chunk = sock.recv(size - len(data))

        if not chunk:
            return None

        data += chunk

    return json.loads(data.decode())


def handle_client(sock, address):
    client_id = f"{address[0]}:{address[1]}"

    with lock:
        clients[client_id] = sock

    print(f"[+] Connected: {client_id}")

    try:
        while True:
            response = recv_json(sock)

            if response is None:
                break

            print(f"\n[{client_id}] {response}")

    except OSError:
        pass

    finally:
        with lock:
            clients.pop(client_id, None)

        sock.close()
        print(f"[-] Disconnected: {client_id}")


def command_loop():
    while True:
        command = input("C2> ").strip()

        if command == "clients":
            with lock:
                if not clients:
                    print("No clients.")
                else:
                    for client in clients:
                        print(f"  {client}")

        elif command.startswith("use "):
            client_id = command[4:].strip()

            with lock:
                sock = clients.get(client_id)

            if sock:
                client_shell(sock, client_id)
            else:
                print("Client not found.")

        elif command == "exit":
            break

        else:
            print("Commands: clients, use <client>, exit")


def client_shell(sock, client_id):
    print(f"[*] Selected {client_id}")
    print("Commands: ping, status, info, back")

    while True:
        command = input(f"{client_id}> ").strip()

        if command == "back":
            return

        if command not in {"ping", "status", "info"}:
            print("Allowed: ping, status, info")
            continue

        try:
            send_json(sock, {
                "command": command
            })

        except OSError:
            print("[-] Client disconnected.")
            return


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print(f"[*] C2 lab server listening on {HOST}:{PORT}")

    threading.Thread(
        target=command_loop,
        daemon=True
    ).start()

    while True:
        client, address = server.accept()

        threading.Thread(
            target=handle_client,
            args=(client, address),
            daemon=True
        ).start()


if __name__ == "__main__":
    main()