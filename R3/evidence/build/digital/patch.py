"""R3 EX-DIGITAL-MANUAL. Transform the common R2 review helper before CSP pinning."""
def patch(s, ed, form):
    assert ed in ('B2','B3','B4') and form in ('expert','workbench')
    at = s.index('  const digitalButton = button("copy-digital"')
    end = s.index('\n}\n', s.index('    for(const [target,type] of events)',at))
    part = s[at:end]
    def change(a,b):
        nonlocal part
        assert part.count(a)==1,(ed,form,a)
        part = part.replace(a,b)
    change('  let guarded = false, digitalTimer = 0;', '''  let guarded = false, digitalTimer = 0, disclosure = 0, until = 0;
  // One deadline owns all digital outputs. Drawing, requesting a copy,
  // confirming or receiving a denial cannot renew the current interval.
  function startBatchReview() {
    const token = ++disclosure;
    until = performance.now() + 30000;
    showBatch.hidden = false;
    showBatch.textContent = "Mask digital rolls";
    showBatch.setAttribute("aria-expanded","true");
    digitalTimer = setTimeout(() => {
      if (token === disclosure) coverBatch();
    }, 30000);
  }
  function batchVisible() {
    if (!until || batch.hidden) return false;
    if (performance.now() < until) return true;
    coverBatch();
    return false;
  }''')
    change('    if (!canShow() || !guarded) return;', '    if (!canShow()) return;')
    change('    face.textContent = raw.slice(-1);','    reset();\n    face.textContent = raw.slice(-1);')
    change('''    showBatch.textContent = "Mask digital rolls";
    showBatch.setAttribute("aria-expanded","true");
    digitalTimer = setTimeout(coverBatch, 30000);''','''    startBatchReview();''')
    change('''    clearTimeout(digitalTimer);
    if (!digital || !getDigital()) return;
    guarded = true;''','''    ++disclosure;
    clearTimeout(digitalTimer);
    until = 0;
    const restoreFocus = result.contains(document.activeElement);
    reset();
    if (!getDigital()) return;
    guarded = true;''')
    change('''    showBatch.hidden = false;
    showBatch.textContent = "Show digital rolls";''','''    showBatch.hidden = !getDigital();
    showBatch.textContent = "Show digital rolls";''')
    change('''    showBatch.setAttribute("aria-expanded","false");
  }
  function digits''','''    showBatch.setAttribute("aria-expanded","false");
    if (restoreFocus && canShow() && !showBatch.hidden)
      showBatch.focus({preventScroll:true});
  }
  function digits''')
    change('    if (event && digital) coverBatch();','    if (event && digital) return coverBatch();')
    change('    if (field) field.value = "";','''    if (field) {
      field.setSelectionRange(0,0);
      field.value = "";
    }''')
    change('      if (guarded) coverBatch();','''      if (guarded) coverBatch();
      else if (getDigital()) {
        if (!until) startBatchReview();
        else batchVisible();
      }''')
    change('''  function expire() {
    clearTimeout(timer);
    timer = setTimeout(() => {''','''  function expire() {
    clearTimeout(timer);
    if (digital && until) return;
    const owner = revision;
    timer = setTimeout(() => {
      if (owner !== revision) return;''')
    change('''    if (which === "digital") {
      reset();
      open(which);''','''    if (which === "digital") {
      reset();
      if (!batchVisible()) {
        open(which);
        const close = button("cancel-roll-copy","Cancel",finish);
        result.append(element("p","","Choose Show digital rolls first, then request a copy."),close);
        focusAction(close);
        return;
      }
      open(which);''')
    change('''      const value = digits(which);
      if (!value)''','''      if (digital && !batchVisible()) return;
      const value = digits(which);
      if (!value)''')
    change('''current === revision && canShow() && confirm.isConnected && value === digits(which);''','''current === revision && canShow() && confirm.isConnected &&
        (!digital || batchVisible()) && value === digits(which);''')
    change('''    reset();
    clearTimeout(digitalTimer);
    for(const''','''    if (digital) coverBatch();
    else reset();
    for(const''')
    # EX-ENTRY-MANUAL. The physical and hybrid review and its copy confirmation
    # keep a single owner. Failure cannot renew the 30-second entry review.
    change('''    clearTimeout(timer);
    original?.mask();''','''    clearTimeout(timer);
    if (!digital) until = 0;
    original?.mask();
    const displayed = result.querySelector(".roll-value");
    if (displayed) displayed.textContent = "";''')
    change('''  function expire() {
    clearTimeout(timer);
    if (digital && until) return;''','''  function copyVisible() {
    if (digital) return batchVisible();
    if (until && performance.now() < until) return true;
    if (result.contains(document.activeElement)) finish();
    else reset();
    return false;
  }
  function expire() {
    clearTimeout(timer);
    if (digital && until) return;
    if (!digital) until = performance.now() + 30000;''')
    change('''    } else if (active !== which) return;
    expire();
    const bar''','''    } else if (active !== which || !copyVisible()) return;
    const bar''')
    change('''      if (digital && !batchVisible()) return;''','''      if (!copyVisible()) return;''')
    change('''        (!digital || batchVisible()) && value === digits(which);''','''        copyVisible() && value === digits(which);''')
    change('''        manual.select();
        expire();''','''        manual.select();''')
    return s[:at]+part+s[end:]
