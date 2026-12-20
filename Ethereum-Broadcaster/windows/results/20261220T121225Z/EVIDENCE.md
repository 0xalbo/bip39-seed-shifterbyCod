# Simulation evidence · Ethereum Broadcaster 0.1.0

Environment and controls are common to the rows below. All provider responses were memory-only. The two Windows groups are blocked throughout.

## ETH-001

Source and suites · Verify repository ID, origin, exact Git parents, unchanged R3 tree, clean checkout and ZIP SHA-256. Discrepancy stops candidate execution.

First PASS. Public repository ID, remote, ancestry, unchanged R3, clean tree and ZIP agree.

Read GitHub metadata and compared the HTTPS origin and both full object IDs in an independent checkout. The prompt is the application’s child. Compared the R3 paths with the R3 handoff, checked for existing submissions and rechecked clean status after testing.

## ETH-002

Source and suites · Verify manifest digest and each file, unique safe 20 ZIP members, extracted bytes and HTML. Repeat after the tests.

First PASS. 22 manifest entries and 20 extracted members matched before and after.

Used independent digest and ZIP checks plus the supplied verifier. Required unique names without case collisions, absolute paths, traversal, reserved components, links or CRC failures. Checked each extracted member against the archive and checkout. Original directory retained, rebuild separate. A local text reader later needed explicit UTF-8 for HTML analysis, see ETH-005.

## ETH-003

Source and suites · Review build, lockfile integrity, dependency versions, license notices, tests and approved tool provenance. Flag missing or dynamic downloads.

First PASS. Reviewed dependency pins, notices, build and test code. Browser binaries remain a separate gap.

Lock review found 38 registry resolutions with integrity values. Runtime declares EthereumJS common, transaction and utility 10.1.3, RLP 10.1.3, Noble curves 2.5.0, hashes 2.5.0 and jsQR 1.4.0. Checked bundled notices. Staged cache using npm with lifecycle scripts, audit and funding disabled. Build uses local esbuild 0.28.2. Checked the Windows Node binary signature and digest. No observed dynamic application dependency fetch. This does not authenticate every transitive source.

## ETH-004

Source and suites · Rebuild from the lockfile offline in an isolated copy. Compare HTML and NOTICES.txt byte for byte and report both SHA-256 values.

First PASS. Offline installation and build returned zero. Both output files match exactly.

Used the staged cache and lock with npm ci offline and lifecycle scripts disabled, then the reviewed build in a disposable Windows copy. Compared both outputs against original ZIP contents. Hashes appear in the report. Host networking remained available to Windows, so this is evidence of cache-only installation and build reproducibility. All application interactions ran separately inside the disconnected guest.

## ETH-005

Source and suites · Inspect bundled and source data flows. Recompute script/style CSP hashes, check network allowlist, external resources, frames, service workers, analytics and dynamic execution.

First BLOCKED. Repeat PASS. Initial local HTML read used the wrong Windows text encoding. Byte checks had succeeded.

First tooling exception occurred in text decoding. Reopened the same file using strict UTF-8. One inline script and one style block matched their CSP SHA-256 entries. No external resource attributes. Reviewed source and corresponding bundle for frames, storage, dynamic script execution, service workers, measurement beacons and communication. The two fixed PublicNode HTTPS routes are allowed for deliberate confirmation. Local file framing has a separate top-level guard. No unexpected network path found.

## ETH-006

Source and suites · Read B4 Pro R3 final export code. Compare exact JSON shape, legacy and type 2 metadata, signed QR and hex against synthetic fixtures. Distinguish helper files and device responses. No signing.

First PASS. B4 final export and synthetic shape agree for legacy and type 2.

Inspected B4 Expert and Workbench R3 export handling statically. The final QR and raw text convey serialized hex. The final JSON has rawTransaction and tx. Checked nonce, gasPrice, maxFeePerGas, maxPriorityFeePerGas, gas, to, value, input, v, r, s and hash. Legacy leaves both caps null. Typed gasPrice mirrors the cap. A helper or intermediate device signature lacks the final data. No signing or device operation.

## ETH-007

Source and suites · Compare decoded mainnet and Sepolia legacy and type 2 fields with an independent offline library. Check full hash, sender, chain, recipient, nonce, units and maximum total from the same synthetic bytes.

First FAIL. Repeat FAIL. 11 of 12 ETH comparisons matched. A minimal 32-byte legacy fixture was refused. Same refusal on repeat.

Independently serialized two chains by two encodings and three numeric cases with Python RLP 5.0.0. Used eth-account 0.14.0 recovery, eth-utils 6.0.0 checksum formatting and Keccak, exact decimal arithmetic and full-field digests. Compared frozen raw and JSON reviews in the guest. Confirmed values from one smallest unit through the ETH maximum, nonce ceiling and gas-price limits across accepted controls. First series returned one failed comparison. Repeated the identical short input and recorded its hash-size rejection. A nearby 34-byte case with a larger price matched on both paths. The failed case is retained. See EXTRA-02.

## ETH-008

Source and suites · Compare token selector, beneficiary, contract, amount and fee independently for mainnet USDC, USDT and DAI. Check 6 and 18 decimal precision, one unit and large integers.

First PASS. All 18 token projections matched raw and JSON.

Independently computed the selector, ABI beneficiary and quantity, contract, recovered sender, chain, nonce, fee, gas, hash and amount. Three mainnet assets × smallest unit, fractional and large integer × two gas bounds. USDC and USDT use six decimals and DAI uses eighteen. Checked exact complete fields, including the separate token and ETH components. Three UI summary and confirmation controls also matched.

## ETH-009

Source and suites · Check rejection for unsigned, unprotected, malformed, truncated, trailing, unsupported chain, type or access list and invalid signature fields. No stale result.

First PASS. Unsigned, malformed and unsupported inputs were refused.

Review and independent negative matrix covered empty, truncated, trailing, non-hex, wrong type, unprotected legacy, unsupported chain, malformed access list, zero components and invalid parity. Parser suite included high signature component and nonempty access controls. The pure decoder either produced a fresh immutable review or threw. Error feedback cleared the input in the isolated browser controls.

## ETH-010

Source and suites · Check contract creation, reserved recipients, unsupported tokens, approval data, unknown calls, nonzero token ETH, bad padding, gas, fee, tip, value and nonce boundaries against R3.

First PASS. Recipient, token, call, amount, nonce, fee, tip and gas boundary controls held.

Checked creation, low reserved and known token recipients, unknown contract, approval selector, padding, token with ETH, unsupported chain or format and zero token quantity. Checked ETH gas 21,000 and token gas 35,000 through 250,000 including neighbors, positive ETH up to one unit of ETH, maximum price 100 gwei, priority over maximum and nonce ceiling. Across ETH-009 and ETH-010 plus text limits, 39 independent assertions passed.

## ETH-011

Source and suites · Check ambiguous, duplicate, missing, extra or contradictory JSON metadata including every declared field, encoding errors and size boundaries. Signed bytes must control the review.

First PASS. All 94 metadata and import assertions passed.

Independently omitted, contradicted and duplicated each of 12 fields for both formats. Added duplicate outer names, escaped names, missing and extra members. Checked file suffix, empty, invalid UTF-8, image type, magic bytes, oversized image, and text at 8,192 and 8,193. The JSON comparison uses the decoded bytes as authority. This evidence covers parser and file controls. Installed Windows pickers remain open.

## ETH-012

Source and suites · Run the reviewed Node parser suite and three Playwright engine suites with guards. Record actual versions and counts separately. Confirm no live request, console error or unexpected download.

First BLOCKED. Node parser 71 of 71. One adapted Chromium suite passed 39 of 39. Pinned three-engine set unavailable offline.

Executed reviewed parser suite in the diskless guest, exit 0. Guarded Playwright 1.63.0 ran all 39 Chromium assertions with Alpine Chromium 149.0.7827.53 and the identical rebuilt HTML. Used explicit sandboxed executable and stricter preloaded mocks. No unexpected route, download, page or console error during that suite. Separate JPEG preparation initially triggered a console error, see EXTRA-03. No matched offline three-engine installation. Pinned Chromium, WebKit and Firefox remain required.

## ETH-013

Mock transport · Run the reviewed Node transport suite. Inspect both network routes and expected method, params, host, redirect, credential, referrer and caching policies. Report actual counts.

First PASS. Node transport 67 of 67, exit zero. Both endpoint policies matched.

Executed the reviewed transport suite in isolation, zero skipped. Independently checked each request in memory for the expected fixed host, POST, JSON content type and exact JSON-RPC envelope. Verified no-store, omitted credentials, redirect error and no referrer. Browser and transport simulations were separate.

## ETH-014

Mock transport · Deny incomplete or unsupported reviews before any request. Demonstrate the mock blocks unexpected calls and has no fallback to native fetch.

First PASS. Five incomplete or unsupported review controls produced no request. Inert probes refused.

Before any confirmation, denied an inert probe using the preloaded mock. No pass-through. Node network APIs were disabled, and the browser used a separate page-level mock and request guard. Invalid review tests covered missing data, hash and network. The internal transport depends on its caller for a fully validated review.

## ETH-015

Mock transport · For each allowed network, the first and only preflight RPC must be eth_chainId without raw data, routed by the signed chain alone.

First PASS. Both chain encodings selected only their respective fixed network routes.

Every simulated sequence began with exactly one eth_chainId call with empty params, ID 1 and no serialized review data. The chain was taken from the decoded fixture. Verified both hosts with exact comparisons.

## ETH-016

Mock transport · Wrong or unavailable chain, timeout before submission, bad ID, version or result must block the second call and explain that bytes were withheld.

First PASS. Preflight failures withheld the second call.

Tested wrong chain, missing or bad reply, incorrect ID, error with result, version, stream interruption and genuine abort at the first stage. Exactly one mock call and blocked outcome. The original HTML simulation explicitly indicated that the bytes were withheld.

## ETH-017

Mock transport · For both chains verify exactly one eth_sendRawTransaction call with the reviewed bytes only after successful chain check and consent. No alternative endpoint or retries.

First PASS. Exactly one mock send followed each successful preflight and explicit UI confirmation.

Compared method eth_sendRawTransaction, ID 2, only the reviewed input in params and same host. Simulated both routes. No network, fallback, replay or automatic retries. Unchecked controls and inexact mainnet text stayed disabled.

## ETH-018

Mock transport · Match the returned hash to the local hash. Confirm the UI distinguishes submission from a mined transfer and never polls for inclusion.

First PASS. Full hash match produced a submitted state with no mining claim or polling.

Confirmed correct return comparison on both routes. UI described inclusion as pending or unknown and required independent checking. Exactly two in-memory calls per successful sequence, even during repeated activation.

## ETH-019

Mock transport · After simulated send, return a different hash, null, bad ID, incompatible version, error and conflicting result. Show uncertainty, preserve the original hash and never retry.

First PASS. Invalid post-send responses were uncertain. Local result hash remained visible.

Mismatched hash, null, ID, version, RPC error and conflicting result each stopped after two calls. Inspected the status mapping. Mismatch and interruption UI controls kept the original reference and provided independent checking advice.

## ETH-020

Mock transport · Simulate failed HTTP status, redirect, partial response, empty body, network rejection and invalid JSON in each phase. Distinguish blocked from uncertain.

First PASS. Both phases distinguished preflight failure from uncertain outcome.

HTTP failure, redirected result, short or absent body, interrupted stream, invalid JSON and thrown rejection tested in each phase on both routes. Checked blocked or unknown and exact call count. No retries.

## ETH-021

Mock transport · Exercise simulated response streams at and above 16384 bytes with split multibyte characters, invalid UTF-8 and interrupted reads. Check bounded behavior and cancellation.

First PASS. 16,384 bytes accepted and 16,385 canceled. Split multibyte characters decoded correctly.

Fed byte streams split inside a three-byte character at each phase. Over-limit reads triggered abort. Invalid UTF-8 and disrupted readers failed closed before simulated delivery or gave uncertainty after it. No unbounded read observed.

## ETH-022

Mock transport · Use abort-aware mock stalls before headers and mid-body for each phase. Measure the 15 second deadline with a real clock. Distinguish from immediately throwing an AbortError.

First PASS. Real abort-aware delays stopped after 15.006 to 15.010 seconds.

Four concurrent real clocks with no synthetic timer. Preflight header 15,009 ms and mid-body 15,010 ms. Second phase header 15,008 ms and mid-body 15,006 ms. Each observed the abort signal. One mock request for blocked, two for uncertain. No immediate-throw substitute.

## ETH-023

Mock transport · Simulate concurrent confirmation, repeated activation and delayed resolution. Verify at most one send, no user edits while pending and no later stale status.

First PASS. Two delayed confirmations resisted repeated activation and edit attempts.

In original HTML under the isolated Chromium engine, issued six rapid activations and another four while awaiting the second response. Tried restart and edit during the pending state. Both chains kept the same hash and hid edits until completion. Exactly two mock calls per case. Restart cleared consent. Distinct clipboard race after completion under EXTRA-01.

## ETH-024

Mock transport · Inspect all observed requests in memory for both phases and the entire example. Check zero third-party reads, leakage to logs, retries, extra methods and background calls.

First PASS. No additional mock method, page route, socket, download or retry observed.

Independent transport matrix covered 72 scenarios and 112 in-memory requests. The 249-assertion run included one parser discrepancy in ETH-007. All transport assertions passed. Browser mock required exact host and sequence, denied unexpected requests and never invoked native fetch. Example before and after a simulated attempt added zero calls. The status refers to simulation and restart still disclosed earlier activity. No app logging or telemetry identified in source. No provider behavior inferred.

## ETH-025

Windows Brave · Open the pinned standalone HTML via file URL in a clean profile. Check startup, default theme, offline availability, guide, notices and local failure messaging.

First BLOCKED. No disconnected Windows environment for Windows Brave. Original local HTML and rebuilt start, help, theme and notice controls observed in the guest. Windows first load and failure state still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Original local HTML and rebuilt start, help, theme and notice controls observed in the guest. Windows first load and failure state still open.

## ETH-026

Windows Brave · Prove isolation before testing any confirmation. Block all external traffic and sockets, intercept fetch before load with a strict mock and verify an inert unexpected request is refused.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest had no NIC and rejected an inert request. Windows host had active interfaces and lacks a separately isolated Windows test guest.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest had no NIC and rejected an inert request. Windows host had active interfaces and lacks a separately isolated Windows test guest.

## ETH-027

Windows Brave · Complete Try example including cancel and restart. Check fictional labels, no signed payload, no requests and no implication of a real transfer.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest demo completed, canceled and restarted without a request. The example has no serialized payload.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest demo completed, canceled and restarted without a request. The example has no serialized payload.

## ETH-028

Windows Brave · Compare valid synthetic raw hex, TXT and B4-shaped JSON. Verify matching review details and absence of requests during local review.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest parser, raw and JSON reviews matched accepted projections. File bounds were tested separately.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest parser, raw and JSON reviews matched accepted projections. File bounds were tested separately.

## ETH-029

Windows Brave · Use local synthetic final QR as PNG and JPEG. Compare full review to raw. Reject partial device response, hash-only, unreadable and unsupported images.

First BLOCKED. No disconnected Windows environment for Windows Brave. PNG and JPEG guest controls passed. Windows image selection and its full negative matrix remain open. See EXTRA-03.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. PNG and JPEG guest controls passed. Windows image selection and its full negative matrix remain open. See EXTRA-03.

## ETH-030

Windows Brave · Exercise empty, wrong extension, wrong type, invalid UTF-8 and bounded oversized files, text and images. Verify clear feedback, no request and clean retry.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest file and import rejection controls under ETH-011. No Windows picker or retry evidence.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest file and import rejection controls under ETH-011. No Windows picker or retry evidence.

## ETH-031

Windows Brave · Reject malformed text and metadata conflicts after a valid review. Check input clearing, stale consent, focus and successful retry.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest invalid review cleared the field. Full Windows recovery and focus sequence pending.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest invalid review cleared the field. Full Windows recovery and focus sequence pending.

## ETH-032

Windows Brave · Delay local file and image reads. Edit, clear, select competing inputs and leave the page. Only current intent may produce a review.

First BLOCKED. No disconnected Windows environment for Windows Brave. A guest delayed file read lost to a newer edit. Competing image and page exit sequence still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. A guest delayed file read lost to a newer edit. Competing image and page exit sequence still open.

## ETH-033

Windows Brave · Verify full ETH sender, recipient, nonce, chain, type, amount, gas, maximum fee, maximum total and hash with reference values at high precision.

First BLOCKED. No disconnected Windows environment for Windows Brave. See ETH-007 for exact field comparisons and the length exclusion. Windows visual precision still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. See ETH-007 for exact field comparisons and the length exclusion. Windows visual precision still open.

## ETH-034

Windows Brave · Verify all three token labels, decimals, beneficiary versus contract, maximum ETH fee and combined total. Compare review and final confirmation.

First BLOCKED. No disconnected Windows environment for Windows Brave. Three guest token summaries and confirmations matched. The final confirmation repeats the beneficiary and combined amount. The review identifies the contract.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Three guest token summaries and confirmations matched. The final confirmation repeats the beneficiary and combined amount. The review identifies the contract.

## ETH-035

Windows Brave · Verify distinct simulation, mainnet and Sepolia labels, endpoint, IP disclosure, irreversibility and real-funds warning before any confirmation.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest mainnet, test and example labels observed. Source discloses provider, IP and irreversibility on the review and confirmation path.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest mainnet, test and example labels observed. Source discloses provider, IP and irreversibility on the review and confirmation path.

## ETH-036

Windows Brave · Check unchecked gating, exact MAINNET including case and whitespace, no carryover after Escape, cancel, edit or restart, and separate Sepolia consent.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest rejected lowercase, mixed case and leading or trailing whitespace. Escape cleared keyword and submit permission. Same-review comparison checkbox can remain checked. Edit and restart cleared it.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest rejected lowercase, mixed case and leading or trailing whitespace. Escape cleared keyword and submit permission. Same-review comparison checkbox can remain checked. Edit and restart cleared it.

## ETH-037

Windows Brave · Check keyboard Enter, Space, repeated clicks, rapid cancel and reopen. No accidental or duplicate submission. Use mocks throughout.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest repeated click and controlled delay passed. Physical keyboard and rapid cancel combinations remain open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest repeated click and controlled delay passed. Physical keyboard and rapid cancel combinations remain open.

## ETH-038

Windows Brave · Check hidden document and framed view handling with safe local controls. No send from hidden or embedded contexts. Distinguish browser framing restrictions.

First BLOCKED. No disconnected Windows environment for Windows Brave. Source checks hidden and top-level state. Native framing and foreground changes unobserved.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Source checks hidden and top-level state. Native framing and foreground changes unobserved.

## ETH-039

Windows Brave · Test mocked wrong chain, matching response and mismatched hash through UI. Check exact call counts and no inclusion guarantee or automatic retry.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest mismatch, success and wrong-network outcomes matched exact call counts. See ETH-016 through ETH-019.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest mismatch, success and wrong-network outcomes matched exact call counts. See ETH-016 through ETH-019.

## ETH-040

Windows Brave · Check simulated timeout and interrupted response while pending. Verify visible original hash, recovery advice, no resend and safe restart.

First BLOCKED. No disconnected Windows environment for Windows Brave. Real transport aborts and guest interrupted reply checked separately. Windows timed screen still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Real transport aborts and guest interrupted reply checked separately. Windows timed screen still open.

## ETH-041

Windows Brave · Test Back, Forward, pagehide, page restore and reload from import, review, confirmation, pending and outcome. No stale authorization or replay.

First BLOCKED. No disconnected Windows environment for Windows Brave. Page lifecycle guards reviewed. Pending navigation, browser restore and history matrix unverified.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Page lifecycle guards reviewed. Pending navigation, browser restore and history matrix unverified.

## ETH-042

Windows Brave · Test hash copy with a mock clipboard, permission denial and delayed resolution from a prior result. Check correct feedback for the active screen and no automatic writes.

First BLOCKED. No disconnected Windows environment for Windows Brave. Confirmed incorrect feedback in guest. See EXTRA-01. Do not assume an installed browser result.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Confirmed incorrect feedback in guest. See EXTRA-01. Do not assume an installed browser result.

## ETH-043

Windows Brave · Run Try example after a simulated network attempt. Check scope of request history messages, clear old data and ensure no further requests.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest simulation added zero requests. Restart retained the earlier request warning.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest simulation added zero requests. Restart retained the earlier request warning.

## ETH-044

Windows Brave · Inspect local storage, IndexedDB, caches, history, URL, console, generated files and page residue after reset. Separate browser-managed traces from application retention.

First BLOCKED. No disconnected Windows environment for Windows Brave. Source and guest reset reviewed. Windows browser-managed traces, logs and disk state remain unverified.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Source and guest reset reviewed. Windows browser-managed traces, logs and disk state remain unverified.

## ETH-045

Windows Brave · Check tab order, visible focus, Escape, dialog containment and focus return. All import and review controls must work without a mouse.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest Escape controls supplied limited evidence. Full native keyboard traversal and focus return unavailable.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest Escape controls supplied limited evidence. Full native keyboard traversal and focus return unavailable.

## ETH-046

Windows Brave · Use Windows Narrator for labels, pending status, warnings, errors, addresses, fees, dialog and final outcome. Document speech limitations without quoting payloads.

First BLOCKED. No disconnected Windows environment for Windows Brave. Live private Windows Narrator voice required in addition to the isolation condition.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Live private Windows Narrator voice required in addition to the isolation condition.

## ETH-047

Windows Brave · Check dark and light themes, Windows contrast themes and 100, 125 and 150 percent display scaling. Verify legible warnings and disabled controls.

First BLOCKED. No disconnected Windows environment for Windows Brave. Actual Windows 100, 125 and 150 percent and contrast settings required in an isolated session.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Actual Windows 100, 125 and 150 percent and contrast settings required in an isolated session.

## ETH-048

Windows Brave · Check 320, 390, 768 and 1280 CSS pixel widths, 200 and 400 percent zoom, scrolling on short screens, full addresses, hash wrapping and reachable dialog actions.

First BLOCKED. No disconnected Windows environment for Windows Brave. Guest sampled widths and confirmation at 320. Windows browser zoom, short screen and wrapping remain open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest sampled widths and confirmation at 320. Windows browser zoom, short screen and wrapping remain open.

## ETH-049

Windows Edge · Open the pinned standalone HTML via file URL in a clean profile. Check startup, default theme, offline availability, guide, notices and local failure messaging.

First BLOCKED. No disconnected Windows environment for Windows Edge. Original local HTML and rebuilt start, help, theme and notice controls observed in the guest. Windows first load and failure state still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Original local HTML and rebuilt start, help, theme and notice controls observed in the guest. Windows first load and failure state still open.

## ETH-050

Windows Edge · Prove isolation before testing any confirmation. Block all external traffic and sockets, intercept fetch before load with a strict mock and verify an inert unexpected request is refused.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest had no NIC and rejected an inert request. Windows host had active interfaces and lacks a separately isolated Windows test guest.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest had no NIC and rejected an inert request. Windows host had active interfaces and lacks a separately isolated Windows test guest.

## ETH-051

Windows Edge · Complete Try example including cancel and restart. Check fictional labels, no signed payload, no requests and no implication of a real transfer.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest demo completed, canceled and restarted without a request. The example has no serialized payload.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest demo completed, canceled and restarted without a request. The example has no serialized payload.

## ETH-052

Windows Edge · Compare valid synthetic raw hex, TXT and B4-shaped JSON. Verify matching review details and absence of requests during local review.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest parser, raw and JSON reviews matched accepted projections. File bounds were tested separately.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest parser, raw and JSON reviews matched accepted projections. File bounds were tested separately.

## ETH-053

Windows Edge · Use local synthetic final QR as PNG and JPEG. Compare full review to raw. Reject partial device response, hash-only, unreadable and unsupported images.

First BLOCKED. No disconnected Windows environment for Windows Edge. PNG and JPEG guest controls passed. Windows image selection and its full negative matrix remain open. See EXTRA-03.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. PNG and JPEG guest controls passed. Windows image selection and its full negative matrix remain open. See EXTRA-03.

## ETH-054

Windows Edge · Exercise empty, wrong extension, wrong type, invalid UTF-8 and bounded oversized files, text and images. Verify clear feedback, no request and clean retry.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest file and import rejection controls under ETH-011. No Windows picker or retry evidence.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest file and import rejection controls under ETH-011. No Windows picker or retry evidence.

## ETH-055

Windows Edge · Reject malformed text and metadata conflicts after a valid review. Check input clearing, stale consent, focus and successful retry.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest invalid review cleared the field. Full Windows recovery and focus sequence pending.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest invalid review cleared the field. Full Windows recovery and focus sequence pending.

## ETH-056

Windows Edge · Delay local file and image reads. Edit, clear, select competing inputs and leave the page. Only current intent may produce a review.

First BLOCKED. No disconnected Windows environment for Windows Edge. A guest delayed file read lost to a newer edit. Competing image and page exit sequence still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. A guest delayed file read lost to a newer edit. Competing image and page exit sequence still open.

## ETH-057

Windows Edge · Verify full ETH sender, recipient, nonce, chain, type, amount, gas, maximum fee, maximum total and hash with reference values at high precision.

First BLOCKED. No disconnected Windows environment for Windows Edge. See ETH-007 for exact field comparisons and the length exclusion. Windows visual precision still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. See ETH-007 for exact field comparisons and the length exclusion. Windows visual precision still open.

## ETH-058

Windows Edge · Verify all three token labels, decimals, beneficiary versus contract, maximum ETH fee and combined total. Compare review and final confirmation.

First BLOCKED. No disconnected Windows environment for Windows Edge. Three guest token summaries and confirmations matched. The final confirmation repeats the beneficiary and combined amount. The review identifies the contract.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Three guest token summaries and confirmations matched. The final confirmation repeats the beneficiary and combined amount. The review identifies the contract.

## ETH-059

Windows Edge · Verify distinct simulation, mainnet and Sepolia labels, endpoint, IP disclosure, irreversibility and real-funds warning before any confirmation.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest mainnet, test and example labels observed. Source discloses provider, IP and irreversibility on the review and confirmation path.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest mainnet, test and example labels observed. Source discloses provider, IP and irreversibility on the review and confirmation path.

## ETH-060

Windows Edge · Check unchecked gating, exact MAINNET including case and whitespace, no carryover after Escape, cancel, edit or restart, and separate Sepolia consent.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest rejected lowercase, mixed case and leading or trailing whitespace. Escape cleared keyword and submit permission. Same-review comparison checkbox can remain checked. Edit and restart cleared it.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest rejected lowercase, mixed case and leading or trailing whitespace. Escape cleared keyword and submit permission. Same-review comparison checkbox can remain checked. Edit and restart cleared it.

## ETH-061

Windows Edge · Check keyboard Enter, Space, repeated clicks, rapid cancel and reopen. No accidental or duplicate submission. Use mocks throughout.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest repeated click and controlled delay passed. Physical keyboard and rapid cancel combinations remain open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest repeated click and controlled delay passed. Physical keyboard and rapid cancel combinations remain open.

## ETH-062

Windows Edge · Check hidden document and framed view handling with safe local controls. No send from hidden or embedded contexts. Distinguish browser framing restrictions.

First BLOCKED. No disconnected Windows environment for Windows Edge. Source checks hidden and top-level state. Native framing and foreground changes unobserved.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Source checks hidden and top-level state. Native framing and foreground changes unobserved.

## ETH-063

Windows Edge · Test mocked wrong chain, matching response and mismatched hash through UI. Check exact call counts and no inclusion guarantee or automatic retry.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest mismatch, success and wrong-network outcomes matched exact call counts. See ETH-016 through ETH-019.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest mismatch, success and wrong-network outcomes matched exact call counts. See ETH-016 through ETH-019.

## ETH-064

Windows Edge · Check simulated timeout and interrupted response while pending. Verify visible original hash, recovery advice, no resend and safe restart.

First BLOCKED. No disconnected Windows environment for Windows Edge. Real transport aborts and guest interrupted reply checked separately. Windows timed screen still open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Real transport aborts and guest interrupted reply checked separately. Windows timed screen still open.

## ETH-065

Windows Edge · Test Back, Forward, pagehide, page restore and reload from import, review, confirmation, pending and outcome. No stale authorization or replay.

First BLOCKED. No disconnected Windows environment for Windows Edge. Page lifecycle guards reviewed. Pending navigation, browser restore and history matrix unverified.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Page lifecycle guards reviewed. Pending navigation, browser restore and history matrix unverified.

## ETH-066

Windows Edge · Test hash copy with a mock clipboard, permission denial and delayed resolution from a prior result. Check correct feedback for the active screen and no automatic writes.

First BLOCKED. No disconnected Windows environment for Windows Edge. Confirmed incorrect feedback in guest. See EXTRA-01. Do not assume an installed browser result.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Confirmed incorrect feedback in guest. See EXTRA-01. Do not assume an installed browser result.

## ETH-067

Windows Edge · Run Try example after a simulated network attempt. Check scope of request history messages, clear old data and ensure no further requests.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest simulation added zero requests. Restart retained the earlier request warning.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest simulation added zero requests. Restart retained the earlier request warning.

## ETH-068

Windows Edge · Inspect local storage, IndexedDB, caches, history, URL, console, generated files and page residue after reset. Separate browser-managed traces from application retention.

First BLOCKED. No disconnected Windows environment for Windows Edge. Source and guest reset reviewed. Windows browser-managed traces, logs and disk state remain unverified.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Source and guest reset reviewed. Windows browser-managed traces, logs and disk state remain unverified.

## ETH-069

Windows Edge · Check tab order, visible focus, Escape, dialog containment and focus return. All import and review controls must work without a mouse.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest Escape controls supplied limited evidence. Full native keyboard traversal and focus return unavailable.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest Escape controls supplied limited evidence. Full native keyboard traversal and focus return unavailable.

## ETH-070

Windows Edge · Use Windows Narrator for labels, pending status, warnings, errors, addresses, fees, dialog and final outcome. Document speech limitations without quoting payloads.

First BLOCKED. No disconnected Windows environment for Windows Edge. Live private Windows Narrator voice required in addition to the isolation condition.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Live private Windows Narrator voice required in addition to the isolation condition.

## ETH-071

Windows Edge · Check dark and light themes, Windows contrast themes and 100, 125 and 150 percent display scaling. Verify legible warnings and disabled controls.

First BLOCKED. No disconnected Windows environment for Windows Edge. Actual Windows 100, 125 and 150 percent and contrast settings required in an isolated session.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Actual Windows 100, 125 and 150 percent and contrast settings required in an isolated session.

## ETH-072

Windows Edge · Check 320, 390, 768 and 1280 CSS pixel widths, 200 and 400 percent zoom, scrolling on short screens, full addresses, hash wrapping and reachable dialog actions.

First BLOCKED. No disconnected Windows environment for Windows Edge. Guest sampled widths and confirmation at 320. Windows browser zoom, short screen and wrapping remain open.

No installed-browser run started. Repeat this assignment only inside an externally disconnected Windows environment with an inert denial check and in-memory mocks installed before navigation. Guest sampled widths and confirmation at 320. Windows browser zoom, short screen and wrapping remain open.

## EXTRA-01

Medium · Incorrect result-specific clipboard feedback in 0.1.0. Reproduced in original HTML under isolated Chromium. Applies to the common handler. Windows frequency remains unknown. See ETH-042 and ETH-066.

1. Under the double guard, complete a hypothetical result A and click Copy with the clipboard promise held. Never use the operating system clipboard.
2. Choose another review. In two trials let result B finish with a mocked wrong network before resolving the prior copy. Verify that the current hash differs and no copy was requested for B. Resolve A once successfully, once with denial.
3. In a third trial resolve success on the reset screen before loading B. Check B again after 150 ms.

All three showed feedback belonging to A next to B. The two successes indicated that the hash had been copied. The rejection advised manual copying. Ordinary immediate permission failure and success worked. No silent copy, hash alteration, second provider attempt or loss was observed. A person verifying the outcome might consult a different record. The try and catch paths in the copyhash handler update a shared label unconditionally.

Bind both completions to the current result and latest copy attempt. Invalidate on reset, navigation, replacement and a newer request. Clear feedback at each result change. Explain that a completed external write cannot be withdrawn. Test both completion orders, success, denial, restart, a new result with identical hash, a different result and repeated clicks. Keep real clipboard reads and transfers out of the test.

## EXTRA-02

Low · Synthetic compatibility boundary in 0.1.0. ETH-007. The independent decoder interpreted a 32-byte chain-protected legacy mainnet fixture with minimal values and invented signature components. The application classified it as possible hash material twice in two attempts. It refused review before presenting any amounts. An adjacent 34-byte comparison with a larger price passed both formats. The application intentionally excludes hash and signature lengths. This observation does not establish a rejected ordinary B4 export or a live valid transfer. Preserve the guard. Document the exclusion, keep this synthetic negative test and use ordinary-width fixtures for the positive matrix.

## EXTRA-03

Supplemental UI harness. The guest first passed a non-root, sandboxed launch probe. The adapted 39-check suite ran against the identical rebuild. During a later supplemental JPEG preparation step the driver tried to decode a data image URL inside the original document. The console recorded one error at the driver image decode before import. The isolated follow-up used an in-memory bitmap and canvas instead, keeping the policy intact. The JPEG produced the expected summary. Original HTML controls completed with zero page errors, console errors, unexpected routes or extra mock denials. The guest closed browser processes and powered down. The parser and transport harnesses ran separately. No guest workflow used a Windows personal profile.
