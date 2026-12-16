"""Adapt the reference UI for isolated A03/B02 review. No derivation edits."""

from pathlib import Path

from .patch import replace_once


REFERENCE_UI = Path(__file__).with_name("references.js").read_text(encoding="utf-8")

INSTRUCTIONS = (
    "Compare two full addresses at the exact recorded paths. The second field checks "
    "the next consecutive path. For nonconsecutive paths, select each path separately "
    "and use the first field each time. Exact case is required. A checksum or "
    "fingerprint cannot confirm ownership or the passphrase."
)


def apply(name: str, html: str) -> str:
    if name == "release/recovery-card.html":
        return replace_once(
            html, "at those exact paths.",
            "at those exact paths. For nonconsecutive paths, check each separately.",
        )
    if name not in ("release/workbench.html", "release/expert.html"):
        return html

    # Keep the edition-specific DOM factories, QR callbacks and export code.
    # The original single match message is replaced in the shared renderer.
    expert = name == "release/expert.html"
    element, details = ("P", "ke") if expert else ("F", "Be")
    renderer = 'function _o(e,t,n=[],r="",o){'
    start = html.index(renderer)
    header = html.index("if(i.firstElementChild.textContent=", start)
    check = html.index(",r){let a=n.every(", header)
    qr = html.index(f'{details}("Public key & QR",', check)
    end = html.index("));o&&i.append(", qr)
    old = html[start:end + 3]
    new = (
        REFERENCE_UI
        + 'function _o(e,t,n=[],r="",o,guard=referenceGuard(),reveal){'
        + html[start + len(renderer):header]
        + html[header + len("if("):check]
        + ";"
        + f"displayComparison(i,e.rows,n,r,guard,{element},a=>{html[qr:end]});"
        + "if(guard.blocked)return i;"
    )
    html = replace_once(html, old, new)
    html = replace_once(html, "i.append(s),i}function ",
                        "i.append(s),reveal&&i.append(reveal()),i}function ")

    # Lazy construction prevents binding a disclosure callback to a rejected
    # result. Keep the guard across edits, and discard it when leaving the view.
    refs, disclosure = ("v", "pm(g)") if expert else ("I", "hm(m)")
    html = replace_once(html, 'let t=Lo("restore"),',
                        'const restoreGuard=referenceGuard();let t=Lo("restore"),')
    html = replace_once(html, f"_o(V,y,{refs},s.value),{disclosure}",
                        f"_o(V,y,{refs},s.value,null,restoreGuard,()=>{disclosure})")
    html = replace_once(html, 'f=ie("reference"),u=ie("reference2"),',
                        'exploreGuard=referenceGuard(),f=ie("reference"),u=ie("reference2"),')
    refresh = "v" if expert else "I"
    page = f'_o(R,p,x,d.value,b=>{{s.move(b),f.value=u.value="",{refresh}()}}'
    html = replace_once(html, page + ")", page + ",exploreGuard)")
    if expert:
        html = replace_once(html, "e&&x.every((b,m)=>b===R.rows[m].address)",
                            "e&&!exploreGuard.blocked&&x.every((b,m)=>b===R.rows[m].address)")

    # The label is a text node beside the textarea. Keep its association,
    # existing input reset, raw-input validation and QR visibility behavior.
    html = replace_once(
        html, 'r.value="",i.hidden=o.value!=="words"',
        '''r.value="",i.hidden=o.value!=="words";
        r.labels[0].firstChild.textContent = {
            words: "Backup · single spaces between words",
            hex: "Backup · hexadecimal digits without spaces or separators",
            binary: "Backup · binary digits (0 or 1) without spaces or separators"
        }[o.value]''',
    )

    for old, new in (
        ('e==="create"?"1":"2"', '"2"'),
        ("Compare full addresses at the first two selected paths. A checksum or fingerprint cannot confirm ownership or the passphrase. Exact case is required.", INSTRUCTIONS),
        ("Use the first two selected paths.", INSTRUCTIONS),
        ("Keep the full address and path with your private settings record.",
         "Record two full addresses and their exact paths privately. If you chose one row, "
         "use Restore & verify with the same backup and settings, then select two rows."),
        ("Check the full trusted address at the recorded network and path.",
         "Check the network and two full addresses at their recorded paths."),
        ("check a trusted full address after recovery.",
         "check two trusted full addresses at their recorded paths after recovery."),
        ("Verify the words and a trusted full address.",
         "Verify the words and two trusted full addresses at their recorded paths."),
        ("Check the BIP39 passphrase, address and original path before trusting the result.",
         "Check the BIP39 passphrase and two trusted full addresses at their recorded paths."),
        ("against a trusted full address and its exact path.",
         "against two trusted full addresses at their exact paths."),
        ("Record a known address and path before starting.",
         "Record two trusted full addresses and their exact paths before starting."),
    ):
        html = replace_once(html, old, new)
    return html
