"""A04 · Require the original share plan during the recovery drill."""

from .patch import replace_once


# The set size cannot be inferred from a pair of members. Keep these fields
# distinct from the backup profile and from any identifier encoded in a share.
RECORD = """<dt>Independent verifier, version and date</dt><dd></dd>
 </dl>
 <h2>Split backups only</h2>
 <p>Assign a unique set label and a different label to each member. Use short, nonsecret names.
 Copy both labels onto the corresponding backup outside the code.
 Labels cannot authenticate shares. Never write share words here.</p>
 <dl class="plan">
 <div><dt>Set label</dt><dd></dd></div>
 <div><dt>Threshold (required)</dt><dd></dd></div>
 <div><dt>Original set size (total)</dt><dd></dd></div>
 <div><dt>Member 1 label</dt><dd></dd></div>
 <div><dt>Member 2 label</dt><dd></dd></div>
 <div><dt>Member 3 label (if used)</dt><dd></dd></div>
 <div class="pairs"><dt>Pairs rehearsed (labels only) · test every pair separately</dt><dd></dd></div>"""

RECORD_CSS = """
@media (min-width: 600px), print {
 .plan{display:grid;grid-template-columns:repeat(3,1fr);column-gap:1em}
 .pairs{grid-column:1/-1}
}
@media print {
 header{padding-block:4px}
 h1{font-size:1.8em;margin:.35em 0}
 h2{margin:.6em 0 .2em}
 aside{padding:.45em}
 dl{margin:.5em 0}
 dd{height:1.65em;margin-bottom:.45em}
 dd.long{height:3em}
}
"""


def apply(name: str, html: str) -> str:
    if name == "release/wallet-record.html":
        html = replace_once(html, "</style>", RECORD_CSS + "</style>")
        html = replace_once(html, "threshold if applicable · ", "")
        html = replace_once(
            html, "Second complete path · receive / change · address index",
            "Second complete path · branch and index · check nonconsecutive paths separately",
        )
        return replace_once(
            html, "<dt>Independent verifier, version, date and pairs rehearsed (labels only)</dt><dd></dd>",
            RECORD,
        )
    if name not in ("release/workbench.html", "release/expert.html"):
        return html

    # Only the drill should start with a blank selection. Creation uses the
    # same select factory. Integer-like object keys would sort before "".
    html = replace_once(
        html, '"primary","combine");',
        '"primary","combine");'
        't.add(new Option("Choose the recorded set size","",true,true),0);t.required=true;',
    )
    html = replace_once(
        html, '"Reconstruct & verify",()=>{',
        '"Reconstruct & verify",()=>{'
        'if(t.value!=="2"&&t.value!=="3")throw Error("Choose the recorded set size before recovery.");',
    )
    return replace_once(
        html, "Store labels and recovery instructions outside each code.",
        "Assign a unique set label and a different label to each member. Use short, nonsecret names. "
        "Write both labels and recovery instructions outside each code and record the plan separately. "
        "Labels cannot authenticate shares.",
    )
