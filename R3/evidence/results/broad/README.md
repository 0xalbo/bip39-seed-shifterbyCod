# R3 broad developer results

[Assignment links](assignment-links.csv) connect 306 inherited worksheet rows to the tested Linux controls. They cover 98 B2, 98 B3 and 110 B4 rows, including all 54 original PC rows. See the [driver summary](summary.json) and [reproduction instructions](../../tests/broad/README.md). Independent native Windows testing remains pending.

All 48 packaged driver invocations completed on the first attempt. Each used an isolated copy from the retrieved R3 ZIPs at commit `4f197b7e4a10f761404bb6fdd7c198e1f6a76310`. All before and after comparisons agreed.

| Layout and local lane | Drivers | Named assertions passed |
| --- | ---: | ---: |
| [Combined, Chromium and guarded WebKit](combined-chromium/) | 19 | 10,203 |
| [Combined, Firefox](combined-firefox/) | 17 | 9,631 |
| [Standalone, Chromium](standalone-chromium/) | 8 | 2,900 |
| [Standalone, Firefox](standalone-firefox/) | 4 | 2,228 |
| Total | 48 | 24,962 |

A driver can exercise many cases and each assignment can use several drivers. The table counts only named boolean assertions. The following observations overlap those assertions or are additional controls.

* **Earlier corrections.** The combined PC drivers passed 1,344 checks. Physical and hybrid replacement produced no stale disclosure in 48 trials. The inherited digital checks passed 204 assertions. See the separate R3 disclosure, elapsed timing and focus reports for the wider controls and any first-attempt issues outside this lane.
* **Recovery and Explore.** Each layout passed 4,456 checks and matched all 3,502 independently calculated public path and address pairs. The Classic comparison guidance and both retry rules agreed.
* **Creation and QR.** Combined creation checked all five lengths across 278 examples with 158 deterministic comparisons. The two QR runs checked 108 independently decoded payloads, 108 reimports, 24 legacy decodes and 96 image controls.
* **Split and Combine.** The combined checks included 120 independent reconstructions and 72 independent QR comparisons. The 6,258 assertions include input, dismissal, recovery and clearing observations.
* **Watch and Legacy.** Each combined engine compared 363 public Watch rows and checked the full English list in both numbering modes and words-only mode across all six forms.
* **Launch, guide and privacy controls.** Three engines checked all 19 combined pages. The two principal engines tested all six paper guides in each layout, including A4 and Letter print CSS. Each made 43 combined storage observations and six denied clipboard mock writes. Actual printouts, clipboard behavior and Narrator speech remain unverified.

The [targeted pilot](targeted/) passed 5,142 named assertions on intermediate files. Its [first setup interruption](targeted/initial/setup.json) prevented roll and split from launching until a local path was corrected. An isolated Firefox blank-page probe also stalled inside the workspace sandbox before the packaged run. The pilot and setup probes are excluded from all packaged totals.
