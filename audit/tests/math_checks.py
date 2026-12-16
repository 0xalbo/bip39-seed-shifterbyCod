"""Non-secret statistical model and exact transformation arithmetic only."""

import collections
import math
import random
import unicodedata

from verify_release import checked_root

root = checked_root()
for ed in ["workbench", "expert"]:
    s = (root / f"release/{ed}.html").read_text("utf-8")
    print(
        ed,
        "distribution markers",
        s.count("getRandomValues"),
        s.count("randomUUID"),
        s.count("Math.random("),
    )
    print(
        "device dice token",
        s.count(">=252?null:1+"),
        "exact powers",
        s.count("6n**BigInt"),
    )
for bits, n in [(128, 55), (160, 67), (192, 80), (224, 92), (256, 105)]:
    N = 6**n
    q, r = divmod(N, 2**bits)
    assert q * 2**bits + r == N and 0 <= r < 2**bits
    print(
        "bits, min fair rolls, app rolls, accepted counts per output, reject %, pmax=.2 independent raw lower bound",
        bits,
        math.ceil(bits / math.log2(6)),
        n,
        q,
        round(100 * r / N, 8),
        round(-n * math.log2(0.2), 4),
    )
    assert 2**bits <= 6 ** (n - 5) and 6 ** (n - 6) < 2**bits
assert collections.Counter(i % 6 for i in range(252)) == {k: 42 for k in range(6)}
print("exhaustive ideal byte model 42 preimages per face and 4 rejections")
for a in range(256):
    assert len({a ^ b for b in range(256)}) == 256
assert len({a ^ a for a in range(256)}) == 1
print(
    "8-bit model, independent uniform XOR preserves support, equal input XOR has one output"
)
a, b = "caf\u00e9", "cafe\u0301"
assert a != b and unicodedata.normalize("NFKD", a) == unicodedata.normalize("NFKD", b)
print("NFKD equality confirmed")
for shift in range(2048):
    assert all(((i + shift) % 2048 - shift) % 2048 == i for i in range(2048))
print("legacy arithmetic model 4194304 inversions checked")
# Predictable toy stream for illustrating the limits of a frequency test.
toy = random.Random(100)
freq = collections.Counter(i % 6 for i in toy.randbytes(256000) if i < 252)
avg = sum(freq.values()) / 6
print(
    "illustration only, deterministic non-wallet stream counts",
    sorted(freq.items()),
    "chi2 on 5 df",
    sum((v - avg) ** 2 / avg for v in freq.values()),
)
