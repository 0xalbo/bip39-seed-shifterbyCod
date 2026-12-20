"""PC-05. Keep the original secret inputs in their current form. No copies, history or persistent storage."""
import re

_HELPERS = r"""
// PC-05. A hidden session is resumable without a password. Close previous
// disclosures and require an explicit local action before showing any draft.
function concealSensitiveDraft(block, field, label, id) {
    if (!block || block.hidden || !field?.value) return;
    const show = document.createElement("button");
    show.type = "button";
    show.id = id;
    show.textContent = label;
    block.hidden = true;
    block.before(show);
    show.onclick = () => {
        if (!show.isConnected || show.closest("[hidden],[inert]") || document.hidden) return;
        block.hidden = false;
        show.remove();
        field.focus();
    };
}
function concealOpenSecrets() {
    for (const control of document.querySelectorAll("[data-remask-secret]")) {
        control.dispatchEvent(new Event("conceal-secret"));
    }
    const entry = document.querySelector("textarea#words");
    concealSensitiveDraft(entry?.closest("section.card"), entry, "Show recovery material", "show-draft");
    const legacy = document.querySelector(".legacy .lg-layout");
    concealSensitiveDraft(legacy, legacy?.querySelector("textarea"), "Show legacy input", "show-legacy-draft");
}
document.addEventListener("session-masked", concealOpenSecrets);
"""

def patch(s, release, edition, page):
    def replace(old, new):
        nonlocal s
        assert s.count(old)==1,(release,edition,page,old,s.count(old))
        s=s.replace(old,new)
    # QR reader and public QR flows are separate. Cover the underlying
    # sensitive panel on every close path of the full-secret QR viewer.
    anchor='let c=Rt(s?"Reveal one share QR":"Reveal full-secret QR",'
    replace(anchor,'if(!s)i.dataset.remaskOnClose="";'+anchor)
    anchor='e.classList.remove("print-one-share"),e.open&&e.close(),e.replaceChildren(),e.remove()}'
    replace(anchor,anchor[:-1]+';if(e.hasAttribute("data-remask-on-close"))concealOpenSecrets()}' + _HELPERS)
    # Reuse the form's own reset routine so that copy warnings, buttons,
    # aria-expanded, and any pending copy callback stay in sync.
    target='v' if page=='expert' else 'I'
    anchor='x.setAttribute("aria-controls",'+target+'.id);let R=oe("div","","lg-actions");'
    replace(anchor,anchor+'''
    x.dataset.remaskSecret = "";
    x.addEventListener("conceal-secret", () => {
        if (x.getAttribute("aria-expanded") === "true") E();
    });
    ''')
    # Destroy all revealed backup content, including the expert expansion
    # and QR options, without triggering a new generation or address lookup.
    anchor='"Conceal words"},"","reveal");'
    replace(anchor,anchor+'''
    n.dataset.remaskSecret = "";
    n.addEventListener("conceal-secret", () => {
        t.replaceChildren();
        n.textContent = "Reveal words";
    });
    ''')
    return s
