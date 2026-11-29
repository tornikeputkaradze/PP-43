import socket
import sys
import threading
import time

sys.stdout.reconfigure(encoding="utf-8")

HOST = "127.0.0.1"
ECHO_PORT = 5060
CALC_PORT = 5061


def echo_server():
    print("სერვერი ელოდება კლიენტს...")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, ECHO_PORT))
        server.listen()
        conn, addr = server.accept()
        with conn:
            text = conn.recv(1024).decode("utf-8")
            print(f"მივიღეთ: {text}")
            conn.sendall(text.upper().encode("utf-8"))
    print("სერვერი დასრულდა")


def echo_client():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((HOST, ECHO_PORT))
        client.sendall("hello socket".encode("utf-8"))
        print(f"პასუხი: {client.recv(1024).decode('utf-8')}")


def calculate(command):
    parts = command.split()
    if len(parts) != 3:
        return "შეცდომა: ფორმატია: ბრძანება რიცხვი რიცხვი"

    operation, first, second = parts
    try:
        a = float(first)
        b = float(second)
    except ValueError:
        return "შეცდომა: არგუმენტები რიცხვები უნდა იყოს"

    if operation == "add":
        result = a + b
    elif operation == "sub":
        result = a - b
    elif operation == "mul":
        result = a * b
    elif operation == "div":
        if b == 0:
            return "შეცდომა: ნულზე გაყოფა"
        result = a / b
    else:
        return f"შეცდომა: უცნობი ბრძანება {operation}"

    return f"{result:g}"


def calc_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.bind((HOST, CALC_PORT))
        server.listen()
        print(f"კალკულატორი გაშვებულია {HOST}:{CALC_PORT}-ზე. ვუცდით კლიენტს...")
        conn, addr = server.accept()
        with conn:
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                command = data.decode("utf-8")
                if command == "quit":
                    conn.sendall("ნახვამდის".encode("utf-8"))
                    break
                conn.sendall(calculate(command).encode("utf-8"))
    print("სერვერი დასრულდა")


def calc_client():
    commands = ("add 3 4", "mul 2.5 4", "div 1 0", "pow 2 3", "add 1", "add a b", "quit")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
        client.connect((HOST, CALC_PORT))
        for command in commands:
            client.sendall(command.encode("utf-8"))
            print(f"{command} → {client.recv(1024).decode('utf-8')}")


def run_both(server, client):
    thread = threading.Thread(target=server)
    thread.start()
    time.sleep(0.5)
    client()
    thread.join()


run_both(echo_server, echo_client)
print()
run_both(calc_server, calc_client)
