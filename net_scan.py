"""Varredura da rede local: ping em toda a faixa /24 + leitura da tabela ARP.

Usa só a biblioteca padrão do Python (funciona no Windows e no Linux/macOS).
"""
import ipaddress
import platform
import re
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor

WINDOWS = platform.system() == "Windows"


def local_ip():
    """IP deste computador na rede (o UDP connect não envia nenhum pacote)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def ping(ip):
    """True se o host respondeu ao ping (procura TTL na saída)."""
    if WINDOWS:
        cmd = ["ping", "-n", "1", "-w", "400", ip]
    else:
        cmd = ["ping", "-c", "1", "-W", "1", ip]
    flags = subprocess.CREATE_NO_WINDOW if WINDOWS else 0
    r = subprocess.run(cmd, capture_output=True, text=True,
                       errors="ignore", creationflags=flags)
    return "ttl=" in r.stdout.lower()


def read_arp():
    """Lê a tabela ARP do sistema e devolve {ip: mac}."""
    out = subprocess.run(["arp", "-a"], capture_output=True, text=True,
                         errors="ignore").stdout
    table = {}
    for line in out.splitlines():
        ip = re.search(r"\d{1,3}(?:\.\d{1,3}){3}", line)
        mac = re.search(r"(?:[0-9a-f]{2}[-:]){5}[0-9a-f]{2}", line, re.I)
        if ip and mac:
            table[ip.group()] = mac.group().replace("-", ":").lower()
    return table


def hostname(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except OSError:
        return ""


def scan():
    """Faz uma varredura e devolve a lista de dispositivos ativos."""
    me = local_ip()
    net = ipaddress.ip_network(me + "/24", strict=False)
    hosts = [str(h) for h in net.hosts()]

    with ThreadPoolExecutor(max_workers=64) as pool:
        replied = dict(zip(hosts, pool.map(ping, hosts)))
        arp = read_arp()  # lido depois do ping, que preenche a tabela
        found = [ip for ip in hosts if ip == me or replied[ip] or ip in arp]
        names = dict(zip(found, pool.map(hostname, found)))

    devices = [{
        "ip": ip,
        "mac": arp.get(ip, "-"),
        "name": names[ip],
        "ping": replied[ip] or ip == me,
        "self": ip == me,
    } for ip in found]
    return {"subnet": str(net), "devices": devices}


if __name__ == "__main__":
    result = scan()
    print(f"Rede {result['subnet']}: {len(result['devices'])} dispositivos ativos")
    for d in result["devices"]:
        print(f"{d['ip']:<16} {d['mac']:<18} {d['name']}")
