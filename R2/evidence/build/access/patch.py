"""R2-AX-01. Preserve keyboard focus when QR disclosure replaces the active control."""
def patch(s, rel, ed, pg):
    def sub(before, after):
        nonlocal s
        assert s.count(before) == 1, (ed, pg, before)
        s = s.replace(before, after)
    # The focused confirmation will be removed on success or error. Focus
    # Close first so a keyboard user remains inside the native dialog.
    anchor='?"Reveal one share QR":"Reveal full-secret QR",()=>{if(!r.active())return;'
    sub(anchor,anchor+'i.querySelector("button[autofocus]")?.focus();')
    # Retain native return focus whenever the opener still exists. When
    # remasking removes the opener, offer the new control without activating it.
    anchor='if(e.hasAttribute("data-remask-on-close"))concealOpenSecrets()'
    sub(anchor,'''if(e.hasAttribute("data-remask-on-close")) {
        concealOpenSecrets();
        if (document.activeElement === document.body && !document.hidden) {
            const target = document.querySelector(
                "#show-legacy-draft,#show-draft,#show-original,#show-verifyShare,#show-shareA,#show-shareB,#showShare,#reveal"
            );
            if (!target?.closest("[hidden],[inert]")) target?.focus();
        }
    }''')
    return s
