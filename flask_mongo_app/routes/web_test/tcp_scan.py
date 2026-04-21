import socket
import threading
import struct
from .port_scan import port_scan


def tcp_scan(data):
    url = data['url']

    port_data = port_scan({'url': url})
    open_ports = [p['port'] for p in port_data['open_ports']]

    results = {}
    lock = threading.Lock()

    checks = [
        ('connect', lambda: _check_connect(url, open_ports)),
        ('fin',     lambda: _check_fin(url, open_ports)),
        ('xmas',    lambda: _check_xmas(url, open_ports)),
        ('null',    lambda: _check_null(url, open_ports)),
        ('ack',     lambda: _check_ack(url, open_ports)),
        ('window',  lambda: _check_window(url, open_ports)),
        ('banner',  lambda: _check_banner(url, open_ports)),
    ]

    def run(key, fn):
        result = fn()
        with lock:
            results[key] = result

    threads = [threading.Thread(target=run, args=(k, f)) for k, f in checks]
    for t in threads: t.start()
    for t in threads: t.join()

    return {
        'type':    'TCPScan',
        'url':     url,
        'details': results
    }


def _check_connect(host, ports):
    ports_result = []
    lock = threading.Lock()

    def connect_probe(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            s.connect((host, port))
            s.send(b'\r\n')
            banner = s.recv(256).decode(errors='ignore').strip()
            s.close()
            with lock:
                ports_result.append({'port': port, 'state': 'open', 'banner': banner[:60]})
        except ConnectionRefusedError:
            with lock:
                ports_result.append({'port': port, 'state': 'closed', 'banner': ''})
        except Exception:
            pass

    threads = [threading.Thread(target=connect_probe, args=(p,)) for p in ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {'method': 'CONNECT', 'ports': sorted(ports_result, key=lambda x: x['port'])}


def _check_fin(host, ports):
    ports_result = []
    lock = threading.Lock()

    def fin_probe(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.settimeout(1)
            packet = _build_tcp_packet(host, port, flags=0x01)
            s.sendto(packet, (host, 0))
            resp = s.recv(1024)
            s.close()
            tcp_flags = resp[33] if len(resp) > 33 else 0
            state = 'closed' if (tcp_flags & 0x04) else 'open|filtered'
            with lock:
                ports_result.append({'port': port, 'state': state})
        except PermissionError:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1)
                result = s.connect_ex((host, port))
                s.close()
                with lock:
                    ports_result.append({'port': port, 'state': 'open' if result == 0 else 'closed', 'note': 'fallback'})
            except Exception:
                pass
        except Exception:
            pass

    threads = [threading.Thread(target=fin_probe, args=(p,)) for p in ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {'method': 'FIN', 'ports': sorted(ports_result, key=lambda x: x['port'])}


def _check_xmas(host, ports):
    ports_result = []
    lock = threading.Lock()

    def xmas_probe(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.settimeout(1)
            packet = _build_tcp_packet(host, port, flags=0x29)  # FIN+PSH+URG
            s.sendto(packet, (host, 0))
            resp = s.recv(1024)
            s.close()
            tcp_flags = resp[33] if len(resp) > 33 else 0
            state = 'closed' if (tcp_flags & 0x04) else 'open|filtered'
            with lock:
                ports_result.append({'port': port, 'state': state})
        except PermissionError:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1)
                result = s.connect_ex((host, port))
                s.close()
                with lock:
                    ports_result.append({'port': port, 'state': 'open' if result == 0 else 'closed', 'note': 'fallback'})
            except Exception:
                pass
        except Exception:
            pass

    threads = [threading.Thread(target=xmas_probe, args=(p,)) for p in ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {'method': 'XMAS', 'ports': sorted(ports_result, key=lambda x: x['port'])}


def _check_null(host, ports):
    ports_result = []
    lock = threading.Lock()

    def null_probe(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.settimeout(1)
            packet = _build_tcp_packet(host, port, flags=0x00)
            s.sendto(packet, (host, 0))
            resp = s.recv(1024)
            s.close()
            tcp_flags = resp[33] if len(resp) > 33 else 0
            state = 'closed' if (tcp_flags & 0x04) else 'open|filtered'
            with lock:
                ports_result.append({'port': port, 'state': state})
        except PermissionError:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1)
                result = s.connect_ex((host, port))
                s.close()
                with lock:
                    ports_result.append({'port': port, 'state': 'open' if result == 0 else 'closed', 'note': 'fallback'})
            except Exception:
                pass
        except Exception:
            pass

    threads = [threading.Thread(target=null_probe, args=(p,)) for p in ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {'method': 'NULL', 'ports': sorted(ports_result, key=lambda x: x['port'])}


def _check_ack(host, ports):
    ports_result = []
    lock = threading.Lock()

    def ack_probe(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.settimeout(1)
            packet = _build_tcp_packet(host, port, flags=0x10)
            s.sendto(packet, (host, 0))
            resp = s.recv(1024)
            s.close()
            tcp_flags = resp[33] if len(resp) > 33 else 0
            state = 'unfiltered' if (tcp_flags & 0x04) else 'filtered'
            with lock:
                ports_result.append({'port': port, 'state': state})
        except PermissionError:
            with lock:
                ports_result.append({'port': port, 'state': 'unknown', 'note': 'needs root'})
        except socket.timeout:
            with lock:
                ports_result.append({'port': port, 'state': 'filtered'})
        except Exception:
            pass

    threads = [threading.Thread(target=ack_probe, args=(p,)) for p in ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {'method': 'ACK', 'ports': sorted(ports_result, key=lambda x: x['port'])}


def _check_window(host, ports):
    ports_result = []
    lock = threading.Lock()

    def window_probe(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            s.settimeout(1)
            packet = _build_tcp_packet(host, port, flags=0x10)
            s.sendto(packet, (host, 0))
            resp = s.recv(1024)
            s.close()
            if len(resp) >= 36:
                window_size = struct.unpack('!H', resp[34:36])[0]
                state = 'open' if window_size > 0 else 'closed'
            else:
                state = 'unknown'
            with lock:
                ports_result.append({'port': port, 'state': state})
        except PermissionError:
            with lock:
                ports_result.append({'port': port, 'state': 'unknown', 'note': 'needs root'})
        except Exception:
            pass

    threads = [threading.Thread(target=window_probe, args=(p,)) for p in ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {'method': 'WINDOW', 'ports': sorted(ports_result, key=lambda x: x['port'])}


def _check_banner(host, ports):
    banners = {}
    lock = threading.Lock()

    def grab(port):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(2)
            s.connect((host, port))
            s.send(b'HEAD / HTTP/1.0\r\n\r\n')
            banner = s.recv(512).decode(errors='ignore').strip()
            s.close()
            if banner:
                with lock:
                    banners[port] = banner[:80]
        except Exception:
            pass

    threads = [threading.Thread(target=grab, args=(p,)) for p in ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {'method': 'BANNER', 'banners': banners}


def _build_tcp_packet(dst_host, dst_port, flags=0x02, src_port=12345):
    try:
        dst_ip = socket.gethostbyname(dst_host)
    except Exception:
        dst_ip = dst_host

    return struct.pack(
        '!HHLLBBHHH',
        src_port, dst_port,
        0, 0,
        (5 << 4), flags,
        1024, 0, 0
    )