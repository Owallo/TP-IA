import time
from functools import lru_cache

def fib_naive(n):
    if n <= 1:
        return n
    else:
        return fib_naive(n-1) + fib_naive(n-2)

def fib_memo(n):
    @lru_cache(maxsize=None)
    def fibonacci(n):
        if n <= 1:
            return n
        else:
            return fib_memo(n-1) + fib_memo(n-2)
    return fibonacci(n)

def fib_iter(n):
    fib_prev = 0
    fib_curr = 1
    for _ in range(2, n+1):
        fib_next = fib_prev + fib_curr
        fib_prev = fib_curr
        fib_curr = fib_next
    return fib_curr

# Benchmark
for n in [10, 20, 30, 35]:
    print(f"\nCalcul de fibonacci({n}) :")

    # Naive (attention : tres lent pour n > 35)
    if n <= 30:
        start = time.time()
        result = fib_naive(n)
        print(f"  Naive : {time.time() - start:.6f}s -> {result}")

    # Memoization
    start = time.time()
    result = fib_memo(n)
    print(f"  Memo  : {time.time() - start:.6f}s -> {result}")

    # Iterative
    start = time.time()
    result = fib_iter(n)
    print(f"  Iter  : {time.time() - start:.6f}s -> {result}")
