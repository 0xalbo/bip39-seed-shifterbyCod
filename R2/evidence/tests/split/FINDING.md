# ADD-SPLIT-MASK · Medium

**Scope and evidence.** B2 Classic, B3 Lite and B4 Pro, Expert and Workbench. The independent R1 Windows review mapped this to SRC-03, E003, E099 and E196. The developer repeated both supported lengths on Linux Chromium against the pinned R1 distribution. All 12 original fields, 24 revealed shares, 24 read-back entries and 24 reconstruction fields tested were visible on resumption. Clear removed them. The observed failure concerns screen privacy.

**Cause.** Hide covered the main view without expiring the individual share reveal or covering the input drafts. Previous disclosure state survived the transition back to the same form.

**R2 behavior.** The same masking event that handles ordinary recovery now resets the share control, empties the visible share area and covers each populated Split or Combine draft. Fresh controls reopen the original, transcription, first recovery share and second recovery share separately. Related scanners or actions on covered values stay hidden until reopened. The QR viewer now resets the underlying share disclosure on dismissal. Canceling a scan remasks Split drafts. Deliberately accepting a replacement still uses the app's scanner and validator. Hide preserves work. Clear ends the session.

The changes in each edition apply to `release/expert.html` and `release/workbench.html`. They leave share creation, recovery, passphrase handling and randomness unchanged. No new storage or remote dependencies are needed. Anyone able to interact with the session can resume and deliberately reveal it. Browser, accessibility or print caches are outside the guarantees of this screen cover. Native Windows testing remains independent and outstanding.
