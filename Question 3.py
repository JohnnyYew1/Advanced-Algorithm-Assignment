# q3_concurrent_factorial.py
# Requirement: 3 threads compute 50!, 100!, 200!; measure T in ns for 10 rounds,
# compare multithreading vs single-thread execution.

from __future__ import annotations
import threading
import time
from statistics import mean
from typing import List, Tuple


def factorial(n: int) -> int:
    """Iterative factorial, O(n)."""
    if n < 0:
        raise ValueError("n must be non-negative")
    result = 1
    for k in range(2, n + 1):
        result *= k
    return result


def _worker(n: int,
            starts: List[int],
            ends: List[int],
            idx: int,
            sink: List[int]) -> None:
    """Thread worker: record start/end timestamps in ns."""
    starts[idx] = time.perf_counter_ns()
    sink[idx] = factorial(n)
    ends[idx] = time.perf_counter_ns()


def compute_with_threads(numbers: Tuple[int, int, int]) -> int:
    """Spawn one thread per number; return T = max(end) - min(start) [ns]."""
    m = len(numbers)
    starts = [0] * m
    ends = [0] * m
    sink = [0] * m

    threads: List[threading.Thread] = []
    for i, n in enumerate(numbers):
        t = threading.Thread(target=_worker, args=(n, starts, ends, i, sink))
        threads.append(t)

    for t in threads:
        t.start()
    for t in threads:
        t.join()

    t1 = min(starts)
    t2 = max(ends)
    return t2 - t1


def compute_sequential(numbers: Tuple[int, int, int]) -> int:
    """Compute factorials sequentially; return elapsed ns."""
    t1 = time.perf_counter_ns()
    _ = [factorial(n) for n in numbers]
    t2 = time.perf_counter_ns()
    return t2 - t1


def run(rounds: int = 10) -> None:
    numbers = (50, 100, 200)

    print("====================================")
    print("Question 3: Concurrent process")
    print("Numbers:", numbers)
    print("Clock: time.perf_counter_ns()  [nanoseconds]")
    print("T definition (multi-thread): t2(last finish) - t1(first start)")
    print("====================================\n")

    mt_times: List[int] = []
    st_times: List[int] = []

    for r in range(1, rounds + 1):
        t_mt = compute_with_threads(numbers)
        t_st = compute_sequential(numbers)
        mt_times.append(t_mt)
        st_times.append(t_st)
        print(f"Round {r:02d} | Multithreading: T = {t_mt} ns"
              f" | Single-thread: T = {t_st} ns")

    print("\n------------------------------------")
    print(f"Average (Multithreading) : {int(mean(mt_times))} ns")
    print(f"Average (Single-thread)  : {int(mean(st_times))} ns")
    print("------------------------------------")


if __name__ == "__main__":
    run(rounds=10)
