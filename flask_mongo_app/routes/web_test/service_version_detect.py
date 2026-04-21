import socket
import ssl
import re
import concurrent.futures

from .port_scan import port_scan  # reuse existing port scanner


# ─── Banner grab ─────────────────────────────────────────────────────────────

NUDGES = {
    80:   lambda host: b"HEAD / HTTP/1.0\r\nHost: " + host.encode() + b"\r\n\r\n",
    8080: lambda host: b"HEAD / HTTP/1.0\r\nHost: " + host.encode() + b"\r\n\r\n",
    443:  lambda host: b"HEAD / HTTP/1.0\r\nHost: " + host.encode() + b"\r\n\r\n",
    8443: lambda host: b"HEAD / HTTP/1.0\r\nHost: " + host.encode() + b"\r\n\r\n",
    25:   lambda host: b"EHLO probe\r\n",
    110:  lambda host: b"QUIT\r\n",
    143:  lambda host: b"A1 CAPABILITY\r\n",
    21:   None,   # FTP sends banner immediately
    22:   None,   # SSH sends banner immediately
}

def _grab_banner(host: str, port: int, timeout: float = 2.5) -> str:
    use_ssl = port in (443, 8443)
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
        if use_ssl:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode    = ssl.CERT_NONE
            sock = ctx.wrap_socket(sock, server_hostname=host)

        nudge_fn = NUDGES.get(port, lambda h: b"\r\n")
        if nudge_fn is not None:
            sock.sendall(nudge_fn(host))

        banner = b""
        sock.settimeout(timeout)
        while len(banner) < 4096:
            chunk = sock.recv(1024)
            if not chunk:
                break
            banner += chunk
        sock.close()
        return banner.decode("utf-8", errors="ignore")
    except Exception:
        return ""


# ─── Version parsing ──────────────────────────────────────────────────────────

VERSION_PATTERNS = [
    # SSH:  "SSH-2.0-OpenSSH_8.9p1 Ubuntu-3ubuntu0.6"
    (r"SSH-([\d.]+)-([^\r\n]+)",   lambda m: f"SSH {m.group(1)} – {m.group(2).strip()}"),
    # FTP:  "220 ProFTPD 1.3.5e Server"
    (r"220[- ]([^\r\n]+)",         lambda m: m.group(1).strip()),
    # HTTP Server header
    (r"Server:\s*([^\r\n]+)",      lambda m: m.group(1).strip()),
    # SMTP EHLO banner
    (r"250[- ]([^\r\n]+)",         lambda m: m.group(1).strip()),
    # IMAP capability
    (r"\* OK ([^\r\n]+)",          lambda m: m.group(1).strip()),
    # POP3 greeting
    (r"\+OK ([^\r\n]+)",           lambda m: m.group(1).strip()),
    # MySQL handshake — version is a null-terminated string at offset ~5
    (r"[\x00-\x08].{3}([\d.]+)",  lambda m: f"MySQL {m.group(1)}"),
    # Generic version number fallback
    (r"([\d]+\.[\d]+\.[\d]+\w*)",  lambda m: m.group(1)),
]

def _parse_version(banner: str) -> str | None:
    for pattern, formatter in VERSION_PATTERNS:
        m = re.search(pattern, banner, re.IGNORECASE)
        if m:
            try:
                return formatter(m)
            except Exception:
                continue
    return None


# ─── HTTP deep inspection ─────────────────────────────────────────────────────

HTTP_INTERESTING = [
    "Server", "X-Powered-By", "X-AspNet-Version",
    "X-Generator", "Via", "X-Runtime", "X-Framework",
    "CF-RAY",                   # Cloudflare
    "X-Served-By",
]

def _http_info(host: str, port: int) -> dict:
    use_ssl = port in (443, 8443)
    info = {}
    try:
        sock = socket.create_connection((host, port), timeout=3)
        if use_ssl:
            ctx = ssl.create_default_context()
            ctx.check_hostname = False
            ctx.verify_mode    = ssl.CERT_NONE
            sock = ctx.wrap_socket(sock, server_hostname=host)

        req = (
            f"HEAD / HTTP/1.1\r\n"
            f"Host: {host}\r\n"
            f"User-Agent: Mozilla/5.0\r\n"
            f"Connection: close\r\n\r\n"
        )
        sock.sendall(req.encode())

        raw = b""
        sock.settimeout(3)
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            raw += chunk
        sock.close()

        text = raw.decode("utf-8", errors="ignore")

        # Status line
        m = re.match(r"HTTP/([\d.]+)\s+(\d+)\s*(.*)", text)
        if m:
            info["http_version"] = m.group(1)
            info["status_code"]  = int(m.group(2))
            info["status_text"]  = m.group(3).strip()

        # Parse headers
        headers = {}
        for line in text.splitlines()[1:]:
            if ": " in line:
                k, _, v = line.partition(": ")
                headers[k.strip()] = v.strip()

        tech = {h: headers[h] for h in HTTP_INTERESTING if h in headers}
        if tech:
            info["technologies"] = tech

        if use_ssl:
            info["tls"] = True

    except Exception as e:
        info["error"] = str(e)
    return info


# ─── Per-port detection ───────────────────────────────────────────────────────

def _detect_port(host: str, port: int, service: str) -> dict:
    """Grab banner + version for one already-open port."""
    banner  = _grab_banner(host, port)
    version = _parse_version(banner) if banner else None

    entry = {
        "port":    port,
        "service": service,
        "status":  "open",
        "version": version,
        "banner":  banner[:300].strip() if banner else None,
    }

    # Richer HTTP metadata
    if service.upper() in ("HTTP", "HTTPS") or port in (80, 443, 8080, 8443):
        entry["http"] = _http_info(host, port)

    return entry


# ─── Public entry point ───────────────────────────────────────────────────────

def service_version_detect(data: dict) -> dict:
    """
    1. Call port_scan() to discover open ports.
    2. For every open port, grab a banner and detect the service version.

    Input:
        {
            "type": "service_version_detect",
            "url":  "www.aioncampus.com"
        }

    Output:
        {
            "type":      "service_version_detect",
            "url":       "www.aioncampus.com",
            "ip":        "104.x.x.x",
            "services":  [
                {
                    "port":    80,
                    "service": "HTTP",
                    "status":  "open",
                    "version": "nginx/1.18.0",
                    "banner":  "HTTP/1.1 301 ...",
                    "http":    { "status_code": 301, "technologies": {...} }
                },
                ...
            ],
            "total_open": 3
        }
    """
    # ── Step 1: call port_scan to get all open ports ───────────────────────
    port_scan_data = {**data, "type": "PortScan"}
    ps_result = port_scan(port_scan_data)

    if "error" in ps_result:
        return {"error": ps_result["error"], "type": "service_version_detect"}

    open_ports: list[dict] = ps_result.get("open_ports", [])
    url: str               = ps_result.get("url", data.get("url", ""))

    if not open_ports:
        return {
            "type":       "service_version_detect",
            "url":        url,
            "services":   [],
            "total_open": 0,
            "note":       "No open ports found by port_scan",
        }

    # ── Step 2: resolve hostname to IP ────────────────────────────────────
    host = url.replace("https://", "").replace("http://", "").split("/")[0]
    try:
        ip = socket.gethostbyname(host)
    except socket.gaierror:
        ip = None

    # ── Step 3: detect version for each open port (parallel) ──────────────
    services = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as ex:
        futures = {
            ex.submit(_detect_port, host, p["port"], p["service"]): p
            for p in open_ports
        }
        for future in concurrent.futures.as_completed(futures):
            services.append(future.result())

    services.sort(key=lambda x: x["port"])

    return {
        "type":       "service_version_detect",
        "url":        url,
        "ip":         ip,
        "services":   services,
        "total_open": len(services),
    }