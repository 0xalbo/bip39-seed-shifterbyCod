"""Public test fixtures for local browser tests. Only writes to a private parent pipe."""
import json
import sys
from mnemonic import Mnemonic
from embit import bip32, script, networks
from eth_keys.datatypes import PublicKey

def public_rows(phrase, passphrase, kind, network="main", count=2, change=0, account=0, start=0):
    root = bip32.HDKey.from_seed(Mnemonic.to_seed(phrase, passphrase))
    rows = []
    for i in range(start, start + count):
        if kind == "evm":
            path = f"m/44'/60'/{account}'/0/{i}"
        elif kind == "evm-account":
            path = f"m/44'/60'/{account+i}'/0/0"
        elif kind == "evm-legacy":
            path = f"m/44'/60'/0'/{i}"
        else:
            path = f"m/{kind}'/{int(network == 'test')}'/{account}'/{change}/{i}"
        public = root.derive(path).to_public()
        if kind.startswith("evm"):
            address = PublicKey.from_compressed_bytes(public.sec()).to_checksum_address()
        else:
            fn = {"44": script.p2pkh, "49": lambda point: script.p2sh(script.p2wpkh(point)),
                  "84": script.p2wpkh, "86": script.p2tr}[kind]
            address = fn(public).address(networks.NETWORKS[network])
        rows.append({"path": path, "address": address})
    return rows

def main():
    dictionary = Mnemonic("english")
    assert len(dictionary.wordlist) == 2048
    samples = {}
    for n in (12, 15, 18, 21, 24):
        phrase = dictionary.to_mnemonic(bytes(n*4//3))
        assert dictionary.check(phrase)
        samples[n] = {"input": phrase, "rows": public_rows(phrase, "", "84", count=5 if n == 12 else 2)}
    # BIP84 official first receiving address, repeated-zero entropy example.
    assert samples[12]["rows"][0]["address"] == "bc1qcr8te4kr609gcawutmrza0j4xv80jy8z306fyu"
    public = samples[12]["input"]
    assert not dictionary.check(" ".join([dictionary.wordlist[0]] * 12))
    data = {"samples": samples, "words": dictionary.wordlist,
            "profiles": {kind: public_rows(public, "", kind)
                         for kind in ("44", "49", "86", "evm", "evm-account", "evm-legacy")},
            "alternate": public_rows(public, "", "84", network="test", start=5, account=1, change=1),
            "passphrase": public_rows(public, "TREZOR", "84"),
            "unicode": public_rows(public, "caf\u00e9", "84")}
    assert data["profiles"]["evm"][0]["address"].lower() == "0x9858effd232b4033e47d90003d41ec34ecaeda94"
    if sys.argv == [sys.argv[0], "--pipe-to-test"] and not sys.stdout.isatty():
        print(json.dumps(data))

if __name__ == "__main__":
    main()
