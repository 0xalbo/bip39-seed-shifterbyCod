"""Expire dice disclosures at input, import, method and session boundaries."""
def one(s,old,new):
    if s.count(old)!=1:
        raise ValueError('Unexpected dice anchor: '+old[:70])
    return s.replace(old,new,1)


_DIGITAL = r'''
  // The batch still belongs to the form. After covering it, future draws
  // must not redisplay earlier digits without a deliberate reveal.
  let guarded = false, digitalTimer = 0;
  const face = digital && card.querySelector(".die");
  const batch = digital && card.querySelector("code.rolls");
  const showBatch = button("review-digital", "Show digital rolls", () => {
    if (!canShow() || !guarded) return;
    if (!batch.hidden) { coverBatch(); return; }
    const raw = getDigital();
    if (!raw) return;
    face.textContent = raw.slice(-1);
    batch.textContent = raw.match(/.{1,5}/g).join(" ");
    batch.hidden = face.hidden = false;
    showBatch.textContent = "Mask digital rolls";
    showBatch.setAttribute("aria-expanded","true");
    digitalTimer = setTimeout(coverBatch, 30000);
  });
  function coverBatch() {
    clearTimeout(digitalTimer);
    if (!digital || !getDigital()) return;
    guarded = true;
    face.hidden = batch.hidden = true;
    face.textContent = batch.textContent = "";
    showBatch.hidden = false;
    showBatch.textContent = "Show digital rolls";
    showBatch.setAttribute("aria-expanded","false");
  }
'''


def patch(s,rel,ed,pg):
    if rel!='Flexible-Dice' or ed not in ('B2','B3','B4') or pg not in ('expert','workbench'):
        raise ValueError('Unexpected revision or page')
    # A file change event closes the current review, but another may open
    # during the read. The commit also refreshes controls without firing
    # an input event. Invalidate the complete disclosure before updating
    # button availability. Opening the original first view refreshes the
    # confirmation while active is still empty, then opens the fresh view.
    s=one(s,'''  function refresh() {
    if (digital) {
      reset();
      digitalButton.disabled''','''  function refresh() {
    if (active || digital) reset();
    if (digital) {
      if (guarded) coverBatch();
      digitalButton.disabled''')
    s=one(s,'  function digits(which) {',_DIGITAL+'  function digits(which) {')
    s=one(s,'  function reset() {\n    ++revision;', '''  function reset(event) {
    if (event && digital) coverBatch();
    ++revision;''')
    s=one(s,'    actions.append(digitalButton);','''    face.id = "digital-face";
    batch.id = "digital-record";
    showBatch.hidden = true;
    showBatch.setAttribute("aria-controls", "digital-face digital-record");
    showBatch.setAttribute("aria-expanded", "false");
    card.append(showBatch);
    actions.append(digitalButton);''')
    s=one(s,'  on(window,"pagehide");\n  on(generate,"click");','  on(window,"pagehide");\n  on(window,"beforeprint");\n  on(generate,"click");')
    s=one(s,'    for(const [target,type] of events) target.removeEventListener(type,reset);','    clearTimeout(digitalTimer);\n    for(const [target,type] of events) target.removeEventListener(type,reset);')
    return s
