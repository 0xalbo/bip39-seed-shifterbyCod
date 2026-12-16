"""C01 review fixture for the packaged Restore-to-home history transition."""

from .patch import replace_once


def apply(name: str, html: str) -> str:
    reset = {
        "release/workbench.html": "Qe=!0,Ti(),o()",
        "release/expert.html": "Qe=!0,Ni(),o()",
    }.get(name)
    if reset is None:
        return html

    # At popstate the URL names the destination but the old view is still
    # mounted. Keep only a boolean across the existing reset and re-render.
    old = 'window.addEventListener("popstate",()=>{' + reset + '})'
    new = f'''window.addEventListener("popstate",()=>{{
        const fromRestore = !location.hash && it.querySelector("#inputMode") !== null;
        {reset};
        if (fromRestore) it.querySelector("#restore")?.focus();
    }})'''
    return replace_once(html, old, new)
