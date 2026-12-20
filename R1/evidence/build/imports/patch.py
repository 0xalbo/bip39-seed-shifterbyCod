"""Fail-safe dice file replacement for B2, B3 and B4. No release files accessed here."""

_HELPER = r'''
// PC-01 / PC-04. Validate a replacement independently and commit both fields together.
function installRollFile(card,file,first,second,limit,parse,activate,update) {
    let serial=0, blocked=false, pending=false;
    const panel=document.createElement("div");
    panel.className="warning";
    panel.id="roll-import-status";
    panel.hidden=true;
    const note=document.createElement("p");
    note.setAttribute("role","status");
    const keep=document.createElement("button");
    keep.id="keep-roll-entries";
    keep.type="button";
    keep.textContent="Keep current entries";
    panel.append(note,keep);
    card.append(panel);
    const present=()=>card.isConnected&&!document.hidden&&!card.closest("[hidden],[inert]");
    function unlock(){
        ++serial;
        pending=blocked=false;
        panel.hidden=true;
        note.textContent="";
    }
    keep.onclick=()=>{
        if(!blocked||!present())return;
        unlock();
        update();
        first.focus({preventScroll:true});
    };
    function interrupt(){
        if(!pending)return;
        ++serial;
        pending=false;
        note.textContent="Import interrupted. Check the current entries or select the file again.";
    }
    const changed=()=>{if(blocked)unlock();};
    for(const field of [first,second])field.addEventListener("input",changed,true);
    document.addEventListener("session-masked",interrupt);
    document.addEventListener("visibilitychange",interrupt);
    file.onchange=async()=>{
        const source=file.files?.[0];
        file.value="";
        if(!source||!present())return;
        const attempt=++serial;
        pending=blocked=true;
        note.textContent="Checking the file. Keep the current entries to cancel.";
        panel.hidden=false;
        update();
        const token=hn;
        const current=()=>{
            if(attempt!==serial)return false;
            if(token!==hn||!present()){interrupt();return false;}
            return true;
        };
        let bytes,digits;
        try {
            if(!source.size||source.size>limit||!source.name.toLowerCase().endsWith(".txt"))
                throw Error(limit===2048?"Choose a nonempty .txt file up to 2,048 bytes.":"Choose a nonempty .txt file up to 1 MiB.");
            bytes=new Uint8Array(await source.arrayBuffer());
            if(!current())return;
            if(bytes.length!==source.size)throw Error("The complete file could not be read.");
            // Consume exactly one optional UTF-8 signature. The original parser
            // still rejects embedded markers, repeated signatures and non-ASCII faces.
            const text=new TextDecoder("utf-8",{fatal:true,ignoreBOM:false}).decode(bytes);
            digits=parse(text);
            if(!digits)throw Error("The file contains no rolls.");
        } catch(error) {
            if(!current())return;
            pending=false;
            note.textContent="File rejected. Entries unchanged. Keep them, edit a field or choose another file.";
            Ue(error instanceof TypeError?Error("Use UTF-8 text with digits 1–6 and optional spaces, tabs or line breaks."):error);
            return;
        } finally {
            bytes?.fill(0);
        }
        unlock();
        first.value=digits;
        second.value="";
        activate();
        update();
    };
    return {
        locked:()=>blocked,
        destroy(){
            unlock();
            file.onchange=null;
            for(const field of [first,second])field.removeEventListener("input",changed,true);
            document.removeEventListener("session-masked",interrupt);
            document.removeEventListener("visibilitychange",interrupt);
        }
    };
}
'''

def one(s,a,b):
    if s.count(a)!=1: raise ValueError(f"Unexpected anchor count {s.count(a)} for {a[:66]}")
    return s.replace(a,b,1)

def patch(s,release,edition,page):
    flex=release=='Flexible-Dice' and edition=='B4' and page=='expert'
    validate,button=('Tr','g') if page=='expert' else ('Ir','m')
    s=one(s,'function _w(',_HELPER+'function _w(')
    s=one(s,'let rollControls, originalReview;', 'let rollControls, originalReview, importGuard;')
    a=s.index('x.accept=".txt,text/plain",x.onchange=async()=>{')
    b=s.index(';let R=',a)
    if not (b-a<900 and 'File must contain a complete batch.' in s[a:b]): raise ValueError('Unexpected fixed input code')
    s=s[:a]+'x.accept=".txt,text/plain"'+s[b:]
    s=one(s,'te("Text file",x)' if page=='workbench' else 'ne("Text file",x)',
            ('te' if page=='workbench' else 'ne')+'("UTF-8 text file · up to 2,048 bytes",x)')
    s=one(s,button+'.disabled=!0;try{',button+'.disabled=!0;if(importGuard?.locked())return;try{')
    s=one(s, 'an(()=>{rollControls.destroy();', '''!i&&(importGuard=installRollFile(h,originalReview.file,a,c,2048,
        text=>{
            const digits='''+validate+'''(text,o);
            if(digits.length!==o)throw Error("File must contain a complete batch.");
            return digits;
        },()=>{u=a;},y)),an(()=>{importGuard?.destroy();rollControls.destroy();''')
    if flex:
        a=s.index('        file.onchange=async()=>{')
        b=s.index('        const toggle=K("Review first entry"',a)
        if not (b-a<1400 and 'selected.arrayBuffer()' in s[a:b]): raise ValueError('Unexpected flexible input code')
        s=s[:a]+s[b:]
        s=one(s,'Replace the first entry with a .txt file (up to 1 MiB)','Replace the first entry with a UTF-8 .txt file (up to 1 MiB)')
        s=one(s,'    if(digital) {\n        const amount=ne(', '    let fileGuard;\n    if(digital) {\n        const amount=ne(')
        s=one(s,'        generate.disabled=true;\n        if(failed)', '        generate.disabled=true;\n        if(fileGuard?.locked())return;\n        if(failed)')
        s=one(s,'    chooser.panel.addEventListener("input",()=>{','''    if(!digital)fileGuard=installRollFile(card,original.file,first,second,1048576,
        replayDigits,()=>{active=first;},refresh);
    chooser.panel.addEventListener("input",()=>{''')
        s=one(s,'        alive=false;\n        review.destroy();','        alive=false;\n        fileGuard?.destroy();\n        review.destroy();')
    return s
