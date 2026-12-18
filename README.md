# Seed Shifter · PC

Seed Shifter 2.5.0 is an experimental offline PC tool for practising BIP39 recovery with public examples. You can compare derived addresses, rehearse combining backup shares and check legacy word shifts. Start with **Lite** for recovery practice.

[Who audited what?](#who-audited-what) · [Testing results](#testing-results) · [Verify the files](#verify-the-files)

| Browse files | What’s included | Developer tests | Independent audit | Download |
| --- | --- | --- | --- | --- |
| [B2 · Classic](B2/) | Earlier recovery interface and Wallet Lab | 66/66 passed | Pending | [Classic.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/605d5c622870c9a52132e36ca139182c0b5cd924/B2/Classic.zip) · 3.51 MB |
| [B3 · Lite](B3/) | Updated recovery, address checks and paper guides, without Wallet Lab | 87/87 passed | Pending | [Lite.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/605d5c622870c9a52132e36ca139182c0b5cd924/B3/Lite.zip) · 2.35 MB |
| [B4 · Pro](B4/) | Lite’s recovery improvements plus Classic’s Wallet Lab, signing and device controls | 92/92 passed | Pending | [Pro.zip](https://raw.githubusercontent.com/0xalbo/bip39-seed-shifterbyCod/605d5c622870c9a52132e36ca139182c0b5cd924/B4/Pro.zip) · 3.53 MB |

**Offline practice with public examples only.** Keep real recovery words and private keys out of every edition. Leave Wallet Lab closed. Do not sign, connect devices, fund examples or broadcast. Seed shifting is reversible and provides no encryption.

## Open an edition

1. Check the ZIP against a trusted copy of its SHA-256 below. Extract all files to a new local folder outside cloud sync.
2. Disconnect from networks. Open the extracted `index.html` in a clean browser profile without sync or extensions. Check the build number.
3. In **Watch only**, choose **Load public BIP84 example**. Set **Address count** to **2** and choose **Explore addresses**. Expect two receive addresses. Choose **Clear session** when done.

**To compare all three**, select **Code → Download ZIP** in GitHub, extract the repository once and open the top-level [index.html](index.html) offline. Choose **Open B2**, **Open B3** or **Open B4**. The three application folders are ready to use. The ZIP in each folder is a separate copy for individual download.

**To inspect the files**, open a folder above and read its file guide. Look inside `release/` for the HTML and bundled JavaScript. GitHub may shorten the preview of large files. Download them and open them in a text editor for a complete view. These are the distributed application files. The original development source is unavailable.

**For a website**, publish only the top-level `index.html` as UTF-8 HTML on an HTTPS host. It offers three downloads and a comparison. It has no wallet forms. Keep the applications offline.

## Testing results

The Codex developer ran these checks with disposable examples. The totals above come from each build’s development run. They include shared checks of earlier behavior and package integrity. The runs overlap.

| Edition | What the checks covered |
| --- | --- |
| B2 Classic | Build labels, first-run instructions, recovery, address comparisons, share recovery, public wallet examples and offline navigation. |
| B3 Lite | Address formats, nonconsecutive path pairs, mismatch restrictions, passphrase masking, dice warnings, printed form layout and absence of Wallet Lab. |
| B4 Pro | Lite recovery regressions plus five checks of the preserved Classic Wallet Lab code, menus, blank preview, session clearing and Watch only separation. |

During Pro development, a second run with Lite selected passed 92/92. It included the same five Pro-specific checks. All three PC ZIPs rebuilt byte for byte under Python 3.12 and 3.13. Each ZIP contains 84 entries, including a checksum manifest and 75 third-party notice files.

The developer used Linux Chromium and intercepted offline pages. Local-file startup was blocked by that environment’s browser policy. Direct Windows startup, real devices, transaction signing, physical printing and human recovery exercises remain unverified.

## Who audited what?

**Independent review is pending for all three downloads.** The earlier reviews informed these builds. The pass counts above come from developer testing.

| Reviewer | Scope and outcome |
| --- | --- |
| Separate Codex AI auditor | Reviewed the original 2.5.0 PC distribution, two development snapshots and the Build 1 ZIP. Checked selected recovery cases and reported conflicting instructions and unclear build labels. The developer revised both in B2 Classic. |
| Fable-labeled AI report | Compared Build 1 with the original 2.5.0 PC distribution. Its 23 findings informed the recovery changes in Lite and Pro. |
| Second AI report | Compared Build 1 with the original distribution and listed 22 findings. The two reports share a first-round analysis. This report does not identify its model, so attribution to Opus remains unconfirmed. |
| Codex developer | Tested B2 Classic, B3 Lite and B4 Pro. See the individual records for [Classic](B2/README.md#test-and-audit-record), [Lite](B3/README.md#test-and-audit-record) and [Pro](B4/README.md#test-and-audit-record). |

The packages are unsigned. Publisher authenticity and independent human security review remain unverified. No edition is certified for real funds.

## Verify the files

Each edition contains its ZIP, the 84 files inside it, a guide (`README.md`) and Git checkout settings (`.gitattributes`) that preserve the original bytes. The included `SHA256SUMS` covers the other 83 files in the ZIP.

For one downloaded ZIP, run `Get-FileHash .\Pro.zip -Algorithm SHA256` in Windows PowerShell, substituting the filename you downloaded. Compare the value with a separately trusted digest. Stop if it differs. The hashes below detect changes but cannot independently identify the publisher.

```text
f86e4fac626d25f3c102b0d898444e25b92688bc17b352710be0725cf61d4c9b  B2/Classic.zip
35113f6028767a029ef184728012f8c87cc5e6eb0203b91abf7cfd3d2d443c3f  B3/Lite.zip
036bcd94d203c898d5dfe69688fa8deddac9c2efa388be3533f65ba1a989d556  B4/Pro.zip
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
