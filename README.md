# Crack 128 Big Numbers: Fastest Python Factorer

Entry for the make.fun bounty "Crack 128 Big Numbers: Fastest Python Factorer":
factor batches of up to 128 integers (each at most 2^62 - 1) into primes in
pure Python, least CPU time wins.

[![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/musefireflyy/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/musefireflyy/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

## Approach

- One gcd against the primorial of the primes below 1000 finds every distinct
  small prime factor at once; extraction only walks small primes up to the
  square root of that gcd.
- Deterministic Miller-Rabin for 64-bit integers, with smaller proven base
  sets below their known thresholds and the seven-base set above them.
- Pollard's rho with Brent's cycle search and gcd batching every 128 steps,
  plus an exact square check so prime squares split immediately.
- Duplicate inputs are answered from a cache.

Reads `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`) and writes `/output/<id>.out`
(or `MAKEFUN_OUTPUT_DIR`), one line of space-separated prime factors per input
number, in non-decreasing order.
