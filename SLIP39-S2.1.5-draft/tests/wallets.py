"""Check the wallets from wallets.mjs, and the example on the recovery cards, with other libraries.

pip install mnemonic==0.21 shamir-mnemonic==0.3.0 embit==0.8.0
python3 tests/wallets.py wallets.json output
"""
import glob, html, json, re, sys
from embit import bip32, script
from embit.networks import NETWORKS
from mnemonic import Mnemonic
from shamir_mnemonic import combine_mnemonics

english = Mnemonic("english"); bad = 0

def address(seed, path="m/84h/0h/0h/0/0"):
    return script.p2wpkh(bip32.HDKey.from_seed(seed).derive(path).to_public()).address(NETWORKS["main"])

wallets = json.load(open(sys.argv[1]))
for w in wallets:
    if w["kind"] == "bip39":
        ok = english.check(w["words"]) and address(english.to_seed(w["words"], "")) == w["address"]
    else:
        parts, at = [], 0
        for need, total in w["groups"]:
            parts.append((need, w["shares"][at:at + total])); at += total
        chosen = [s for need, group in parts[-w["need"]:] for s in group[-need:]]
        ok = address(combine_mnemonics(chosen, w["passphrase"].encode())) == w["address"]
    bad += not ok
print("wallets with the same first address:", len(wallets) - bad, "of", len(wallets))

cards = 0
for path in sorted(glob.glob(sys.argv[2] + "/Seed-Shifter-B[234]-*/release/recovery-card.html")):
    text = html.unescape(re.sub(r"<[^>]+>", "\n", open(path, encoding="utf-8").read()))
    secret = combine_mnemonics(re.findall(r"(alarm penalty academic [a-z ]+)", text), b"")
    seed = english.to_seed(english.to_mnemonic(secret), "")
    want = [address(secret)] + [address(seed, p) for p in ("m/84h/0h/0h/0/0", "m/84h/0h/0h/0/1", "m/84h/0h/0h/1/0")]
    ok = all(a in text for a in want); bad += not ok; cards += 1
    print("card", path.split("/")[-3].split("-")[2], "both routes give the printed addresses:", ok)
sys.exit(1 if bad or not wallets or not cards else 0)
