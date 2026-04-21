import socket

target = "hr.prolabr.com"

for port in range(1, 1025):  # first 1024 ports
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    
    if s.connect_ex((target, port)) == 0:
        print(f"Port {port} is OPEN")
    
    s.close()