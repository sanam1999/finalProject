import socket
import struct
import threading


def os_detect(data):
    url = data['url']
    results = {}
    lock = threading.Lock()

    checks = [
        ('ttl',      lambda: _check_ttl(url)),
        ('banner',   lambda: _check_banner(url)),
        ('smb',      lambda: _check_smb(url)),
        ('ssh',      lambda: _check_ssh(url)),
        ('tcp_stack',lambda: _check_tcp_stack(url)),
    ]

    def run(key, fn):
        result = fn()
        with lock:
            results[key] = result

    threads = [threading.Thread(target=run, args=(k, f)) for k, f in checks]
    for t in threads: t.start()
    for t in threads: t.join()

    os_guess = _guess_os(results)

    return {
        'type':     'OSDetect',
        'url':      url,
        'os_guess': os_guess,
        'details':  results
    }


# ─────────────────────────────────────────
#  TTL — guess OS from ping TTL value
# ─────────────────────────────────────────

def _check_ttl(host):
    try:
        import subprocess
        result = subprocess.run(
            ['ping', '-c', '1', host],
            capture_output=True, text=True, timeout=3
        )
        for line in result.stdout.split('\n'):
            if 'ttl=' in line.lower():
                ttl = int(line.lower().split('ttl=')[1].split()[0])
                if ttl <= 64:
                    return {'ttl': ttl, 'os_hint': 'Linux/Unix/Android'}
                elif ttl <= 128:
                    return {'ttl': ttl, 'os_hint': 'Windows'}
                else:
                    return {'ttl': ttl, 'os_hint': 'Cisco/Network Device'}
    except Exception:
        pass
    return {'ttl': None, 'os_hint': 'Unknown'}


# ─────────────────────────────────────────
#  BANNER — grab service banners
# ─────────────────────────────────────────

def _check_banner(host):
    banners = {}
    ports = {
        22:  b'SSH-2.0-probe\r\n',
        80:  b'HEAD / HTTP/1.0\r\n\r\n',
        443: b'HEAD / HTTP/1.0\r\n\r\n',
        21:  b'',
        25:  b'',
    }

    for port, probe in ports.items():
        try:
            s = socket.socket()
            s.settimeout(2)
            s.connect((host, port))
            if probe:
                s.send(probe)
            banner = s.recv(1024).decode(errors='ignore').strip()
            banners[port] = banner[:100]
            s.close()
        except Exception:
            pass

    os_hint = 'Unknown'
    for banner in banners.values():
        b = banner.lower()
        if 'ubuntu' in b:    os_hint = 'Linux (Ubuntu)';  break
        if 'debian' in b:    os_hint = 'Linux (Debian)';  break
        if 'centos' in b:    os_hint = 'Linux (CentOS)';  break
        if 'fedora' in b:    os_hint = 'Linux (Fedora)';  break
        if 'windows' in b:   os_hint = 'Windows';         break
        if 'iis' in b:       os_hint = 'Windows (IIS)';   break
        if 'freebsd' in b:   os_hint = 'FreeBSD';         break
        if 'openssh' in b:   os_hint = 'Linux/Unix';      break
        if 'apache' in b:    os_hint = 'Linux (Apache)';  break
        if 'nginx' in b:     os_hint = 'Linux (Nginx)';   break

    return {'banners': banners, 'os_hint': os_hint}


# ─────────────────────────────────────────
#  SMB — Windows fingerprint via port 445
# ─────────────────────────────────────────

def _check_smb(host):
    try:
        s = socket.socket()
        s.settimeout(2)
        s.connect((host, 445))

        smb_negotiate = (
         +b'\x00\x00\x00\x54'
         + b'\xff\x53\x4d\x42'
         + b'\x72'
         + b'\x00' * 27
         + b'\x31\x00'
         + b'\x02NT LM 0.12\x00'
         + b'\x02SMB 2.002\x00'
         + b'\x02SMB 2.???\x00'
        )
        s.send(smb_negotiate)
        resp = s.recv(1024)
        s.close()

        if resp and b'\xff\x53\x4d\x42' in resp or b'\xfe\x53\x4d\x42' in resp:
            return {'port_445_open': True, 'os_hint': 'Windows (SMB detected)'}

    except Exception:
        pass
    return {'port_445_open': False, 'os_hint': 'Unknown'}


# ─────────────────────────────────────────
#  SSH — parse SSH version string
# ─────────────────────────────────────────

def _check_ssh(host):
    try:
        s = socket.socket()
        s.settimeout(2)
        s.connect((host, 22))
        banner = s.recv(256).decode(errors='ignore').strip()
        s.close()

        # e.g. SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6
        os_hint = 'Unknown'
        b = banner.lower()
        if 'ubuntu' in b:  os_hint = 'Linux (Ubuntu)'
        elif 'debian' in b: os_hint = 'Linux (Debian)'
        elif 'centos' in b: os_hint = 'Linux (CentOS)'
        elif 'freebsd' in b: os_hint = 'FreeBSD'
        elif 'openssh' in b: os_hint = 'Linux/Unix'
        elif 'windows' in b: os_hint = 'Windows'

        return {'banner': banner, 'os_hint': os_hint}

    except Exception:
        pass
    return {'banner': None, 'os_hint': 'Unknown'}


# ─────────────────────────────────────────
#  TCP STACK — window size / MSS hints
# ─────────────────────────────────────────

def _check_tcp_stack(host):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(2)
        s.connect((host, 80))

        # Check socket buffer sizes as a rough proxy
        rcvbuf = s.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF)
        sndbuf = s.getsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF)
        s.close()

        os_hint = 'Unknown'
        if rcvbuf == 65536:   os_hint = 'Windows (default TCP window)'
        elif rcvbuf > 131072: os_hint = 'Linux (auto-tuned TCP)'
        elif rcvbuf == 131072: os_hint = 'macOS/BSD'

        return {'rcvbuf': rcvbuf, 'sndbuf': sndbuf, 'os_hint': os_hint}

    except Exception:
        pass
    return {'rcvbuf': None, 'sndbuf': None, 'os_hint': 'Unknown'}


# ─────────────────────────────────────────
#  GUESS — combine all hints → final OS
# ─────────────────────────────────────────

def _guess_os(results):
    hints = []

    for key in ('ttl', 'banner', 'smb', 'ssh', 'tcp_stack'):
        if key in results and isinstance(results[key], dict):
            hint = results[key].get('os_hint', 'Unknown')
            if hint != 'Unknown':
                hints.append(hint)

    if not hints:
        return 'Unknown'

    # Majority vote
    from collections import Counter
    counts = Counter()
    for h in hints:
        if 'Windows' in h:   counts['Windows'] += 1
        elif 'Linux' in h:   counts['Linux'] += 1
        elif 'FreeBSD' in h: counts['FreeBSD'] += 1
        elif 'Cisco' in h:   counts['Cisco/Network Device'] += 1
        elif 'macOS' in h:   counts['macOS/BSD'] += 1

    if not counts:
        return hints[0]

    best = counts.most_common(1)[0][0]

    # Try to get a specific distro from SSH or banner
    for key in ('ssh', 'banner'):
        if key in results:
            specific = results[key].get('os_hint', '')
            if best in specific:
                return specific

    return best