from concurrent.futures import (
    ThreadPoolExecutor,
    ProcessPoolExecutor,
    as_completed,
)
import time
import math
import hashlib


def io_bound_task(url: str) -> dict:
    time.sleep(0.5)
    return {"url": url, "status": 200, "size": len(url) * 42}


def cpu_bound_task(n: int) -> dict:
    hasher = hashlib.sha256()
    for i in range(n):
        hasher.update(str(i).encode())
    return {"n": n, "hash": hasher.hexdigest()[:16]}


def risky_task(value: int) -> float:
    if value == 0:
        raise ZeroDivisionError("Ділення на нуль!")
    if value < 0:
        raise ValueError(f"Від'ємне значення: {value}")
    return 1000.0 / value


def benchmark_io_bound():
    urls = [f"https://api.example.com/data/{i}" for i in range(20)]

    start = time.perf_counter()
    for url in urls:
        io_bound_task(url)
    seq_time = time.perf_counter() - start
    print(f"Послідовно: {seq_time:.3f} сек")

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(io_bound_task, urls))
    par_time = time.perf_counter() - start
    print(f"ThreadPoolExecutor (5 потоків): {par_time:.3f} сек")
    print(f"Прискорення: {seq_time / par_time:.2f}x")
    print(f"Оброблено URL: {len(results)}")


def benchmark_cpu_bound():
    tasks = [500_000] * 8

    start = time.perf_counter()
    for t in tasks:
        cpu_bound_task(t)
    seq_time = time.perf_counter() - start
    print(f"Послідовно: {seq_time:.3f} сек")

    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(cpu_bound_task, tasks))
    par_time = time.perf_counter() - start
    print(f"ProcessPoolExecutor (4 процеси): {par_time:.3f} сек")
    print(f"Прискорення: {seq_time / par_time:.2f}x")
    print(f"Оброблено задач: {len(results)}")


def handle_exceptions():
    values = [10, 5, 0, -3, 8, 2]

    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(risky_task, v): v for v in values}

        for future in as_completed(futures):
            value = futures[future]
            try:
                result = future.result()
                print(f"  risky_task({value}) = {result:.4f}")
            except ZeroDivisionError as e:
                print(f"  risky_task({value}) -> ZeroDivisionError: {e}")
            except ValueError as e:
                print(f"  risky_task({value}) -> ValueError: {e}")


def main():
    print("=" * 60)
    print("=== I/O-bound: ThreadPoolExecutor ===")
    print("=" * 60)
    benchmark_io_bound()

    print(f"\n{'=' * 60}")
    print("=== CPU-bound: ProcessPoolExecutor ===")
    print("=" * 60)
    benchmark_cpu_bound()

    print(f"\n{'=' * 60}")
    print("=== Обробка виключень у пулах ===")
    print("=" * 60)
    handle_exceptions()


if __name__ == "__main__":
    main()