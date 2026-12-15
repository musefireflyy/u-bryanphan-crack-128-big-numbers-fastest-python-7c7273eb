"""Fast pure-Python factorisation of batches of 64-bit integers.

Strategy: one gcd against the primorial of the primes below 1000 strips
every small factor in a single shot, deterministic Miller-Rabin decides
primality for the remaining cofactor, and Brent's variant of Pollard rho
(with gcd batching) splits whatever composite is left.
"""

import os as _os
from math import gcd as _gcd
from math import isqrt as _isqrt


def _sieve_primes(limit):
    slots = limit // 2
    flags = bytearray(b"\x01") * slots
    for odd in range(3, _isqrt(limit) + 1, 2):
        if flags[odd // 2]:
            first = odd * odd // 2
            flags[first::odd] = b"\x00" * ((slots - 1 - first) // odd + 1)
    return [2] + [2 * idx + 1 for idx in range(1, slots) if flags[idx]]


_SMALL_PRIMES = _sieve_primes(1000)
_PRIMORIAL_PRODUCT = 1
for _prime in _SMALL_PRIMES:
    _PRIMORIAL_PRODUCT *= _prime
_WITNESSES_64BIT = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def _prime_test(value):
    if value < 2:
        return False
    if value % 2 == 0:
        return value == 2
    odd_part = value - 1
    twos = (odd_part & -odd_part).bit_length() - 1
    odd_part >>= twos
    if value < 4759123141:
        witnesses = (2, 7, 61)
    elif value < 2152302898747:
        witnesses = (2, 3, 5, 7, 11)
    elif value < 3474749660383:
        witnesses = (2, 3, 5, 7, 11, 13)
    elif value < 341550071728321:
        witnesses = (2, 3, 5, 7, 11, 13, 17)
    else:
        witnesses = _WITNESSES_64BIT
    for base in witnesses:
        base %= value
        if base == 0:
            continue
        residue = pow(base, odd_part, value)
        if residue == 1 or residue == value - 1:
            continue
        for _round in range(twos - 1):
            residue = residue * residue % value
            if residue == value - 1:
                break
        else:
            return False
    return True


# Brent cycle search with the gcd deferred over blocks of 128 steps:
# one gcd per block instead of one per step is where most of the speed
# comes from on hard semiprimes, at no cost to correctness.
def _pollard_brent(composite):
    if composite % 2 == 0:
        return 2
    increment = 1
    while True:
        tortoise = 0
        hare = 2
        saved = 0
        block = 1
        product = 1
        divisor = 1
        while divisor == 1:
            tortoise = hare
            for _step in range(block):
                hare = (hare * hare + increment) % composite
            offset = 0
            while offset < block and divisor == 1:
                saved = hare
                chunk = 128 if block - offset > 128 else block - offset
                for _step in range(chunk):
                    hare = (hare * hare + increment) % composite
                    product = product * (tortoise - hare) % composite
                divisor = _gcd(product, composite)
                offset += 128
            block <<= 1
        if divisor == composite:
            divisor = 1
            while divisor == 1:
                saved = (saved * saved + increment) % composite
                divisor = _gcd(tortoise - saved, composite)
        if divisor != composite:
            return divisor
        increment += 1


def _collect_factors(remainder, sink):
    if remainder == 1:
        return
    if remainder < 1000000:
        # Every prime factor at most 1000 is already gone, so a leftover
        # below 1000 squared cannot be composite.
        sink.append(remainder)
        return
    if _prime_test(remainder):
        sink.append(remainder)
        return
    root = _isqrt(remainder)
    if root * root == remainder:
        _collect_factors(root, sink)
        _collect_factors(root, sink)
        return
    split = _pollard_brent(remainder)
    _collect_factors(split, sink)
    _collect_factors(remainder // split, sink)


def factor_line(number):
    found = []
    rest = number
    shared = _gcd(rest, _PRIMORIAL_PRODUCT)
    if shared > 1:
        for prime in _SMALL_PRIMES:
            if prime * prime > shared:
                break
            if shared % prime == 0:
                while rest % prime == 0:
                    found.append(prime)
                    rest //= prime
                shared //= prime
                if shared == 1:
                    break
        if shared > 1:
            while rest % shared == 0:
                found.append(shared)
                rest //= shared
    if rest > 1:
        _collect_factors(rest, found)
    found.sort()
    return " ".join(str(item) for item in found)


def run():
    input_dir = _os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = _os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    case_name = None
    payload = None
    try:
        for filename in _os.listdir(input_dir):
            if filename.endswith(".in"):
                case_name = filename[:-3]
                with open(_os.path.join(input_dir, filename), "rb") as handle:
                    payload = handle.read()
                break
    except OSError:
        payload = None
    if payload is None:
        import sys as _sys

        payload = _sys.stdin.buffer.read()
    tokens = [int(token) for token in payload.split()]
    if not tokens:
        return
    wanted = tokens[0]
    batch = tokens[1 : 1 + wanted]
    memo = {}
    rendered = []
    for item in batch:
        cached = memo.get(item)
        if cached is None:
            cached = factor_line(item)
            memo[item] = cached
        rendered.append(cached)
    output_text = "\n".join(rendered) + "\n"
    if case_name is None:
        import sys as _sys

        _sys.stdout.write(output_text)
    else:
        _os.makedirs(output_dir, exist_ok=True)
        with open(_os.path.join(output_dir, case_name + ".out"), "w") as handle:
            handle.write(output_text)


if __name__ == "__main__":
    run()
