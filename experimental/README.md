# Seed Shifter PC · Experimental build 1

[Download the standalone ZIP](Seed-Shifter-2.5.0-PC-experimental.1.zip?raw=1) · [SHA-256](Seed-Shifter-2.5.0-PC-experimental.1.zip.sha256) · [Build script](../development/package.py)

**Offline, disposable examples only.** The package is unsigned. Never enter live recovery words or private keys, connect a device, sign or broadcast a transaction.

1. In Windows, choose **Extract All** and use a new folder outside cloud sync.
2. Disconnect from networks and open the extracted **index.html** in a clean browser profile. Keep the entire folder together. No installation or server is needed.
3. Choose **Watch only → Load public BIP84 example**. Set **Address count** to **2**, then choose **Explore addresses**. Expect two receive addresses. Choose **Clear session** afterward.

The extracted launcher warns that the build is unsigned. The pages retain the 2.5.0 labels so all seven [reviewed files](../development/REVIEW_SHA256SUMS) match the auditor’s inputs byte for byte. The repository root still opens the original application.

## Verify or rebuild

The ZIP contains those seven files, all 75 original notice files, a first-run note and an internal checksum list. Its SHA-256 is `95754053366b030360b87d50d77a088dd8adb9a84f1a9927e4374d18661027fc`. Compare it to a separate trusted record. Checksums alone cannot authenticate the publisher.

From the repository root with Python 3.12 or 3.13, run the following commands. The first checks the committed archive against a fresh build. The second writes an identical copy under a new directory.

```sh
python3 -B -m development.package --check
python3 -B -m development.package --output ../seed-shifter-rebuilt
```

The builder fixes file order, timestamps and permissions, and stores entries without compression. It packages the reviewed changes against the pinned PC import. See [test instructions](../development/README.md#reproduce-the-checks) and [outstanding verification](../development/README.md#what-remains).
