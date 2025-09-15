import socket
import json
import datetime
import threading
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    config = open('config.json', 'r').read()
except FileNotFoundError:
    print("Configuration file not found. Using default settings.")
    config = {
        "host": {
            "ip": "127.0.0.1",
            "port": 8080
        },
        "root_directory": "web",
        "404_page": "404/index.html",
        "log_file": "server.log"
    }
config = json.loads(config)
logFile = open(config['log_file'], 'a')
s.bind((config['host']['ip'], int(config['host']['port'])))
s.listen()
print("Server started on {}:{}".format(config['host']['ip'], config['host']['port']))
logFile.write("[{}] Server started on {}:{}\n".format(datetime.datetime.now(),config['host']['ip'], config['host']['port']))
logFile.flush()
while True:
    conn, addr = s.accept()
    if conn:
        print("Request from ", addr)
        request = conn.recv(1024).decode()
        method = ""
        for line in request.split("\n"):
            if line.startswith("GET"):
                method = line
        time = datetime.datetime.now()
        logFile.write(f"[{time}] Request from {addr} {method}\n")
        for line in request.split("\n"):
            if line.startswith("GET"):
                path = line.split(" ")[1]
                if path == "/":
                    path = "/index.html"
                try:
                    FILE = open(config['root_directory'] + path, 'r')
                except FileNotFoundError:
                    FILE = open(config['404_page'], 'r')
                    content = FILE.read()
                    response = "HTTP/1.1 404 Not Found\r\nContent-Length: {}\r\n\r\n".format(len(content)) + content
                    conn.send(response.encode())
                    logFile.write(f"[{time}] 404 Not Found {path}\n")
                    logFile.flush()
                    FILE.close()
                    conn.close()
                    continue
                content = FILE.read()
                response = "HTTP/1.1 200 OK\r\nContent-Length: {}\r\n\r\n".format(len(content)) + content
                conn.send(response.encode())
                logFile.write(f"[{time}] 200 OK {path}\n")
                logFile.flush()
                FILE.close()
        conn.close()