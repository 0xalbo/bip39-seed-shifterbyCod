# Ethereum Broadcaster 0.1.0 · Independent Windows review

**HOLD FOR CONFIRMED CORRECTIONS** · Simulation only · PARTIAL

A delayed clipboard response can tell the user that a different result was copied. Fix that specific feedback error before relying on the simulation. No unrequested submission or retry was observed. No key, wallet connection, signature creation, live transfer, provider connection or network lookup was used. This review cannot authorize real funds, physical devices or live delivery.

## Identity and integrity

UTC run 20261220T121225Z · 0xalbo/bip39-seed-shifterbyCod · public repository 1499285542

- Application ec1d05efed367ced2d3050f1ef1539b1bde037ea
- Combined instructions 26c80fbda358634473bb5640781b64de05687bf2
- B4 schema reference 4f197b7e4a10f761404bb6fdd7c198e1f6a76310, R3 audit kit 844d6ba048107c0a997a5b378bcdcd9c1cc4c674
- ZIP SHA-256 b67e76c2b48879c243a9e25089447abcbe87cafc883418eea424e18036761f22
- Manifest SHA-256 a1f17f0f742f22d217dccc7751a207d75ddf7782487c07ece61aa4e78adbeb2d
- Original and rebuilt HTML SHA-256 685fdc504f02c1648cce2fecfaccf4638cc4e2c526eaa9bdfe5a5b28088f929e
- Original and rebuilt notices SHA-256 705779cc963bbe0b20a36b7c18ecb43f19f2d5ae3abfda51ca3fb84534e874ac

All 22 manifest entries, 20 ZIP members, extracted originals and candidate hashes checked before and after. Repository and application files were preserved. No completed earlier run appeared at preflight.

## Results by target

Each cell lists pass / fail / blocked / not run / N/A. Initial records and two targeted follow-ups remain in the evidence. The two additional browser harness stages are documented separately.

| Target | Rows | First | Final |
| --- | ---: | --- | --- |
| Source and suites | 12 | 9/1/2/0/0 | 10/1/1/0/0 |
| Mock transport | 12 | 12/0/0/0/0 | 12/0/0/0/0 |
| Windows Brave | 24 | 0/0/24/0/0 | 0/0/24/0/0 |
| Windows Edge | 24 | 0/0/24/0/0 | 0/0/24/0/0 |
| Total | 72 | 21/1/50/0/0 | 22/1/49/0/0 |

ETH-007 retains the narrow input mismatch. The separate clipboard defect is outside these counts because neither installed browser could be safely exercised. ETH-012 lacks all three specified offline engine builds. ETH-025–048 and ETH-049–072 require physical Windows isolation, including before local controls. Each missing test and its next step is indexed in EVIDENCE.md. No Windows browser pass was inferred from a guest.

## Test boundaries

Windows 11 Pro x64 build 26300, Python 3.13.7, Node 24.24.0 and npm 10.9.0 performed acquisition, independent reference work and cache-only rebuild. Windows had active interfaces. No change was made to host connectivity. Installed Brave and Edge were excluded from this track. No available dedicated disconnected Windows machine or guest with the required browser set was established.

Source and mock transport groups used separate supplemental execution on a fresh diskless Alpine 3.23.8 x64 guest under VMware Workstation 17.5.1 on Windows. There was no virtual NIC, mounted host folder or shared clipboard. The guest required loopback only, zero IPv4 and IPv6 routes and zero network-class PCI devices before each run and rechecked at exit. Node 24.24.0 had fail-closed network shims. Sandbox-enabled Chromium 149.0.7827.53 ran as a non-root user under Playwright 1.63.0. Browser contexts blocked service workers, external routes, sockets and downloads and used offline mode. A preloaded mock accepted only the expected simulated endpoint and sequence. An inert request was refused before controls were exercised. No native fetch fallback was allowed.

The Node parser and mock suites passed 71 and 67 respectively. All 39 adapted Chromium assertions passed. The independent matrix found one boundary mismatch among 249 assertions. Developer records also show 71 and 67, and 39 checks on each of their three engines. Their platforms and driver results supply no missing Windows evidence. No earlier companion build was used as a regression baseline.

## Decisions and next steps

1. **EXTRA-01 · Medium.** After moving to result B, a pending copy for A reported success or denial beside B in 3 of 3 controlled trials. This can misdirect a status check. Tie asynchronous feedback to the current result and most recent request. Recheck the isolated steps under EXTRA-01, particularly ETH-042 and ETH-066.
2. **EXTRA-02 · Low.** One deliberately tiny synthetic legacy input coincided with a protected length. Retain the conservative rejection. Document that limit and preserve both boundary controls. All 18 token projections, the other 11 ETH projections and the neighboring control matched. No evidence of a wrong amount, beneficiary, sender or fee in accepted cases.
3. Complete only the blocked engine and installed-browser evidence in a properly disconnected Windows environment. Retain full request interception. Include live private Narrator, native scaling and keyboard behavior. Do not test a live endpoint. No broad restart is indicated.

There is no separate cosmetic blocker. The checks cannot establish provider availability, CORS, balances, nonce availability, chain state, inclusion, hardware interoperability or the safety of any real transfer. The companion is separate from the offline R3 applications.
