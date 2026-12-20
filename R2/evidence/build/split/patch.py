"""ADD-SPLIT-MASK. Expire disclosure state without copying or losing split drafts."""

_SPLIT = r"""
// Reuse the session's existing draft cover. Each reconstruction share has
// its own reveal. Keep its scanner and any action on covered fields hidden.
function syncSplitActions() {
    const byId = id => document.getElementById(id);
    for (const [action, ids] of [["make",["original"]], ["nextShare",["verifyShare"]], ["combine",["shareA","shareB"]]]) {
        const fields = ids.map(byId);
        if (!byId(action) || !fields.every(Boolean)) continue;
        byId(action).hidden = fields.some(field => !!byId("show-"+field.id));
        for (const field of fields) {
            const scanner = field.closest("label")?.nextElementSibling;
            if (scanner?.matches("button")) scanner.hidden = !!byId("show-"+field.id);
        }
    }
}
function concealSplit() {
    document.getElementById("showShare")?.dispatchEvent(new Event("conceal-share"));
    for (const [id, label] of [
        ["original", "Show original split input"],
        ["verifyShare", "Show share transcription"],
        ["shareA", "Show first recovery share"],
        ["shareB", "Show second recovery share"]
    ]) {
        const field = document.querySelector("textarea#"+id);
        if (!field) continue;
        const block = field.closest(id.startsWith("share") ? "label" : "section.card");
        concealSensitiveDraft(block, field, label, "show-"+id, syncSplitActions);
    }
    syncSplitActions();
}
// Visibility changes already mask the whole session. Handle focus leaving
// a visible window too. Do not interrupt the print or file picker itself.
window.addEventListener("blur", () => {
    const qr = document.querySelector("#qr-modal[data-share-qr]:not(.print-one-share)");
    if (qr) closeSplitQR();
    concealSplit();
});
"""

def patch(s, rel, ed, pg):
    def sub(a,b):
        nonlocal s
        assert s.count(a)==1,(ed,pg,a,s.count(a))
        s=s.replace(a,b)
    close="ut" if pg=="expert" else "Tt"
    assert "function "+close+"(){if(!" in s
    sub("function concealSensitiveDraft(block, field, label, id) {",
        "function concealSensitiveDraft(block, field, label, id, afterShow) {")
    sub("        show.remove();\n        field.focus();",
        "        show.remove();\n        afterShow?.();\n        field.focus();")
    target="function concealOpenSecrets() {"
    sub(target, _SPLIT.replace("closeSplitQR()",close+"()")+target+"\n    concealSplit();")
    focus='i.onfocus=()=>{r.replaceChildren(),o.textContent="Reveal share words"};'
    sub(focus,focus+'o.addEventListener("conceal-share",i.onfocus);')
    target='if(!s)i.dataset.remaskOnClose="";'
    sub(target,'i.dataset.remaskOnClose="";if(s)i.dataset.shareQr="";')
    # Scanner cancellation closes existing disclosures too. Only a fresh,
    # affirmative replacement is allowed to show the scanned input.
    target='o.setAttribute("role","status");let i='
    sub(target,'if(document.querySelector("#original,#verifyShare,#shareA"))n.dialog.dataset.remaskOnClose="";'+target)
    target="n.active()&&("+close+"(),t(H))"
    sub(target,"n.active()&&(delete n.dialog.dataset.remaskOnClose,"+close+"(),t(H))")
    return s
