# Seed Shifter PC · Experimental Build 2

[Download the standalone ZIP](Seed-Shifter-2.5.0-PC-experimental.2.zip?raw=1) · [SHA-256](Seed-Shifter-2.5.0-PC-experimental.2.zip.sha256) · [Build script](../development/package.py)

**Offline, disposable examples only.** The package is unsigned. Never enter live recovery words or private keys, connect a device, sign or broadcast a transaction.

1. In Windows, choose **Extract All** and use a new folder outside cloud sync.
2. Disconnect from networks and open the extracted **index.html** in a clean browser profile. Keep the entire folder together. No installation or server is needed.
3. Choose **Watch only → Load public BIP84 example**. Set **Address count** to **2**, then choose **Explore addresses**. Expect two receive addresses. Choose **Clear session** afterward.

Look for **Experimental Build 2** on the launcher and each edition. The guides, launcher and edition screens now agree on the exercise. Leave Wallet Lab closed. Signing and device controls remain present and are outside this test. The repository root still opens the original application.

[Build 1](Seed-Shifter-2.5.0-PC-experimental.1.zip) is preserved for comparison only. Its guide conflicts with the first-run restrictions. Do not follow its device or signing steps.

## Verify or rebuild

The ZIP contains [seven application files](../development/BUILD2_SHA256SUMS), all 75 original notice files, a first-run note and an internal checksum list. Its SHA-256 is `f86e4fac626d25f3c102b0d898444e25b92688bc17b352710be0725cf61d4c9b`. Compare it to a separate trusted record. Checksums alone cannot authenticate the publisher.

From the repository root with Python 3.12 or 3.13, run the following commands. The first checks the committed archive against a fresh build. The second writes an identical copy under a new directory.

```sh
python3 -B -m development.package --check
python3 -B -m development.package --output ../seed-shifter-rebuilt
```

The builder fixes file order, timestamps and permissions, and stores entries without compression. It packages the [Build 2 wording changes](../development/build2.py) on top of the reviewed outputs from the pinned PC import. See [test instructions](../development/README.md#reproduce-the-checks) and [outstanding verification](../development/README.md#what-remains).
