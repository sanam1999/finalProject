import socket

def port_scan(data):
    url = data['url']
    open_ports = []
    common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 6379, 8080, 8443, 8888, 27017]

    for port in common_ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((url, port))
            if result == 0:
                open_ports.append({
                    'port': port,
                    'status': 'open',
                    'service': get_service(port)
                })
            sock.close()
        except Exception as e:
            pass

    return {
        'type': 'PortScan',
        'url': url,
        'open_ports': open_ports,
        'total_open': len(open_ports)
    }


def get_service(port):
    services = {
        21:    'FTP',
        22:    'SSH',
        23:    'Telnet',
        25:    'SMTP',
        53:    'DNS',
        80:    'HTTP',
        110:   'POP3',
        143:   'IMAP',
        443:   'HTTPS',
        445:   'SMB',
        3306:  'MySQL',
        3389:  'RDP',
        5432:  'PostgreSQL',
        6379:  'Redis',
        8080:  'HTTP-Alt',
        8443:  'HTTPS-Alt',
        8888:  'HTTP-Alt',
        27017: 'MongoDB',
    }
    return services.get(port, 'Unknown')