# scanner/tcp_scanner.py
import socket
import concurrent.futures
import time

COMMON_PORT_NAMES = {
    20: "FTP-DATA", 21: "FTP", 22: "SSH", 23: "TELNET", 25: "SMTP",
    53: "DNS", 67: "DHCP", 68: "DHCP", 69: "TFTP", 80: "HTTP",
    110: "POP3", 123: "NTP", 143: "IMAP", 161: "SNMP", 194: "IRC",
    443: "HTTPS", 465: "SMTPS", 587: "SMTP-SUBMISSION", 993: "IMAPS", 995: "POP3S",
    1433: "MSSQL", 1521: "ORACLE", 3306: "MYSQL", 3389: "RDP", 5432: "POSTGRES",
    5900: "VNC", 6379: "REDIS", 8080: "HTTP-ALT", 8443: "HTTPS-ALT"
}

CONNECT_TIMEOUT = 0.4

def get_service_name(port: int) -> str:
    try:
        name = socket.getservbyport(int(port), "tcp")
        if name:
            return name.upper()
    except Exception:
        pass
    return COMMON_PORT_NAMES.get(int(port), "Unknown")

def _scan_one(host: str, port: int, timeout: float = CONNECT_TIMEOUT):
    result = {"port": int(port), "status": "Closed", "service": get_service_name(port), "banner": ""}
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        err = s.connect_ex((host, int(port)))
        if err == 0:
            result["status"] = "Open"
            try:
                s.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
            except Exception:
                pass
            try:
                data = s.recv(1024)
                if data:
                    banner = data.decode(errors="ignore").splitlines()[0].strip()
                    result["banner"] = banner
            except Exception:
                pass
        else:
            result["status"] = "Closed"
    except Exception as e:
        result["status"] = "Error"
        result["banner"] = str(e)
    finally:
        if s:
            try:
                s.close()
            except Exception:
                pass
    return result

def scan_host(host: str, ports, workers: int = 200):
    start_time = time.time()
    try:
        resolved = socket.gethostbyname(host)
    except Exception as e:
        elapsed = time.time() - start_time
        return ([{"port": None, "status": "ResolveError", "service": "", "banner": str(e)}], elapsed)

    ports_list = list(ports)
    results = []
    max_workers = max(4, min(int(workers or 200), 1000))

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = {ex.submit(_scan_one, resolved, p): p for p in ports_list}
        for fut in concurrent.futures.as_completed(futures):
            try:
                r = fut.result()
            except Exception as e:
                r = {"port": futures.get(fut), "status": "Error", "service": "Unknown", "banner": str(e)}
            results.append(r)

    results_sorted = sorted(results, key=lambda x: (x.get("port") or 0))
    elapsed = time.time() - start_time
    return results_sorted, elapsed
