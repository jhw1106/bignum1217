#!/usr/bin/env python3
"""Factor up to 128 integers (2 <= X <= 2^62 - 1) into primes, fast.

Strategy, tuned for the 0.75 s per-test cap:
  * strip small prime factors (<= 97) by direct trial division — most
    batch numbers are smooth or partly smooth, and this is nearly free;
  * deterministic Miller-Rabin for < 2^64 with the known 7-base set
    (2, 325, 9375, 28178, 450775, 9780504, 1795265022), so primes —
    including the huge ones — are settled in a few powmods;
  * Pollard's rho with Brent's cycle improvement and batched gcd
    (one gcd per 256 steps) for the hard semiprime remainders.
Reads /input/<id>.in, writes /output/<id>.out (stdin/stdout fallback).
"""

import os
import sys
from math import gcd

SMALL = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
         59, 61, 67, 71, 73, 79, 83, 89, 97)
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    """Deterministic for n < 2^64; n is coprime to SMALL here."""
    if n < 2:
        return False
    d = n - 1
    r = 0
    while d & 1 == 0:
        d >>= 1
        r += 1
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    """Brent's Pollard rho with batched gcd; returns a factor of n."""
    gcd_ = gcd  # local binding: the inner loop is the hot path
    c = 1
    while True:
        y = c + 1
        r = 1
        q = 1
        g = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(256, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd_(q, n)
                k += 256
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd_(abs(x - ys), n)
        if g != n:
            return g
        c += 1  # unlucky polynomial; try the next one


def factor(n, out):
    for p in SMALL:
        if p * p > n:
            break
        while n % p == 0:
            out.append(p)
            n //= p
    stack = [n] if n > 1 else []
    while stack:
        n = stack.pop()
        if n == 1:
            continue
        if is_prime(n):
            out.append(n)
        else:
            d = pollard(n)
            stack.append(d)
            stack.append(n // d)


def main():
    in_path = out_path = None
    if os.path.isdir("/input"):
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                in_path = "/input/" + name
                out_path = "/output/" + name[:-3] + ".out"
                break
    if in_path:
        with open(in_path, "rb") as fh:
            data = fh.read()
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    count, values = nums[0], nums[1:1 + nums[0]]
    lines = []
    for value in values[:count]:
        factors = []
        factor(value, factors)
        factors.sort()
        lines.append(" ".join(map(str, factors)))
    text = "\n".join(lines) + "\n"
    if out_path:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
