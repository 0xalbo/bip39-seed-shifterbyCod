# Seed Shifter · PC

Seed Shifter 2.5.0 is an experimental offline PC tool for practising BIP39 recovery with public examples. You can compare derived addresses, rehearse combining backup shares and check legacy word shifts.

**[Start with B3 Lite](B3/) for offline practice.** It includes the updated recovery checks and leaves out transaction signing and device connections. Use public examples only.

[2,048 English words](#english-word-list) · [Who audited what?](#who-audited-what) · [Testing results](#testing-results) · [Verify the files](#verify-the-files)

| Browse files | What’s included | Latest developer tests | Independent audit | Download |
| --- | --- | --- | --- | --- |
| **[B3 · Lite](B3/)** | Updated recovery, address checks and paper guides, without Wallet Lab | 19/19 passed | Pending | [Lite.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/008531fbd20e5181ddccdbb9f680693e7464503f/B3/Lite.zip) · 2.36 MB |
| [B2 · Classic](B2/) | Earlier recovery interface and Wallet Lab | 15/15 passed | Pending | [Classic.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/008531fbd20e5181ddccdbb9f680693e7464503f/B2/Classic.zip) · 3.52 MB |
| [B4 · Pro](B4/) | Lite’s recovery improvements plus Classic’s Wallet Lab, signing and device controls | 19/19 passed | Pending | [Pro.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/008531fbd20e5181ddccdbb9f680693e7464503f/B4/Pro.zip) · 3.54 MB |

**Offline practice with public examples only.** Keep real recovery words and private keys out of every edition. Leave Wallet Lab closed. Do not sign, connect devices, fund examples or broadcast. Seed shifting is reversible and provides no encryption.

## Open an edition

1. Check the ZIP against a trusted copy of its SHA-256 below. Extract all files to a new local folder outside cloud sync.
2. Disconnect from networks. Open the extracted `index.html` in a clean browser profile without sync or extensions. Check the build number.
3. In **Watch only**, choose **Load public BIP84 example**. Set **Address count** to **2** and choose **Explore addresses**. Expect two receive addresses. Choose **Clear session** when done.

**To compare all three**, select **Code → Download ZIP** in GitHub, extract the repository once and open the top-level [index.html](index.html) offline. Choose **Open B3**, **Open B2** or **Open B4**. The three application folders are ready to use. The ZIP in each folder is a separate copy for individual download.

**To inspect the files**, open a folder above and read its file guide. Look inside `release/` for the HTML and bundled JavaScript. GitHub may shorten the preview of large files. Download them and open them in a text editor for a complete view. These are the distributed application files. The original development source is unavailable.

**For a website**, publish only the top-level `index.html` as UTF-8 HTML on an HTTPS host. It offers three downloads, a comparison and a read-only English word list. It has no wallet forms. Keep the applications offline.

## English word list

Open **BIP39 English word list** on any extracted edition’s opening screen. You can also choose **Word list** on the comparison page. No recovery phrase is needed.

| Numbering | First word | Second word | Last word |
| --- | --- | --- | --- |
| **1–2048** (default) | 1 · abandon | 2 · ability | 2048 · zoo |
| **0–2047** (BIP39 indices) | 0 · abandon | 1 · ability | 2047 · zoo |

Check which numbering your public example uses before entering numbers in **Legacy tools**. A number such as 1 represents a different word in each row. The third option, **Words only**, hides list numbers. Changing the display leaves SeedQR encoding and wallet derivation unchanged.

The developer compared all 2,048 entries with the [BIP39 English list](https://github.com/bitcoin/bips/blob/master/bip-0039/english.txt). The apps include the words locally.

## Testing results

**Current ZIPs · Word list update.** The Codex developer ran 15 tests on each revised ZIP with public examples. These covered the launcher, both numbering systems, every word in order, invalid numbers, resetting the example, signed shifts, standard and compact SeedQR image imports, passphrases, address derivation and Watch only. B3 and B4 each passed four additional tests for address comparisons and printable guides.

**Earlier builds.** The following results come from the previous ZIPs, before the word list update. Those runs included shared baseline and packaging checks. The totals overlap.

| Previous edition and developer result | What the checks covered |
| --- | --- |
| B3 Lite · 87/87 | Address formats, nonconsecutive path pairs, mismatch restrictions, passphrase masking, dice warnings, printed form layout and absence of Wallet Lab. |
| B2 Classic · 66/66 | Build labels, first-run instructions, recovery, address comparisons, share recovery, public wallet examples and offline navigation. |
| B4 Pro · 92/92 | Lite recovery regressions plus five checks of the preserved Classic Wallet Lab code, menus, blank preview, session clearing and Watch only separation. |

During Pro development, a second run with Lite selected passed 92/92. It included the same five Pro-specific checks. The developer also rebuilt all three current PC ZIPs byte for byte under Python 3.12 and 3.13 from the prior distributed files and the word list changes. Each ZIP contains 84 entries, including a checksum manifest and 75 third-party notice files.

The developer used Linux Chromium and intercepted offline pages. Local-file startup was blocked by that environment’s browser policy. Direct Windows startup, real devices, transaction signing, physical printing and human recovery exercises remain unverified.

## Who audited what?

**Fable reviewed the original 2.5.0 PC app and experimental Build 1.** The original came first. B2 Classic, B3 Lite and B4 Pro are later builds based on 2.5.0. Fable’s findings informed Lite and Pro. None of the three downloads has an independent package audit on record.

| Reviewer | Scope and outcome |
| --- | --- |
| Separate Codex AI auditor | Reviewed the original 2.5.0 PC distribution, two development snapshots and the Build 1 ZIP. Checked selected recovery cases and reported conflicting instructions and unclear build labels. The developer revised both in B2 Classic. |
| Fable-labeled AI report | Compared Build 1 with the original PC distribution and listed 23 findings. The report recommended disposable test data only. |
| Second AI report | Compared Build 1 with the original distribution and listed 22 findings. The two reports share a first-round analysis. This report does not identify its model, so attribution to Opus remains unconfirmed. |
| Codex developer | Tested B2 Classic, B3 Lite and B4 Pro. See the individual records for [Lite](B3/README.md#test-and-audit-record), [Classic](B2/README.md#test-and-audit-record) and [Pro](B4/README.md#test-and-audit-record). |

The packages are unsigned. Publisher authenticity and independent human security review remain unverified. No edition is certified for real funds.

## Verify the files

Each edition contains its ZIP, the 84 files inside it, a guide (`README.md`) and Git checkout settings (`.gitattributes`) that preserve the original bytes. The included `SHA256SUMS` covers the other 83 files in the ZIP.

For one downloaded ZIP, run `Get-FileHash .\Lite.zip -Algorithm SHA256` in Windows PowerShell, substituting the filename you downloaded. Compare the value with a separately trusted digest. Stop if it differs. The hashes below detect changes but cannot independently identify the publisher.

```text
cb2576bda862c8c59125207660939f42d66401955bbe388da55a3db0fdaafbe8  B3/Lite.zip
718e6001d42b28b850ab319866693ec9f32e2ad038d344d10d6d0e73a35d864e  B2/Classic.zip
f5791f0c08c63af5069befc463868427243a18e79dd481743c3338eb984077b8  B4/Pro.zip
```

<details>
<summary>Compare all 252 files with the three ZIPs using Python 3</summary>

Run this in Python from the top-level folder of a clean repository download. It compares paths and bytes without running the wallet or extracting the ZIPs again. The only extra files allowed in each folder are the ZIP itself, the file guide and Git checkout settings.

```python
from pathlib import Path
from zipfile import ZipFile

for path in ("B2/Classic.zip", "B3/Lite.zip", "B4/Pro.zip"):
    archive = Path(path)
    folder = archive.parent
    extra = {archive.name, "README.md", ".gitattributes"}
    files = {item.relative_to(folder).as_posix(): item
             for item in folder.rglob("*") if item.is_file()}
    with ZipFile(archive) as z:
        names = z.namelist()
        if len(names) != 84 or len(set(names)) != 84 or set(names) != files.keys() - extra:
            raise ValueError(f"Unexpected file list in {folder}")
        for name in names:
            if z.read(name) != files[name].read_bytes():
                raise ValueError(f"Different contents in {folder}/{name}")
    print(f"{path} matches all 84 files")
```

</details>
