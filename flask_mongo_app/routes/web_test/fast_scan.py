import socket
import threading
import subprocess
import urllib.request
import urllib.error
import ssl
from concurrent.futures import ThreadPoolExecutor, as_completed


def fast_scan(data):
    """
    Lite fast scan — runs all sub-scans concurrently.
    data = {
        'type':   'FastScan',
        'url':    'example.com',
        'domain': 'example.com',
        'subnet': '192.168.1'    # optional
    }
    """
    results = {}
    lock = threading.Lock()

    tasks = {
        'port': (_port_scan,    {'url': data['url']}),
        'web':  (_web_scan,     {'url': data['url']}),
        'dns':  (_dns_scan,     {'domain': data.get('domain', data['url'])}),
        'vuln': (_vuln_scan,    {'url': data['url']}),
    }

    if 'subnet' in data:
        tasks['network'] = (_network_scan, {'subnet': data['subnet']})

    def run(key, fn, payload):
        result = fn(payload)
        with lock:
            results[key] = result

    threads = [threading.Thread(target=run, args=(k, fn, pl)) for k, (fn, pl) in tasks.items()]
    for t in threads: t.start()
    for t in threads: t.join()

    return {
        'type':   'FastScan',
        'url':    data['url'],
        'scans':  results
    }


# ─────────────────────────────────────────
#  PORT SCAN
# ─────────────────────────────────────────

def _port_scan(data):
    url = data['url']
    open_ports = []
    lock = threading.Lock()

    common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445,
                    3306, 3389, 5432, 6379, 8080, 8443, 8888, 27017]

    def scan_port(port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            if sock.connect_ex((url, port)) == 0:
                with lock:
                    open_ports.append({
                        'port':    port,
                        'status':  'open',
                        'service': _get_service(port)
                    })
            sock.close()
        except Exception:
            pass

    threads = [threading.Thread(target=scan_port, args=(p,)) for p in common_ports]
    for t in threads: t.start()
    for t in threads: t.join()

    return {
        'type':        'PortScan',
        'url':         url,
        'open_ports':  sorted(open_ports, key=lambda x: x['port']),
        'total_open':  len(open_ports)
    }


def _get_service(port):
    services = {
        21: 'FTP',      22: 'SSH',       23: 'Telnet',
        25: 'SMTP',     53: 'DNS',       80: 'HTTP',
        110: 'POP3',    143: 'IMAP',     443: 'HTTPS',
        445: 'SMB',     3306: 'MySQL',   3389: 'RDP',
        5432: 'PostgreSQL', 6379: 'Redis',
        8080: 'HTTP-Alt', 8443: 'HTTPS-Alt',
        8888: 'HTTP-Alt', 27017: 'MongoDB',
    }
    return services.get(port, 'Unknown')


# ─────────────────────────────────────────
#  NETWORK SCAN — ping sweep
# ─────────────────────────────────────────

def _network_scan(data):
    subnet = data['subnet']
    live_hosts = []
    lock = threading.Lock()

    def ping(ip):
        try:
            result = subprocess.run(
                ['ping', '-c', '1', '-W', '1', ip],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            if result.returncode == 0:
                hostname = ''
                try:
                    hostname = socket.gethostbyaddr(ip)[0]
                except Exception:
                    pass
                with lock:
                    live_hosts.append({'ip': ip, 'hostname': hostname, 'status': 'alive'})
        except Exception:
            pass

    threads = [threading.Thread(target=ping, args=(f"{subnet}.{i}",)) for i in range(1, 255)]
    for t in threads: t.start()
    for t in threads: t.join()

    return {
        'type':        'NetworkScan',
        'subnet':      subnet,
        'live_hosts':  sorted(live_hosts, key=lambda x: int(x['ip'].split('.')[-1])),
        'total_live':  len(live_hosts)
    }


# ─────────────────────────────────────────
#  VULN SCAN — weak configs / headers
# ─────────────────────────────────────────

def _vuln_scan(data):
    url = data['url']
    findings = []
    lock = threading.Lock()

    checks = [
        ('Open Telnet',       lambda: _check_port(url, 23)),
        ('Open FTP',          lambda: _check_port(url, 21)),
        ('Open RDP',          lambda: _check_port(url, 3389)),
        ('Open MongoDB',      lambda: _check_port(url, 27017)),
        ('Open Redis',        lambda: _check_port(url, 6379)),
        ('Anonymous FTP',     lambda: _check_anonymous_ftp(url)),
        ('Missing HTTPS',     lambda: not _check_port(url, 443)),
        ('Self-signed Cert',  lambda: _check_self_signed(url)),
        ('Directory Listing', lambda: _check_directory_listing(url)),
        ('X-Frame-Options',   lambda: _check_missing_header(url, 'x-frame-options')),
        ('X-Content-Type',    lambda: _check_missing_header(url, 'x-content-type-options')),
        ('CORS Wildcard',     lambda: _check_cors(url)),
    ]

    def run_check(name, fn):
        try:
            if fn():
                with lock:
                    findings.append({'check': name, 'severity': _get_severity(name)})
        except Exception:
            pass

    threads = [threading.Thread(target=run_check, args=(n, f)) for n, f in checks]
    for t in threads: t.start()
    for t in threads: t.join()

    return {
        'type':           'VulnScan',
        'url':            url,
        'findings':       findings,
        'total_findings': len(findings)
    }


def _check_port(host, port):
    try:
        s = socket.socket()
        s.settimeout(1)
        result = s.connect_ex((host, port)) == 0
        s.close()
        return result
    except Exception:
        return False

def _check_anonymous_ftp(host):
    try:
        s = socket.socket()
        s.settimeout(2)
        s.connect((host, 21))
        s.recv(1024)
        s.send(b'USER anonymous\r\n'); s.recv(1024)
        s.send(b'PASS anonymous@\r\n')
        resp = s.recv(1024).decode(errors='ignore')
        s.close()
        return '230' in resp
    except Exception:
        return False

def _check_self_signed(host):
    try:
        ctx = ssl.create_default_context()
        with ctx.wrap_socket(socket.socket(), server_hostname=host) as s:
            s.settimeout(2)
            s.connect((host, 443))
        return False
    except ssl.SSLCertVerificationError:
        return True
    except Exception:
        return False

def _check_directory_listing(host):
    try:
        res = urllib.request.urlopen(f"http://{host}/", timeout=2)
        body = res.read(2048).decode(errors='ignore').lower()
        return 'index of /' in body
    except Exception:
        return False

def _check_missing_header(host, header):
    try:
        res = urllib.request.urlopen(f"http://{host}/", timeout=2)
        return header not in {k.lower() for k in dict(res.headers)}
    except Exception:
        return False

def _check_cors(host):
    try:
        req = urllib.request.Request(f"http://{host}/", headers={'Origin': 'https://evil.com'})
        res = urllib.request.urlopen(req, timeout=2)
        return res.headers.get('Access-Control-Allow-Origin', '') == '*'
    except Exception:
        return False

def _get_severity(check):
    high   = ['Open Telnet', 'Anonymous FTP', 'Open MongoDB', 'Open Redis', 'Self-signed Cert']
    medium = ['Open FTP', 'Open RDP', 'Missing HTTPS', 'Directory Listing', 'CORS Wildcard']
    return 'HIGH' if check in high else 'MEDIUM' if check in medium else 'LOW'


# ─────────────────────────────────────────
#  WEB SCAN — dirs + security headers
# ─────────────────────────────────────────

def _web_scan(data):
    url = data['url'].rstrip('/')
    found_dirs = []
    lock = threading.Lock()

    common_dirs = [
        'admin', 'login', 'dashboard', 'api', 'backup', 'config',
        'uploads', 'files', '.git', '.env', 'wp-admin', 'phpmyadmin',
        'robots.txt', 'sitemap.xml', '.htaccess', 'readme.md',
        'server-status', 'console', 'test', 'dev', 'old'
    ]

    security_headers = [
        'strict-transport-security', 'content-security-policy',
        'x-frame-options', 'x-content-type-options',
        'referrer-policy', 'permissions-policy'
    ]

    # Fetch main page headers
    header_results = {}
    try:
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        res = urllib.request.urlopen(f"http://{url}", timeout=3)
        headers = {k.lower(): v for k, v in dict(res.headers).items()}
        header_results = {h: headers.get(h, 'MISSING') for h in security_headers}
    except Exception:
        pass

    # Directory brute-force
    def check_dir(path):
        try:
            res = urllib.request.urlopen(f"http://{url}/{path}", timeout=2)
            if res.status in (200, 301, 302, 403):
                with lock:
                    found_dirs.append({'path': f'/{path}', 'status': res.status})
        except urllib.error.HTTPError as e:
            if e.code == 403:
                with lock:
                    found_dirs.append({'path': f'/{path}', 'status': 403})
        except Exception:
            pass

    with ThreadPoolExecutor(max_workers=20) as ex:
        futures = [ex.submit(check_dir, d) for d in common_dirs]
        for f in as_completed(futures): pass

    return {
        'type':             'WebScan',
        'url':              url,
        'security_headers': header_results,
        'found_dirs':       found_dirs,
        'total_dirs_found': len(found_dirs)
    }


# ─────────────────────────────────────────
#  DNS SCAN — subdomain enumeration
# ─────────────────────────────────────────

def _dns_scan(data):
    domain = data['domain']
    found = []
    lock = threading.Lock()

    subdomains = [
        'www', 'mail', 'ftp', 'admin', 'api', 'dev', 'staging', 'test',
        'blog', 'shop', 'app', 'portal', 'vpn', 'webmail', 'smtp',
        'pop', 'imap', 'ns1', 'ns2', 'cdn', 'static', 'assets',
        'dashboard', 'login', 'secure', 'beta', 'old', 'backup',
        'internal', 'intranet', 'support', 'docs', 'wiki', 'git', 'ci'
    ]

    def resolve(sub):
        host = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(host)
            with lock:
                found.append({'subdomain': host, 'ip': ip})
        except socket.gaierror:
            pass

    main_ip = ''
    try:
        main_ip = socket.gethostbyname(domain)
    except Exception:
        pass

    threads = [threading.Thread(target=resolve, args=(s,)) for s in subdomains]
    for t in threads: t.start()
    for t in threads: t.join()

    return {
        'type':        'DNSScan',
        'domain':      domain,
        'main_ip':     main_ip,
        'subdomains':  sorted(found, key=lambda x: x['subdomain']),
        'total_found': len(found)
    }