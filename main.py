import ipaddress
import platform
import subprocess
import time

from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import wraps


class Host:

    def __init__(self, ip_address: str):
        self.alias = ""
        self.ip_address = ipaddress.ip_address(ip_address)
        self.mac_address = None
        self.alive = False

    def ping(self, count: int = 5, timeout_sec: int = 2):
        """Returns: (host str, alive bool, returncode int)"""

        ip_address = str(self.ip_address)

        cmd = [
            "ping",
            "-c",
            str(count),
            "-W",
            str(timeout_sec * 1000),
            ip_address,
        ]

        proc = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=count * (timeout_sec + 1) + 2,  # max time
        )

        return proc.returncode == 0, proc.returncode


def time_function(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        try:
            return function(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start_time
            print(f"Elapsed: {elapsed:.2f}s")

    return wrapper


@time_function
def run() -> None:
    # TODO: move to file
    # import json
    # from pathlib import Path
    #
    # def config_path(app_name: str = "PingBar") -> Path:
    #     path = Path.home() / "Library" / "Application Support" / app_name / "hosts.json"
    #     path.parent.mkdir(parents=True, exist_ok=True)
    #     return path

    hosts = [
        Host(ip_address="127.0.0.1"),
        Host(ip_address="192.168.1.1"),
        Host(ip_address="192.168.1.2"),
        Host(ip_address="192.168.1.19"),
    ]

    # ping hosts concurrently
    with ThreadPoolExecutor() as executor:
        # spawn a thread per each host
        future_to_host = {executor.submit(host.ping): host for host in hosts}
        for future in as_completed(future_to_host):
            host = future_to_host[future]
            alive, code = future.result()
            status = "UP" if alive else f"DOWN (rc={code})"
            print(f"{host.ip_address}: {status}")


if __name__ == "__main__":
    while True:
        run()
