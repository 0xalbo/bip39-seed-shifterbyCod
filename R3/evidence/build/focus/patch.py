"""R3 resume keyboard correction. Input is one R2 interactive HTML document."""
CONTROLS = {
    'expert': ('kt','it','Zs'),
    'workbench': ('Bt','it','Zs'),
    'watch-only': ('we','xe','vr'),
}
FOCUS = '''
// R3-RESUME-FOCUS. Hold only a button ID, never a field, a draft or a detached element.
let resumeButtonId = "";
function rememberResumeButton() {
    const item = document.activeElement;
    resumeButtonId = item?.matches("button[id]") && !item.closest("dialog") ? item.id : "";
}
function restoreResumeFocus() {
    const original = document.getElementById(resumeButtonId);
    resumeButtonId = "";
    // Synchronous after close, unmask and deadline reset. No delayed callbacks
    // can steal focus from a later keyboard action, dialog or route.
    if (document.hidden || document.querySelector("dialog[open]")) return;
    const targets = [original, ...document.querySelectorAll(
        "button:is(#show-legacy-draft,#show-draft,#show-original,#show-verifyShare,#show-shareA,#show-shareB,#showShare,#reveal)"
    ), document.getElementById("hide"), document.getElementById("clear"), document.querySelector("header button.brand")];
    for (const item of targets) {
        if (!item?.isConnected || !item.matches("button:enabled") || item.tabIndex < 0 ||
            item.closest("dialog,[hidden],[inert],[aria-hidden=true],[aria-disabled=true]") ||
            !item.textContent.trim() || !item.getClientRects().length) continue;
        const css = getComputedStyle(item);
        if (css.visibility !== "visible" || css.opacity === "0") continue;
        item.focus({preventScroll:true});
        if (document.activeElement !== item) continue;
        if (!item.closest("header")) item.scrollIntoView({block:"center",inline:"nearest",behavior:"instant"});
        return;
    }
}
'''
def patch(s, ed, form):
    dlg,main,timer = CONTROLS[form]
    begin = 'document.dispatchEvent(new Event("session-masked"));'
    resume = f'{dlg}.close(),{main}.hidden={main}.inert=!1,{timer}()'
    show = f'{dlg}.showModal()'
    assert all(s.count(k)==1 for k in (begin,resume,show)), (ed,form)
    start = s.rindex('function ',0,s.index(begin))
    assert s[start:s.index(begin)].endswith('(e){')
    s=s[:start]+FOCUS+s[start:]
    s=s.replace(begin,'if(e)rememberResumeButton();'+begin)
    s=s.replace(show,show+f',{dlg}.querySelector("button").focus()')
    return s.replace(resume,resume+',restoreResumeFocus()')
