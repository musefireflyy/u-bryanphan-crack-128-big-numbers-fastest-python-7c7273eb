import os
from math import gcd, isqrt


def _primes(limit):
    half = limit // 2
    sieve = bytearray(b"\x01") * half
    for i in range(3, isqrt(limit) + 1, 2):
        if sieve[i // 2]:
            start = i * i // 2
            sieve[start::i] = b"\x00" * ((half - 1 - start) // i + 1)
    return [2] + [2 * i + 1 for i in range(1, half) if sieve[i]]


_SMALL = _primes(1000)
_PRIMORIAL = 1
for _p in _SMALL:
    _PRIMORIAL *= _p
_BASES_64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 2152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 3474749660383:
        bases = (2, 3, 5, 7, 11, 13)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = _BASES_64
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n):
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        x = 0
        ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                step = 128 if r - k > 128 else r - k
                for _ in range(step):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def _factor(n, out):
    if n == 1:
        return
    if n < 1000000:
        # No factor at most 1000 remains, so a leftover below 1000**2 is prime.
        out.append(n)
        return
    if _is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        _factor(root, out)
        _factor(root, out)
        return
    d = _rho(n)
    _factor(d, out)
    _factor(n // d, out)


def solve_one(x):
    factors = []
    n = x
    # One gcd against the primorial of the primes below 1000 finds every
    # distinct small prime factor at once; extraction then only walks the
    # small primes up to the square root of that gcd.
    g = gcd(n, _PRIMORIAL)
    if g > 1:
        for p in _SMALL:
            if p * p > g:
                break
            if g % p == 0:
                while n % p == 0:
                    factors.append(p)
                    n //= p
                g //= p
                if g == 1:
                    break
        if g > 1:
            while n % g == 0:
                factors.append(g)
                n //= g
    if n > 1:
        _factor(n, factors)
    factors.sort()
    return " ".join(map(str, factors))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    data = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry[:-3]
                with open(os.path.join(in_dir, entry), "rb") as fh:
                    data = fh.read()
                break
    except OSError:
        data = None
    if data is None:
        import sys

        data = sys.stdin.buffer.read()
    values = list(map(int, data.split()))
    if not values:
        return
    count = values[0]
    numbers = values[1 : 1 + count]
    cache = {}
    lines = []
    for x in numbers:
        line = cache.get(x)
        if line is None:
            line = solve_one(x)
            cache[x] = line
        lines.append(line)
    text = "\n".join(lines) + "\n"
    if name is None:
        import sys

        sys.stdout.write(text)
    else:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name + ".out"), "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
