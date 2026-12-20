# Layout, version, contrast and keyboard checks

These supplemental developer probes contribute to EX-VERSION, theme transition review, EX-GUIDE-EDGE and WIN-02 and WIN-03. They cannot determine what Narrator actually speaks. They cannot replace native controls, independent display scaling, print previews or the Windows verdict.

## Reproduction

Use the pinned R2 and R3 combined extractions and the approved local installation of Node 24 and Playwright 1.63. Set NODE_PATH to the offline node_modules and PLAYWRIGHT_BROWSERS_PATH to the matching engines. Start in a fresh test directory containing these scripts. Use a new report name on each trial. $OLD and $NEW point to the combined package folders containing the root launcher. Launch the shell in a clean test environment. No exchange of wallet material, OS clipboard transfer or physical printing is needed.

    node baseline.cjs "$OLD" base.json
    node picker.cjs "$OLD" base-picker.json
    node presentation.cjs "$OLD" R2 chromium launch base-contrast.json
    node presentation.cjs "$OLD" R2 chromium motion base-motion.json
    node picker.cjs "$NEW" final-picker.json
    node presentation.cjs "$NEW" R3 chromium motion final-motion.json
    node presentation.cjs "$NEW" R3 chromium matrix final-chromium.json
    node presentation.cjs "$NEW" R3 webkit matrix final-webkit.json
    node presentation.cjs "$NEW" R3 firefox matrix trusted-firefox.json
    node presentation.cjs "$NEW" R3 chromium sample final-samples.json
    node presentation.cjs "$NEW" R3 chromium focus final-focus.json
    node presentation.cjs "$NEW" R3 chromium forced final-forced.json
    node presentation.cjs "$NEW" R3 chromium density final-density.json

    python -B summary.py final-chromium.json final-samples.json
    python -B inspectdata.py final-focus.json final-motion.json

The original R2 launch probe recorded enabled CSS transitions on the shared launcher and app buttons, together with missing inline labels on the three edition launchers. Their existing .version text had display:none at narrow widths. The correction lets the warning wrap and keeps the real version string on one line. The collection and app control rules now switch colors immediately. The previous hover colors remain available. No new animation, font, network or storage code was added. The guides already provided labels and had no corresponding transition.

The first pilot applied patch-pilot.py to R2 styles and repinned them. The narrow heading fix and removal of transitions worked. An additional border probe found an unrelated field edge problem. On both paper guide pages per edition the narrow System theme makes native selected text transparent and displays a label and arrow on top. The guides do not define --edge in System. The fallback currentColor therefore made the border transparent too, leaving it indistinguishable from the paper. The fix uses the existing visible accent as fallback. It changes only the screen theme selector. Print rules and guide content remain unchanged. EX-GUIDE-EDGE is a low presentation issue. The label and arrow were still legible. This is not by itself a blanket WCAG failure verdict. Check System mode at 320 and 360 CSS pixels under both light and dark preferences, then confirm forced-color outlines separately.

## How to interpret observations

- Every primary driver checks local file URLs in separate temporary browser contexts. The Chromium and Firefox runs use offline emulation. WebKit blocks even local files under emulation here, so its file allowlist and socket guards are the available controls. Downloads and service workers are blocked. Clipboard calls are stubbed in the presentation driver. The short startup and guide probes have no copy actions. Network isolation at the host level was not established.
- Matrix covers 19 pages at 320, 360, 768, 1280 and 1600 CSS pixels using System with dark preference, Light, Classic, Dark and Contrast. It checks both the initial styling after a scripted picker change and a second reading after two rendering frames. The motion run provides the longer settled control over all four launchers at 320 and 1280. Its four later measurements are scheduled relative to the change at 100, 370, 1000 and 2250 milliseconds. Actual delays are recorded. Rendering and CPU load vary. Reported animation counts can include offscreen controls. Long-run text measurements count rendered elements with visible text.
- Text sampling ignores non-rendered text, closed sections, inactive regions, disabled controls, SVG and text that requires a complex background. It measures simple computed colors and alpha compositing against ancestor surfaces. Thresholds are 4.5 for normal text and 3 for large text at least 24 CSS pixels or 18.67 pixels bold. The probe compares before rounding. It reports field boundaries when an enabled native input, select or textarea has a measurable border and neither that edge nor its fill differs from the surrounding background by 3. It omits browser-rendered intrinsic details. Programmatic name checks are heuristic. Neither these observations nor computed styles establish perceptual contrast for every overlay, gradient, native widget, background, glyph or transition.
- Sample covers a separately expanded shared collection, public long results and invalid forms on Restore and Watch only, and the session cover. Theme changes beneath a cover are performed programmatically to inspect the dialog appearance in each palette. No inference about keyboard access to the covered background. The marker is checked on startup and the page layout, not required inside the privacy cover. Force colors uses simulated forced-colors active with System and Contrast. Density uses the four non-default simulated ratios at 320 and 1280. These are distinct from menu zoom, Windows scaling and physical DPI.
- The keyboard series sends ten forward then six reverse stops from fresh pages at 320 and 1280. It checks names, outlines, rendered state and center hit testing. The final driver also checks visibility at the top, middle and bottom. Fixed-length traversal deliberately crosses browser chrome on short launchers and single-picker paper guides. These boundary body observations are distinct from Resume testing. No Resume operation occurs in this series. The first Watch-only field at 320×640 may be partially visible on initial Tab, with its top and focus outline exposed but its center below the viewport. Recheck this manually on Windows. Additional traversal and Live Narrator remain outstanding. No native picker, wallet, key inspection or transaction workflows are invoked.
- The first population pilot omitted the empty-passphrase choice for the six Restore pages and attempted to click a disabled invalid form. The twelve driver timeouts were retained. The updated probe chooses empty explicitly and checks for validated rejection without clicking disabled controls. It requires an actual public result on success. The earlier focus pilot deliberately blurred first and sampled centers only. The final driver starts from a new load and records additional hit positions. These pilot adjustments do not change the application.

## Additional measurements and archived observations

Run the following commands beside these tests. Keep each result file in a fresh scratch directory. The verification command uses the sibling evidence tree at results/visual.

    node marker.cjs "$NEW" final-marker.json
    node projection.cjs "$NEW" final-projection.json
    python -B verify.py "$NEW"

The marker probe examines visible R3 text fragments, title identity, bounding rectangles and center points of the header controls. It includes 320 and 360 CSS pixels and all wider matrix widths in System with dark preference. The probe allows a hit on the associated label for an overlaid native picker. The projection probe pairs a logical viewport with an emulated density so that their product is approximately 1280 × 960 pixels. Its results indicate layout behavior under constrained space. They cannot demonstrate a browser-level zoom, menu, shortcut or native display change.

Optional zoom controls require fresh test profiles and approved test engines. Respect managed restrictions. Stop if local file access is denied. Do not run on an existing browser profile. In the commands below, ENGINE refers to an approved local Chromium executable. An isolated browser test runner can be used separately.

    node zoom.cjs "$NEW" temporary-profile.json "$ENGINE" trial
    node zoomkeys.cjs "$NEW" firefox-shortcuts.json trial

The zoom controls are diagnostic only. The Chromium trial attempts two temporary profile preferences, 100% and 150%. The Firefox trial requests a zoom sequence using keyboard shortcuts. A requested ratio by itself is insufficient. Check the actual viewport, outer dimensions, device pixel ratio and visual scale. Unchanged dimensions and device pixel ratio mean no changed zoom was demonstrated. The diagnostic executable starts with no real data and removes only its own temporary profile. The first zoom driver, zoom-pilot.cjs, reported only an exception type. The diagnostic revision also reports a short browser error before any local URL. The first focus and workflow pilots used pilot.cjs. The retained helper pilot.py produces only disposable CSS test copies with repinned styles. It reads R2 via A. It is not a distribution builder.

The raw observations are compressed UTF-8 JSON, one object keyed by run name. The companion Python verifier checks the saved aggregate against these raw rows, and compares all recorded final driver hashes to the extracted candidate. The small picker and baseline controls did not record hashes. They used the same designated directories. Do not count an empty record as a success.
