#POSTGRE SQL--------------------------------------------------------------------------------------
import socket
import ssl
import struct

# Your Render database credentials
HOST = "dpg-d9li63u7bikc7393dhp0-a.oregon-postgres.render.com"
PORT = 5432
USER = "posts_fuui_user"
DB = "posts_fuui"
PASS = "D9VjVBMC5qvlIzx2t7rAv1KC4aFfjp0V"


def build_packet(data):
    return struct.pack("!I", len(data) + 4) + data


# 1. Establish clear network socket connection
s = socket.create_connection((HOST, PORT))

# 2. Complete the mandatory PostgreSQL SSL initialization handshake
s.sendall(struct.pack("!I", 8) + struct.pack("!I", 80877103))
response = s.recv(1)

if response == b'S':
    # Server accepts SSL; wrap the socket securely
    ctx = ssl.create_default_context()
    s = ctx.wrap_socket(s, server_hostname=HOST)
elif response != b'N':
    raise Exception("Unexpected connection response from Render server")

# 3. Format and transmit the Startup Message
startup_data = f"user\x00{USER}\x00database\x00{DB}\x00\x00".encode('utf-8')
s.sendall(build_packet(startup_data))

# 4. Handle authentication states
while True:
    msg_type = s.recv(1)
    if not msg_type:
        break

    msg_len = struct.unpack("!I", s.recv(4))[0] - 4
    msg_body = s.recv(msg_len) if msg_len > 0 else b""

    if msg_type == b'R':  # Authentication Request
        auth_type = struct.unpack("!I", msg_body[:4])[0]
        if auth_type == 3:  # Cleartext Password request
            pass_msg = PASS.encode('utf-8') + b"\x00"
            s.sendall(b'p' + build_packet(pass_msg))
    elif msg_type == b'Z':  # Ready For Query (Auth completed successfully!)
        print("Successfully authenticated with Render cloud instance.")
        break
    elif msg_type == b'E':  # Error response
        print(f"Server Error received: {msg_body.decode('utf-8', errors='ignore')}")
        s.close()
        exit(1)

# 5. Read, stream, and execute your structured SQLite dump contents
print("Streaming SQL data commands into your cloud database...")
with open("render_ready.sql", "r", encoding="utf-8") as f:
    sql_script = f.read()

# Package data into a PostgreSQL Query message ('Q')
query_packet = b'Q' + build_packet(sql_script.encode('utf-8') + b'\x00')
s.sendall(query_packet)

# 6. Parse response stream execution logs
while True:
    msg_type = s.recv(1)
    if not msg_type:
        break
    msg_len = struct.unpack("!I", s.recv(4))[0] - 4
    msg_body = s.recv(msg_len) if msg_len > 0 else b""

    if msg_type == b'C':  # Command Complete status
        print(f"Status: {msg_body.decode('utf-8', errors='ignore').strip()}")
    elif msg_type == b'Z':  # Transacted block execution cycle finished
        print("Data processing pipeline completed successfully.")
        break
    elif msg_type == b'E':  # Query Error caught
        print(f"Execution Warning/Error: {msg_body[4:].decode('utf-8', errors='ignore')}")

# 7. Disconnect cleanly
s.sendall(b'X' + struct.pack("!I", 4))
s.close()
print("Migration process finished.")
# -------------------
#
#
# --------------------------------------------------------------------------------