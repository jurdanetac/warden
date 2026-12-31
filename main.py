import concurrent.futures
import platform
import subprocess
import time


def ping_host(host: str, count: int = 5, timeout_sec: int = 2) -> tuple[str, bool, int]:
    # system = platform.system().lower()
    # if system == "windows":
    #     cmd = ["ping", "-n", str(count), "-w", str(timeout_sec * 1000), host]
    # elif system == "darwin":
    #     # macOS -W is in milliseconds; -t is overall exit timeout
    #     cmd = ["ping", "-c", str(count), "-W", str(timeout_sec * 1000), host]
    # else:
    #     # Linux
    #     cmd = ["ping", "-c", str(count), "-W", str(timeout_sec), host]

    cmd = ["ping", "-c", str(count), "-W", str(timeout_sec * 1000), host]

    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=count * (timeout_sec + 1) + 2,
        )
        return host, proc.returncode == 0, proc.returncode
    except subprocess.TimeoutExpired:
        return host, False, -1


def run() -> None:
    hosts = [
        "192.168.1.1", "192.168.1.2", "192.168.1.3", "192.168.1.4",
        "192.168.1.5", "192.168.1.6", "192.168.1.7", "192.168.1.8",
        "192.168.1.9", "192.168.1.10", "192.168.1.19",
    ]

    start_time = time.time()
    max_workers = min(32, max(1, len(hosts)))

    future_to_host = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        for host in hosts:
            future_to_host[executor.submit(ping_host, host)] = host

        for future in concurrent.futures.as_completed(future_to_host):
            host = future_to_host[future]
            try:
                _, alive, code = future.result()
                status = "UP" if alive else f"DOWN (rc={code})"
            except Exception as exc:
                status = f"ERROR ({exc})"
            print(f"{host}: {status}")

    elapsed = time.time() - start_time
    print(f"Elapsed: {elapsed:.2f}s")


if __name__ == "__main__":
    run()

