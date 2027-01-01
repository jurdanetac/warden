import concurrent.futures
import platform
import subprocess
import time


def ping_host(host: str, count: int = 5, timeout_sec: int = 2) -> tuple[str, bool, int]:
    """Returns: (host str, alive bool, and returncode int"""

    cmd = ["ping", "-c", str(count), "-W", str(timeout_sec * 1000), host]

    proc = subprocess.run(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        timeout=count * (timeout_sec + 1) + 2,  # max time
    )
    return host, proc.returncode == 0, proc.returncode


def run() -> None:
    # TODO: move to file
    hosts = [
        "192.168.1.1",
        "192.168.1.2",
        "192.168.1.3",
        "192.168.1.4",
        "192.168.1.5",
        "192.168.1.6",
        "192.168.1.7",
        "192.168.1.8",
        "192.168.1.9",
        "192.168.1.10",
        "192.168.1.19",
    ]

    start_time = time.time()

    # holds the Future objects
    max_workers = min(32, max(1, len(hosts)))
    future_to_host = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # spawn a thread per each host
        for host in hosts:
            future_to_host[executor.submit(ping_host, host)] = host

        # print status as the threads finish
        for future in concurrent.futures.as_completed(future_to_host):
            host = future_to_host[future]
            _, alive, code = future.result()
            status = "UP" if alive else f"DOWN (rc={code})"
            print(f"{host}: {status}")

    elapsed = time.time() - start_time
    print(f"Elapsed: {elapsed:.2f}s")


if __name__ == "__main__":
    while True:
        run()
