# full_port_scanner.py
# Async full-port scanner (connect + banner grab + service name)
# WARNING: Use only on systems you are authorized to scan.

import asyncio
import socket
import ssl
from typing import List, Dict, Any

# --- Configurable defaults ---
DEFAULT_TIMEOUT = 0.6        # connect timeout (seconds)
DEFAULT_CONCURRENCY = 400    # concurrent connect attempts (tune safely)
BANNER_TIMEOUT = 1.0         # banner recv timeout

# --- Helpers ---
def get_service_name(port: int) -> str:
    """Try OS service name database, fallback to 'Unknown'."""
    try:
        name = socket.getservbyport(port, "tcp")
        return name.upper()
    except Exception:
        return "Unknown"

async def _tcp_connect(host: str, port: int, timeout: float) -> bool:
    """Attempt a TCP connect to host:port. Return True if connect succeeded (open)."""
    try:
        fut = asyncio.open_connection(host, port)
        reader, writer = await asyncio.wait_for(fut, timeout=timeout)
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass
        return True
    except (asyncio.TimeoutError, ConnectionRefusedError, OSError):
        return False
    except Exception:
        return False

async def _banner_grab(host: str, port: int, timeout: float) -> str:
    """Try to read a banner or send a small probe for common protocols. Return banner string or empty."""
    try:
        reader, writer = await asyncio.wait_for(asyncio.open_connection(host, port), timeout=timeout)
    except Exception:
        return ""

    banner = ""
    try:
        if port in (80, 8080, 8000, 8008, 8888):
            req = f"HEAD / HTTP/1.0\r\nHost: {host}\r\n\r\n".encode()
            writer.write(req)
            await writer.drain()
            try:
                data = await asyncio.wait_for(reader.read(1024), timeout=BANNER_TIMEOUT)
                banner = data.decode(errors="ignore").strip()
            except Exception:
                banner = ""
        elif port in (443, 8443):
            banner = ""
        elif port in (21, 22, 23, 25, 110, 143, 993, 995, 587):
            try:
                data = await asyncio.wait_for(reader.read(1024), timeout=BANNER_TIMEOUT)
                banner = data.decode(errors="ignore").strip()
                if port in (25,587) and not banner:
                    writer.write(b"HELO example.com\r\n")
                    await writer.drain()
                    data = await asyncio.wait_for(reader.read(1024), timeout=BANNER_TIMEOUT)
                    banner = data.decode(errors="ignore").strip()
            except Exception:
                banner = ""
        else:
            try:
                data = await asyncio.wait_for(reader.read(512), timeout=0.3)
                if data:
                    banner = data.decode(errors="ignore").strip()
                else:
                    writer.write(b"\r\n")
                    await writer.drain()
                    data = await asyncio.wait_for(reader.read(512), timeout=0.5)
                    if data:
                        banner = data.decode(errors="ignore").strip()
            except Exception:
                banner = ""
    except Exception:
        banner = ""
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass
    return banner

async def async_scan_ports_connect(host: str, ports: List[int],
                                   timeout: float = DEFAULT_TIMEOUT,
                                   concurrency: int = DEFAULT_CONCURRENCY) -> Dict[int, bool]:
    """Fast connect-only scan: returns {port: True/False}"""
    sem = asyncio.Semaphore(concurrency)
    results: Dict[int, bool] = {}
    async def _scan_one(p: int):
        async with sem:
            try:
                open_flag = await _tcp_connect(host, p, timeout)
            except Exception:
                open_flag = False
            results[p] = open_flag
    tasks = [asyncio.create_task(_scan_one(p)) for p in ports]
    await asyncio.gather(*tasks)
    return results

async def async_enrich_open_ports(host: str, open_ports: List[int],
                                  banner_timeout: float = BANNER_TIMEOUT,
                                  concurrency: int = 200) -> Dict[int, Dict[str, str]]:
    sem = asyncio.Semaphore(concurrency)
    out: Dict[int, Dict[str, str]] = {}
    async def _enrich_one(p: int):
        async with sem:
            svc = get_service_name(p)
            banner = await _banner_grab(host, p, timeout=banner_timeout)
            bl = (banner or "").lower()
            if "ssh-" in bl:
                svc = "SSH"
            elif "http/" in bl or "http" in bl:
                svc = svc if svc != "Unknown" else "HTTP"
            elif "smtp" in bl or bl.startswith("220"):
                svc = svc if svc != "Unknown" else "SMTP"
            elif "ftp" in bl:
                svc = svc if svc != "Unknown" else "FTP"
            elif "mysql" in bl:
                svc = svc if svc != "Unknown" else "MySQL"
            out[p] = {"service_name": svc, "banner": banner}
    tasks = [asyncio.create_task(_enrich_one(p)) for p in open_ports]
    await asyncio.gather(*tasks)
    return out

async def async_full_port_scan(host: str,
                               start_port: int = 1,
                               end_port: int = 65535,
                               timeout: float = DEFAULT_TIMEOUT,
                               concurrency: int = DEFAULT_CONCURRENCY,
                               banner_timeout: float = BANNER_TIMEOUT,
                               banner_concurrency: int = 200) -> Dict[int, dict]:
    if start_port < 1: start_port = 1
    if end_port > 65535: end_port = 65535
    ports = list(range(start_port, end_port + 1))
    connect_map = await async_scan_ports_connect(host, ports, timeout=timeout, concurrency=concurrency)
    open_ports = [p for p, is_open in connect_map.items() if is_open]
    enrich_map = {}
    if open_ports:
        enrich_map = await async_enrich_open_ports(host, open_ports, banner_timeout=banner_timeout, concurrency=banner_concurrency)
    final = {}
    for p in ports:
        status = "Open" if connect_map.get(p) else "Closed"
        svc = enrich_map.get(p, {}).get("service_name") if p in enrich_map else get_service_name(p)
        banner = enrich_map.get(p, {}).get("banner") if p in enrich_map else ""
        final[p] = {"status": status, "service_name": svc, "banner": banner}
    try:
        ip = socket.gethostbyname(host)
        final["_resolved_ip"] = ip
    except Exception:
        pass
    return final

if __name__ == "__main__":
    import argparse, json, time
    parser = argparse.ArgumentParser(description="Async full TCP port scanner (connect + banners).")
    parser.add_argument("target", help="Target hostname or IP")
    parser.add_argument("--start", type=int, default=1, help="Start port")
    parser.add_argument("--end", type=int, default=1024, help="End port (default 1024 for quick run)")
    parser.add_argument("--concurrency", type=int, default=500, help="Concurrency for connects")
    parser.add_argument("--timeout", type=float, default=0.6, help="Connect timeout seconds")
    parser.add_argument("--banner-concurrency", type=int, default=200, help="Concurrency for banner grabs")
    args = parser.parse_args()
    t0 = time.time()
    results = asyncio.run(async_full_port_scan(args.target,
                                               start_port=args.start,
                                               end_port=args.end,
                                               timeout=args.timeout,
                                               concurrency=args.concurrency,
                                               banner_concurrency=args.banner_concurrency))
    open_only = {p: v for p, v in results.items() if p != "_resolved_ip" and v["status"] == "Open"}
    print("Resolved IP:", results.get("_resolved_ip"))
    print("Open ports found:", len(open_only))
    print(json.dumps(open_only, indent=2))
