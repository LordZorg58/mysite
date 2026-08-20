import socket
import json
import platform
import time

SERVER = "127.0.0.1"
PORT = 4444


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


def get_info():
    return {
        "hostname": platform.node(),
        "system": platform.system(),
        "release": platform.release(),
        "architecture": platform.machine()
    }


def main():
    while True:
        try:
            print("[*] Connecting...")

            sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            sock.connect((SERVER, PORT))

            print("[+] Connected.")

            while True:
                request = recv_json(sock)

                if request is None:
                    break

                command = request.get("command")

                if command == "ping":
                    response = {
                        "result": "pong"
                    }

                elif command == "status":
                    response = {
                        "result": "online"
                    }

                elif command == "info":
                    response = {
                        "result": get_info()
                    }

                else:
                    response = {
                        "error": "unknown command"
                    }

                send_json(sock, response)

            sock.close()

        except (ConnectionRefusedError, ConnectionResetError, OSError):
            print("[*] Server unavailable.")

        time.sleep(5)


if __name__ == "__main__":
    main()