#!/usr/bin/env python3
"""Build the S2.1.4 draft from the finished S2.1.1 pages.

The original development source is not in the repository, so this script edits copies
of the released pages. Every change must match an expected number of places. If one
does not, the build stops and writes nothing usable.

  python3 build.py SOURCE_DIR OUTPUT_DIR
SOURCE_DIR holds the five unpacked S2.1.1 packages. It is only read.
The Collection also gets Ethereum-Broadcaster/0.1.2 from this repository.
"""
import base64, hashlib, os, re, shutil, sys, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD, NEW = "S2.1.1", "S2.1.4-draft"
LABEL = "S2.1.4 draft"
LAB = "Leave Wallet Lab closed. Do not unlock accounts, sign or connect devices."

BROADCASTER = HERE.parents[1] / "Ethereum-Broadcaster" / "0.1.2"
BROADCASTER_SUM = "a12698ef23df09704a16c6559aee1a6d7fbafdc913701e91ab98697f5ea6f9ae"  # its HTML file
BROADCASTER_COMMIT = "6da99960162bd405c3fd4a5357271dbdc4d27401"  # fixed download address
OLDER = "OLDER NOTES. The text below was written for S2.1.1 and earlier. See START-HERE.txt and TESTS.txt for this version.\n\n"

def read(path): return Path(path).read_bytes().decode("utf-8")  # keeps every line ending
def write(path, text): Path(path).write_bytes(text.encode("utf-8"))
def names(folder): return {f.relative_to(folder).as_posix(): f for f in folder.rglob("*") if f.is_file()}

MODULE = read(HERE / "module.js")
STYLE = read(HERE / "style.css")
TEXT = HERE / "text"
DONE = {}

class Page:
    """One script or page with strict replacements."""
    def __init__(self, name, text): self.name, self.s = name, text
    def rep(self, old, new, count=1):
        n = self.s.count(old)
        if n != count: raise SystemExit(f"{self.name}: expected {count}, found {n}: {old[:110]!r}")
        self.s = self.s.replace(old, new)
    @staticmethod
    def bounded(pattern):  # avoid slow scans of long encoded text
        return r"(?<![\w$])(\w{1,20})" + pattern[5:] if pattern.startswith(r"(\w+)") else pattern
    def rx(self, pattern, new, count=1, flags=0):
        pattern = self.bounded(pattern)
        self.s, n = re.subn(pattern, new, self.s, flags=flags)
        if n != count: raise SystemExit(f"{self.name}: expected {count}, found {n}: {pattern[:110]!r}")
    def name_of(self, pattern):
        found = set(re.findall(self.bounded(pattern), self.s))
        if len(found) != 1: raise SystemExit(f"{self.name}: helper not unique: {pattern!r} {found}")
        return found.pop()

helpers = re.findall(r"^function (gbk\w*)\(", MODULE, re.M)
if len(helpers) != len(set(helpers)): raise SystemExit("module.js: two helpers share one name")

def outcome_source(src):
    """The tested address comparison from B4. B2 never received it."""
    text = read(next(src.glob("Seed-Shifter-B4-*/release/expert.html")))
    a = text.index("function referenceOutcome("); b = text.index("\n}\n", a) + 3
    return text[a:b]

def toggle_source(src):
    """The passphrase Show button from B3. B2 never received it."""
    text = read(next(src.glob("Seed-Shifter-B3-*/release/expert.html")))
    a = text.index("let passMaskTimer;"); b = text.index("function Oa(e){", a)
    c = text.index("\nif (!e) {", b); d = text.index("function a(){maskTestPassphrase();", c)
    return text[a:b], text[c:d]

def example_source(src):
    """The worked public example from the B3 recovery card. B2 never received it."""
    text = read(next(src.glob("Seed-Shifter-B3-*/release/recovery-card.html")))
    a = text.index('<section class="pf-example"'); b = text.index("</section>\n", a) + len("</section>\n")
    return text[a:b]

def app(p, ed, page, outcome, toggle):
    B = p.name_of(r'(\w+)\("div","intro"')            # element
    K = p.name_of(r'(\w+)\("Start creating')           # button
    M = p.name_of(r'(\w+)\("Use raw bits only') if not (ed == "B4" and page == "expert") else "M"
    D = p.name_of(r'(\w+)\("Expert view')              # details
    H = p.name_of(r'(\w+)\("Record wallet settings"')   # heading
    pro = ed == "B4" and page == "expert"
    lab = ed in ("B2", "B4")

    # Shared module
    module = MODULE if lab else re.sub(r"// Wallet Lab only\..*?\n// End of Wallet Lab only\.\n", "", MODULE, flags=re.S)
    p.rep("function referenceGuard() {", module + (outcome if "function referenceOutcome(" not in p.s else "") + "function referenceGuard() {")

    # F-01. Ask before losing a backup or typed rolls.
    p.rx(r'(function \w+\(\)\{)(\w+\(\),(\w+)\(\),\3=\(\)=>\{\},\w+\.close\(\);for\(let e of)', r'\1gbkReset(),\2')
    p.rx(r'setInterval\((\w+),1e3\),performance', r'gbkGuard(),setInterval(\1,1e3),performance')
    p.rx(r'(window\.addEventListener\("popstate",\(\)=>\{\n)', r'\1        if(gbkHold())return;\n')
    p.rx(re.escape(K) + r'\("Clear session",(\w+)\)', K + r'("Clear session",\1,"","clear-hidden")')
    p.rep('("Clear & rehearse recovery",()=>{Zt(),rs("",undefined,true)}))}' if pro else '("Clear & rehearse recovery",()=>{Zt(),rs("")}))}',
          '("Clear & rehearse recovery",()=>{Zt(),rs("",undefined,true)},"","rehearse")),gbkMark("backup")}' if pro else
          '("Clear & rehearse recovery",()=>{Zt(),rs("")},"","rehearse")),gbkMark("backup")}')
    p.rx(r'("Discard entire batch & restart",\w+)\)', r'\1,"","discard-rolls")')
    p.rx(r'(an\(\(\)=>\{e\.fill\(""\),i\.value="",r\.replaceChildren\(\)\}\))\}' if page == "expert" else
         r'(\w+\(\(\)=>\{e\.fill\(""\),i\.value="",r\.replaceChildren\(\)\}\))\}', r'\1,gbkMark("shares")}')

    # Numbered BIP39 words, a written-copy check, then addresses.
    p.rep(f'let r={B}("pre","words",e);r.id="phrase";', 'let r=gbkWords(e);')
    p.rx(r'(?<=,)(\w+)\(r\),(\w+)\(' + H + r'\("Record wallet settings"\)', r'...gbkBackup(r,\1(r),\2(' + H + '("Record wallet settings")')
    p.rep('Compare with an independent wallet too."),i,o),', 'Compare with an independent wallet too."),i,o)),')
    p.rep('"Generated once. Leaving this screen clears the backup."', '"Write the words down now. This page shows them only once."')

    # SLIP39 result: steps, read-back, countdown, tolerant address check.
    p.rep('        if(records){\n            const picker=select("slip-pick",[])',
          '        let flow=null;\n        if(records){\n            const picker=select("slip-pick",[])')
    p.rep('            let timer;\n            const toggle=button("",()=>{', '            const clock=gbkClock(180,()=>mask()),names=[];\n            const toggle=button("",()=>{')
    p.rep('toggle.textContent="Conceal share";timer=setTimeout(()=>mask(),30000);', 'toggle.textContent="Conceal share";clock.start();')
    p.rep('mask=()=>{clearTimeout(timer);area.replaceChildren();area.hidden=true;toggle.textContent="Reveal share for 30 seconds";};',
          'mask=()=>{clock.stop();area.replaceChildren();area.hidden=true;toggle.textContent="Reveal share";};')
    p.rep('''for(const [g,[k,n]] of groups.entries())for(let i=1;i<=n;i++)
                picker.add(''', '''for(const [g,[k,n]] of groups.entries())for(let i=1;i<=n;i++)
                names.push(records.length===1?"your share":(groups.length>1?"group "+(g+1)+", ":"")+"share "+i),picker.add(''')
    p.rep('backup.append(toggle,area,numbered,showQr);result.append(backup);',
          '''backup.append(toggle,clock.node,area,numbered,showQr);
            flow=gbkFlow({items:names.map((name,i)=>({name,get text(){return records[i];}})),conceal:()=>mask(),
                current:()=>Math.max(0,picker.selectedIndex),select:i=>{picker.selectedIndex=i;mask();}});
            picker.onchange=()=>{mask();flow.sync();};
            result.append(flow.steps,backup,flow.card);''')
    p.rep('result.append(addresses,row(button("Clear & restore another"', 'result.append(flow?flow.unlock(addresses):addresses,row(button("Clear & restore another"')
    p.rep('button("Clear & start over",()=>switchMode(false))));\n        root.append(result);heading.focus();',
          'button("Clear & start over",()=>switchMode(false),"","slip-restart")));\n        root.append(result);heading.focus();\n        if(records)gbkMark("shares");')
    p.rep('const match=known&&known===first.address;', '''const state=known?referenceOutcome(known,first.address):"";
            const match=state==="match"||state==="no-checksum";''')
    p.rep('match?"First address matches exactly at the displayed path.":',
          '''match?"First address matches at the displayed path."+(state==="no-checksum"?" You entered it in one letter case, so its checksum was not checked.":""):
                state==="bad-checksum"?"The characters match, but the capital letters break the address checksum (EIP-55). Check your original record.":''')

    # F-05, F-08, F-11. Roll file with a byte order mark, confirmed copy, longer review.
    p.rep('new TextDecoder("utf-8",{fatal:true,ignoreBOM:true})', 'new TextDecoder("utf-8",{fatal:true,ignoreBOM:false})')
    a = p.s.index('const msg=p("Clipboard history and sync may retain copied rolls.");'); b = p.s.index('},"","slip-copy");', a)
    p.s = p.s[:a] + '''const copyBox=tag("div","stack");
        const copy=button("Copy rolls",()=>{
            if(copy.isConnected&&!document.hidden)gbkCopyRolls(copyBox,digits,()=>copy.isConnected&&!document.hidden&&!reviewBox.hidden);
        ''' + p.s[b:]
    p.rep('Keep them private."),copy,msg);', 'Keep them private."),copy,copyBox,rolling.node);')
    p.rep('let revealing=0,loadId=0', 'const rolling=gbkClock(180,()=>cover()),meter=gbkMeter();\n    let loadId=0')
    p.rep('clearTimeout(revealing);reviewBox', 'rolling.stop();reviewBox')
    p.rep('revealing=setTimeout(cover,30000);', 'rolling.start();')
    p.rep('const min=slipFloor(bits),n=digits.length;', 'const min=slipFloor(bits),n=digits.length;meter.set(n,min);')
    p.rep('rollPanel.append(guide,faceCount,', 'rollPanel.append(guide,faceCount,meter.node,')

    # F-09. Capital letters in shares and phrases.
    p.rx(r'(function \w+\(e\)\{)(if\(typeof e!="string"\|\|e\.length>400\|\|/\[\^a-z \\t\\r\\n\]/)', r'\1if(typeof e=="string")e=e.replace(/[A-Z]/g,letter=>letter.toLowerCase());\2')
    p.rep(r'i.value.trim().split(/[ \t\n\r]+/).join(" ")!==e[t]', r'i.value.trim().toLowerCase().split(/[ \t\n\r]+/).join(" ")!==e[t]')
    if ed == "B2":
        p.rep('throw new Error("Invalid mnemonic input.");return e.normalize("NFKD").trim().split(/\\s+/u).join(" ")}function',
              'throw new Error("Invalid mnemonic input.");return e.replace(/[A-Z]/g, letter => letter.toLowerCase()).normalize("NFKD").trim().split(/\\s+/u).join(" ")}function')
        p.rep('const lowercaseOnly = !!consent || true;', 'const lowercaseOnly = !!consent || false;')

    # F-10. Spaces around a pasted public key, in the page and its worker.
    p.rx(r'if\((\w+)\(t\),typeof e!="string"\|\|e\.length>300\)', r'if(\1(t),typeof e=="string"&&(e=e.trim()),typeof e!="string"||e.length>300)', 2)

    # F-07. Restore a complete fixed-size roll record in every edition.
    if not pro:
        convert = p.name_of(r'function (\w+)\(e,t\)\{let n=\w+\(e,t\),r=1n<<BigInt\(t\),i=6n\*\*')
        needed = p.name_of(r'let o=(\w+)\(e\),i=t==="digital"')
        a = p.s.index('{const restoreGuard=referenceGuard();'); b = p.s.index('("Restore & verify",', a)
        r = Page(p.name + " restore", p.s[a:b])
        r.rx(r'(binary:"Lab \\xB7 exact binary entropy")\}', r'\1,dice:"Dice rolls from this app"}')
        r.rx(r'let h=o\.value==="words"\?', f'let h=o.value==="dice"?gbkReplay(r.value,{convert},{needed}):o.value==="words"?')
        r.rx(r'(binary: "Backup · binary digits \(0 or 1\) without spaces or separators")', r'\1,\n            dice: "Backup · every dice roll in order, digits 1–6"')
        r.rx(re.escape(M) + r'\("Use raw bits only for recovery experiments\. Never invent words or use arbitrary text to generate a wallet\."\)',
             lambda m: m.group(0) + f',{D}("Restore from dice rolls",{M}("Choose Dice rolls from this app as the backup format. Enter the complete record: 55, 67, 80, 92 or 105 rolls for 12, 15, 18, 21 or 24 words. A Hybrid wallet also used device randomness, so its rolls cannot restore it. Use the words."),{M}("For other roll counts, or records made for SeedSigner, COLDCARD, Ian Coleman or Keystone, open Restore in B4 Pro Expert."))')
        p.s = p.s[:a] + r.s + p.s[b:]

    # F-04. B2 used an exact text comparison only.
    if ed == "B2":
        p.rep('const matches = references.map((value, index) => value === rows[index]?.address);',
              '''const outcomes = references.map((value, index) => referenceOutcome(value, rows[index]?.address));
            const matches = outcomes.map(item => item === "match" || item === "no-checksum");
            const checksumOnly = outcomes.includes("bad-checksum") && !outcomes.includes("mismatch");''')
        p.rep('if (!matches[index]) return "Mismatch";', 'if (!matches[index]) return outcomes[index] === "bad-checksum" ? "Invalid EIP-55 checksum" : "Mismatch";')
        p.rep('''const reason = mismatch
                    ? "Full''', '''const reason = checksumOnly
                    ? "The characters match, but the capital letters break the address checksum (EIP-55). Stop and recheck the original record."
                    : mismatch ? "Full''')
        p.rep('            const unit = rows.length === 1', '            if (outcomes.includes("no-checksum")) summary.textContent += " An address in one letter case matches, but its checksum was not checked.";\n            const unit = rows.length === 1')
        p.rep('Exact case is required.', 'Spaces around an address are ignored. A bc1 or tb1 address can be all small or all capital letters. Capital letters matter in other Bitcoin addresses.', 2)

    # Roll meter on the fixed-size screens.
    p.rx(r'(let o=[^;\n]*?i=t==="digital",)', r'\1gbkBar=gbkMeter(),')
    p.rx(r'("Hybrid batch":"Physical dice"\),l)\)', r'\1,gbkBar.node)')
    p.rx(r'(let (\w+)=[^;{}]*?,\w+=i\?o:\w+\(c\.value,o\)\.length;)', r'\1gbkBar.set(\2,o);')

    if pro: flexible(p)
    if lab: wallet_lab(p, page)
    followup(p, ed, page, toggle, K, M, D)
    open_points(p, ed, page, M)

    # Short version label that also fits a phone.
    p.rx(r'"v2\.5\.0 · (B\d) · R3\.1 D1 · S2\.1\.1"', rf'"v2.5.0 · \1 · {LABEL}"')

    # Home, grouped by what the user wants to do.
    T = p.name_of(r'(\w+)\("restore","Restore & verify"')
    p.rep('"BIP39   /   ENGLISH"', '"BIP39 words   /   SLIP39 shares"')
    p.rep('"Choose a randomness source, record a backup and rehearse recovery."', '"Make a backup, check your paper copy, then see the addresses."')
    p.rep('n("create"),"primary","create")', f'n("create"),"primary","create"),{K}("Create SLIP39 shares",n("slip39"),"","slip39")')
    p.rep('"Start creating   \\u2192"', '"Create BIP39 words"')
    p.rep(f'{T}("restore","Restore & verify"', f'{B}("h2","gbk-group","Check or restore"),{T}("restore","Restore BIP39 words"')
    p.rep(f'{T}("slip39","SLIP39 wallet","Create or restore 20- or 33-word shares.",n("slip39"))',
          f'{T}("slipRestore","Restore SLIP39 shares","Combine 20- or 33-word shares and check the address.",n("slip39-restore")),{B}("h2","gbk-group","Other tools")')
    p.rep('slip39:"M5 3h14v18H5zM9 8h6M9 12h6M9 16h3",', 'slip39:"M5 3h14v18H5zM9 8h6M9 12h6M9 16h3",slipRestore:"M5 3h14v18H5zM9 8h6M9 12h6M9 16h3",')
    if lab: p.rep(f'{T}("walletLab"', f'{B}("h2","gbk-group","Experimental"),{T}("walletLab"')

    # Short notice on every page.
    build = {"B2": "2", "B3": "3", "B4": "4 Pro"}[ed]
    p.rx(r'"Experimental Build [^"]*"', f'"Experimental Build {build} / {page.title()}. Practice only: no real recovery words, no real funds, no connected devices.' + (' Hide now also closes Wallet Lab."' if lab else '"'))

def followup(p, ed, page, toggle, K, M, D):
    """Fixes for the audit of the S2.1.2 draft (finding numbers SSF)."""
    pro = ed == "B4" and page == "expert"
    screen = p.name_of(r'(\w+)\("Legacy tools"')
    warn = p.name_of(r'(\w+)\("Only reveal in private\. Write the words')

    # SSF-01. Split backup and SLIP39 shares can have identical settings. Ask before any address.
    p.rep('return {phrase,group,required,count,member,threshold,length:words.length,',
          '// This is the Split backup layout. A SLIP39 wallet can have it too.\n'
          '    const split=count===1&&required===1&&threshold===2&&(b&31)===17;\n'
          '    return {phrase,group,required,count,member,threshold,split,length:words.length,')
    drill = p.name_of(r'(\w+),"","drill"\)')
    p.rep('            await selfTest();\n            if(!current())return;\n            result=restore?',
          '''            await selfTest();
            if(!current())return;
            const entered=restore?nativeShareSet(lines):[];
            if(entered[0]?.split){
                const kind=await gbkKind();
                if(!current())return;
                if(kind==="split"){DRILL(entered.map(item=>item.phrase));return;}
                if(kind!=="slip39"){
                    progress.replaceChildren();action.disabled=false;action.focus({preventScroll:true});
                    warn("No addresses shown. Look for the backup type on your paper, then try again.");return;
                }
            }
            result=restore?'''.replace("DRILL", drill))
    p.rx(r'function ' + drill + r'\(\)\{(\w+)\(\);let e=', 'function ' + drill + r'(given){\1();let e=')
    p.rx(r'(?<=,)\w+=\w+\((?=\w+\("Backup profile",e\))', lambda m: m.group(0) + warn +
         '("SLIP39 wallet shares look the same but do not belong here. This page would turn them into BIP39 words for a different wallet. For shares made with Create SLIP39 shares or in another SLIP39 wallet, use Restore SLIP39 shares."),')
    p.rx(r't\.required=true;(?=' + screen + r'\("Fresh recovery drill",)',
         't.required=true;if(Array.isArray(given)){e.value=e.options[1].value;[n.value,r.value]=given;}')
    p.rep('"All prior inputs cleared. Test one pair at a time, in either order."', 'Array.isArray(given)?"Your two shares are filled in. Choose the recorded set size, then continue.":"All prior inputs cleared. Test one pair at a time, in either order."')
    p.rx(r'(?<=,)\w+\(\w+\("Transcribe one share"\),', lambda m: m.group(0) + M +
         r'("Write this on the same paper: Split backup shares \xB7 BIP39 Entropy EN v1 \xB7 share "+(t+1)+" of "+e.length+" \xB7 any 2 needed. SLIP39 wallet shares look the same."),')
    p.rep('p("Review each share separately. Save the order of the words. Do not photograph or sync them.")',
          'p("Review each share separately. Save the order of the words. Do not photograph or sync them."),p("Write this on the same paper: SLIP39 wallet shares. Split backup shares look the same.")')

    # SSF-04. Another randomness source starts an empty record. Ask first.
    p.rep('source.onchange=clearDice;', '''let held=source.value;
    source.onchange=()=>{
        const next=source.value;
        if(next===held)return;
        if(!gbkRolls()){clearDice();return;}
        source.value=held;
        gbkAskSource(()=>{source.value=next;clearDice();});
    };''')
    p.rep('const kind=source.value,bits=Number(length.value)', 'const kind=held=source.value,bits=Number(length.value)')
    p.rep('Switching randomness clears entered rolls.', 'The page asks before another randomness source erases entered rolls.')

    # SSF-05, SSF-08. Dice restore: open the help, and say on the result what a roll record cannot do.
    if pro:
        p.rep('panel.firstElementChild.after(dicePanel.banner());', 'panel.firstElementChild.after(dicePanel.banner(), gbkDiceNote());')
    else:
        p.rep('{const restoreGuard=referenceGuard();let ', '{const restoreGuard=referenceGuard();let diceHelp,')
        p.rep(D + '("Restore from dice rolls",', 'diceHelp=' + D + '("Restore from dice rolls",')
        p.rx(r'(dice: "Backup · every dice roll in order, digits 1–6"\n\s*\}\[o\.value\])', r'\1;diceHelp.open=o.value==="dice"')
        p.rep('open Restore in B4 Pro Expert."))', 'open Restore in B4 Pro Expert."),' + M + '("A roll record has no error check. One wrong digit opens a different wallet without an error. Compare the first address with your written record. "+gbkRollPolicy()))')
        p.rx(r'V=>\{d\.replaceChildren\((?=\w+\(V,y,\w+,s\.value,null,restoreGuard)', 'V=>{d.replaceChildren(...(o.value==="dice"?[gbkDiceNote()]:[]),')

    # SSF-06. One rule for kept roll records.
    p.rep('Extra rolls cannot correct bias. Do not keep a roll log.', 'Extra rolls cannot correct bias. "+gbkRollPolicy(!!s)+"')
    p.rep('s ? rollRecoveryNote(true) : "")', 's ? rollRecoveryNote(true) : gbkRollPolicy())')
    if pro:
        p.rep('mm(bytes,pass,plan,pattern.textContent,notes);', 'mm(bytes,pass,plan,pattern.textContent,notes,withDevice?"":gbkRollPolicy());')
        p.rep('" words. A count alone cannot prove randomness."', '" words. A count alone cannot prove randomness. "+gbkRollPolicy()')
        p.rep('mm(bytes,l,d,"",replay.banner());', 'mm(bytes,l,d,"",replay.banner(),gbkRollPolicy());')

    # SSF-13. Show and hide the typed passphrase in B2 too.
    if ed == "B2":
        p.rep('function Oa(e){', toggle[0] + 'function Oa(e){')
        p.rep('function a(){if(r.checked)return"";if(!t.value||t.value.length>1024',
              toggle[1] + 'function a(){maskTestPassphrase();if(r.checked)return"";if(!t.value||t.value.length>1024')

    # SSF-16. The form clears old messages on every change. Fail after that, so the message stays.
    p.rep('if(item.size>40000)throw new Error();', 'if(item.size>40000){await new Promise(done=>setTimeout(done,0));throw new Error();}')

    # SSF-19. Revealed BIP39 words hide after three minutes, like shares and rolls.
    p.rx(r'(function \w+\(e\)\{let t=\w+\("div"\),)(n=' + K + r'\("Reveal words",\(\)=>\{if\(t\.childElementCount\)\{)',
         r'\1clock=gbkClock(180,()=>n.dispatchEvent(new Event("conceal-secret")),()=>n),\2clock.stop(),')
    p.rep('n.textContent="Conceal words"},"","reveal");', 'n.textContent="Conceal words",clock.start()},"","reveal");')
    p.rep('n.addEventListener("conceal-secret", () => {\n', 'n.addEventListener("conceal-secret", () => {\n        clock.stop();\n')
    p.rep('Keep any passphrase separately."),n,t)}', 'Keep any passphrase separately."),n,clock.node,t)}')

    # SSF-20. Give keyboard users a place to continue when a panel goes away.
    p.rep('&&!document.hidden&&!reviewBox.hidden);\n', '&&!document.hidden&&!reviewBox.hidden,copy);\n')
    p.rep('const rolling=gbkClock(180,()=>cover())', 'const rolling=gbkClock(180,()=>cover(),()=>review)')
    p.rep('const clock=gbkClock(180,()=>mask())', 'const clock=gbkClock(180,()=>mask(),()=>toggle)')

    # SSF-18, SSF-24. A gate in front of Wallet Lab, and one warning in every place with account or device controls.
    if ed == "B3": return
    p.rx(r'"wallet-lab":\(\)=>(\w+)\(\),"send-offline":\(\)=>\1\("send-offline"\),\.\.\.e\?\{transfers:\(\)=>\1\("transfers"\)\}',
         rf'"wallet-lab":()=>gbkLab(()=>\1(),{screen}),"send-offline":()=>gbkLab(()=>\1("send-offline"),{screen}),...e?{{transfers:()=>gbkLab(()=>\1("transfers"),{screen})}}')
    p.s = p.s.replace("Do not sign or connect devices.", LAB)
    p.rep("Do not unlock accounts or sign.", LAB)
    if page == "expert": p.rep("Use a single gas price or import a MEW helper.", LAB + " Use a single gas price or import a MEW helper.")
    p.rep("Return to the launcher and choose Watch only for the public BIP84 example.", LAB + " For the public BIP84 example, go back and choose Watch only.")
    p.rep('"Choose an encrypted Ethereum V3 file. ', '"' + LAB + ' Choose an encrypted Ethereum V3 file. ')
    if page == "workbench": p.rep("Enter a gas price or import a MEW helper.", LAB + " Enter a gas price or import a MEW helper.")
    # Later steps (transfer, review and signature) show it under the heading.
    p.rx(r'(function \w+\((\w+),\w+,\.\.\.(\w+)\)\{\w+\(\);let (\S)=\w+\("h1","",\w+\);[^;]{0,700}?,\4),(?=\.\.\.\3\),\4\.focus)', r'\1,...(\2>1?[' + M + '("' + LAB + r'")]:[]),')
    p.rx(r'"Open a disposable account"\)', '"Open a disposable account"),' + M + '("' + LAB + '")')

def open_points(p, ed, page, M):
    """The findings S2.1.3 left open (SSF-14, SSF-15) and the audit's cosmetic list (SSC)."""
    pro = ed == "B4" and page == "expert"

    # SSF-15. Read phone photos. The first reader is the wallet's own. Wallet Lab keeps its strict one.
    a = p.s.index('Error("Unsupported still image")'); b = p.s.index("Unsupported image, QR mode or browser.", a)
    q = Page(p.name + " QR reader", p.s[a:b])
    q.rx(r'(function (\w+)\((\w+),(\w+)\)\{return\(Math\.min\(\3,\4\)<21\|\|)Math\.max\(\3,\4\)>2048\|\|\3\*\4>2097152\)', r'\1Math.max(\3,\4)>8192||\3*\4>50331648)')
    size = q.name_of(r'function (\w+)\(\w+,\w+\)\{return\(Math\.min\(')
    stop = q.name_of(r'\.length>20971520\)&&(\w+)\(\)') if ".length>20971520" in q.s else q.name_of(r'\.length<35\|\|\w+\.length>2097152\)&&(\w+)\(\)')
    q.rx(r'(function \w+\((\w+),(\w+)\)\{\(\3\.getUint32\(4\)!==218765834[^;]*?\)&&' + stop + r'\(\));let .*?\}return ' + stop + r'\(\)\}(?=function)',
         rf'\1;return{{...{size}(\3.getUint32(16),\3.getUint32(20)),type:"image/png"}}}}', flags=re.S)
    q.rx(r'(?<=\})function (\w+)\((\w+),(\w+)\)\{let \w+,\w+=0;for\(let \w+=2,.*?return ' + stop + r'\(\)\}(?=function)', lambda m: JPEG
         .replace("NAME", m[1]).replace("BYTES", m[2]).replace("VIEW", m[3]).replace("SIZE", size).replace("STOP", stop), flags=re.S)
    q.rx(r'(\.length<35\|\|\w+\.length)>2097152\)', r'\1>20971520)')
    q.rx(r'(async function \w+\((\w+)\)\{if\(!\2\.size\|\|\2\.size)>2097152\)', r'\1>20971520)')
    # Try a small copy first, then a larger one. Also look for a light code on a dark background.
    q.rx(r'function (\w+)\((\w+)\)\{let\{width:(\w+),height:(\w+),data:(\w+)\}=\2;if\(Math\.min\(\3,\4\)<21\|\|Math\.max\(\3,\4\)>1024\)',
         r'function \1(\2,limit=1024){let{width:\3,height:\4,data:\5}=\2;if(Math.min(\3,\4)<21||Math.max(\3,\4)>limit)')
    q.rep('inversionAttempts:"dontInvert"', 'inversionAttempts:"attemptBoth"')
    read_one = q.name_of(r'function (\w+)\(\w+,limit=1024\)')
    fit = q.name_of(r'function (\w+)\(\w+,\w+\)\{let \w+=Math\.min\(1,1024/')
    q.rx(r'(function ' + fit + r'\((\w+),(\w+))\)(\{let \w+=Math\.min\(1,)1024/', r'\1,limit=1024)\4limit/')
    q.rx(r'try\{if\((\w+)\.width!==(\w+)\|\|\1\.height!==(\w+)\)throw Error\(\);let\{w:(\w+),h:(\w+)\}=' + fit + r'\(\2,\3\),(\w+)=new OffscreenCanvas\(\4,\5\),(\w+)=\6\.getContext\("2d"\);if\(!\7\)throw Error\(\);'
         r'\7\.fillStyle="#fff",\7\.fillRect\(0,0,\4,\5\),\7\.drawImage\(\1,0,0,\4,\5\);let (\w+)=\7\.getImageData\(0,0,\4,\5\);return \6\.width=\6\.height=0,\8\}',
         r'try{const wide=\1.width,high=\1.height;if(!(wide===\2&&high===\3||wide===\3&&high===\2))throw Error();'
         r'for(const limit of[1024,2048]){let{w:\4,h:\5}=' + fit + r'(wide,high,limit),\6=new OffscreenCanvas(\4,\5),\7=\6.getContext("2d");if(!\7)throw Error();'
         r'\7.imageSmoothingQuality="high",\7.fillStyle="#fff",\7.fillRect(0,0,\4,\5),\7.drawImage(\1,0,0,\4,\5);let \8=\7.getImageData(0,0,\4,\5);\6.width=\6.height=0;'
         r'let found;try{found=' + read_one + r'(\8,limit)}finally{\8.data.fill(0)}if(found||Math.max(wide,high)<=limit)return found}return null}')
    q.rx(r'try\{let (\w+)=(\w+) instanceof File\?await (\w+)\(\2\):\2,(\w+)=' + read_one + r'\(\1\);\1\.data\.fill\(0\),',
         r'try{let \4;if(\2 instanceof File)\4=await \3(\2);else try{\4=' + read_one + r'(\2)}finally{\2.data.fill(0)}')
    p.s = p.s[:a] + q.s + p.s[b:]
    end = p.s.index("Image must be up to 2 MiB."); tail = Page(p.name + " QR dialog", p.s[a:end + 40])
    tail.rx(r'(Decoder time limit exceeded\."\)\}),2500\),(\w+) instanceof ImageData', r'\1,\2 instanceof ImageData?2500:15000),\2 instanceof ImageData')
    tail.rx(r'\.size>2097152\)return (\w+)\("Image must be up to 2 MiB\."', r'.size>20971520)return \1("Image must be up to 20 MiB."')
    p.s = p.s[:a] + tail.s + p.s[end + 40:]
    p.rep("Use a simple PNG or baseline JPEG without metadata. Up to 2 MiB, 2048 px per side and 2 megapixels. Close to enter manually.",
          "Use a sharp PNG or JPEG photo with one code. Up to 20 MiB, 8192 px per side and 50 megapixels. If it is not read, crop it closer or close this and enter it manually.")

    # SSF-14. Without a reference, exports and words need one deliberate step after Restore.
    p.rep('i.append(s),reveal&&i.append(reveal()),i}', 'i.append(...gbkUnconfirmed(!!reveal&&!n.length,i,[s,...reveal?[reveal()]:[]])),i}')

    # SSC-03. A reference that is not an address points at the typed text, not at the backup.
    p.rep('    return "mismatch";\n}', '    return gbkIsAddress(text) ? "mismatch" : "not-address";\n}')
    if ed == "B2":
        p.rep('            const mismatch = matches.includes(false);\n', '            const notAddress = outcomes.includes("not-address") && !outcomes.includes("mismatch");\n            const mismatch = matches.includes(false);\n')
        p.rep('outcomes[index] === "bad-checksum" ? "Invalid EIP-55 checksum" : "Mismatch"', 'outcomes[index] === "not-address" ? "Reference is not a valid address" : outcomes[index] === "bad-checksum" ? "Invalid EIP-55 checksum" : "Mismatch"')
        p.rep('const reason = checksumOnly\n', 'const reason = notAddress\n                    ? "A reference is not a valid address. Check it for a typing mistake against your written record. This says nothing about the backup."\n                    : checksumOnly\n')
    else:
        p.rep('            let checksumError = false;\n', '            let checksumError = false;\n            let notAddress = false;\n')
        p.rep('''                } else if (result === "bad-checksum") {
''', '''                } else if (result === "not-address") {
                    notAddress = true;
                    labels[row] = "Reference is not a valid address";
                } else if (result === "bad-checksum") {
''')
        p.rep("if (mismatch || checksumError) {", "if (mismatch || checksumError || notAddress) {")
        p.rep('mismatch ? "mismatch" : checksumError ? "checksum" : "pending"', 'mismatch ? "mismatch" : checksumError || notAddress ? "checksum" : "pending"')
        p.rep(': checksumError ? "Stop and recheck the original record."', ': notAddress ? "A reference is not a valid address. Check it for a typing mistake against your written record. This says nothing about the backup."\n                    : checksumError ? "Stop and recheck the original record."')
    p.rep('                state==="bad-checksum"?', '                state==="not-address"?"What you typed is not a valid address. Check it for a typing mistake against your written record. This says nothing about the shares.":\n                state==="bad-checksum"?')

    # SSC-01. The same help with dice in every edition.
    if ed == "B2":
        p.rep('function y(){rollControls?.refresh();', PATTERN + 'function y(){rollControls?.refresh();')
        p.rx(r'try\{let (\w)=(\w+)\(i\?f:a\.value,o\)\.length,', r'try{const batchRolls=\2(i?f:a.value,o);if(!i)checkPattern(batchRolls);let \1=batchRolls.length,')
        p.rx(r'catch\((\w)\)\{l\.textContent="Check roll entry\."', r'catch(\1){checkPattern("");l.textContent="Check roll entry."')
        p.rx(r'(?<=,)h=(\w+)\((\w+)\(i\?"Digital dice":s\?"Hybrid batch":"Physical dice"\),l,gbkBar\.node\)', r'batchCaution=document.createElement("p"),h=\1(\2(i?"Digital dice":s?"Hybrid batch":"Physical dice"),l,gbkBar.node,batchCaution)')
        p.rep('s ? rollRecoveryNote(true) : gbkRollPolicy())}finally', '(s ? rollRecoveryNote(true) : gbkRollPolicy())+(batchCaution.textContent?" "+batchCaution.textContent:""))}finally')
    if not pro:
        p.rx(r'(l\.textContent=(\w)\+" / "\+o\+\(i\?" rolls":" first \\xB7 "\+p\+" / "\+o\+" second"\)),(\w)\.disabled=\2!==o\|\|p!==o\}',
             lambda m: f'{m[1]};const differ=!i&&{m[2]}===o&&p===o&&gbkDigits(a.value)!==gbkDigits(c.value);if(differ)l.textContent="Entries differ. Check the second entry.";{m[3]}.disabled={m[2]}!==o||p!==o||differ}}')
    if pro:
        p.rep("Check the record. Never edit or pad a batch.", "This record alone never made a wallet. Check every roll against your paper and do not change a digit to make it fit. If you added rolls when you made the wallet, enter all of them.")
        p.rep("meter.set(count,adviceTarget(key,bits));", "meter.set(count,adviceTarget(key,bits),fairRollTarget(bits));")

    # SSC-08. Digital dice have no second entry.
    p.rep('digits copied. Retype the second entry independently.");', 'digits copied. " + (which === "digital" ? "Clear your clipboard history separately." : "Retype the second entry independently."));')

JPEG = ('function NAME(BYTES,VIEW){for(let at=2,seen=0;at+10<=BYTES.length&&seen++<512;){BYTES[at]!==255&&STOP();const kind=BYTES[at+1];if(kind===255){at++;continue}'
        'const span=VIEW.getUint16(at+2);(span<2||at+2+span>BYTES.length)&&STOP();'
        'if(kind>=192&&kind<=194){(BYTES[at+4]!==8||![1,3].includes(BYTES[at+9]))&&STOP();return{...SIZE(VIEW.getUint16(at+7),VIEW.getUint16(at+5)),type:"image/jpeg"}}'
        '(kind>=224&&kind<=239||[196,219,221,254].includes(kind))||STOP();at+=2+span}return STOP()}')

# The dice pattern warning of B3 and B4, unchanged.
PATTERN = """batchCaution.id = "dice-caution";
batchCaution.className = "warning";
batchCaution.setAttribute("role", "status");
batchCaution.hidden = true;
function patternedBatch(rolls) {
  const counts = [0, 0, 0, 0, 0, 0, 0];
  for (const face of rolls) {
    if (++counts[face] * 2 >= rolls.length) return true;
  }
  for (let period = 2; period <= 12; period++) {
    if (rolls.startsWith(rolls.slice(period), 0)) return true;
  }
  return false;
}
function checkPattern(rolls) {
  const warn = rolls.length === o && patternedBatch(rolls);
  batchCaution.hidden = !warn;
  batchCaution.textContent = warn
    ? "Unusual dice pattern. Invented rolls can make a wallet predictable. "
      + "Keep genuine rolls as thrown, even when they look unusual. Use disposable examples only."
    : "";
}
"""

def flexible(p):
    """B4 Expert flexible dice."""
    p.rep('function needsDevice(method,bits,count) {', '''// Advice only. At these counts the original rule rejects fewer than 1 in 1,000 records.
// The fairRollTarget minimum still decides when device randomness is added.
function adviceTarget(method,bits) {
    return method === "seed" ? {128:53,160:65,192:78,224:91,256:102}[bits] : fairRollTarget(bits);
}
function needsDevice(method,bits,count) {''')
    p.rep('function weakNotice(bits,count,mixed,finished) {\n    const target=fairRollTarget(bits);', 'function weakNotice(bits,count,mixed,finished,method) {\n    const target=adviceTarget(method,bits);')
    p.rep('P("strong","","CAUTION — WEAK SEED")', 'P("strong","",mixed?"These rolls alone are too few":"CAUTION — WEAK SEED")')
    p.rep('weakNotice(bits,count,mixed,false)', 'weakNotice(bits,count,mixed,false,key)')
    p.rep('weakNotice(bits,value.length,withDevice,true)', 'weakNotice(bits,value.length,withDevice,true,key)')
    p.rep('Aim for at least "+fairRollTarget(bits)+" fair', 'Aim for at least "+adviceTarget(selected.value,bits)+" fair')
    p.rep('''ct("Batch rejected","The original uniform sampling rule rejected this batch. Discard it and start again with independent rolls.",K("Start again",ns,"primary"));
                    return;''', 'gbkRetry(alertArea,value.length,!digital&&!solo,digital);\n                    return;')
    p.rep('K("Discard rolls & restart",ns)', 'K("Discard rolls & restart",ns,"","discard-rolls")')
    p.rep('de(le(digital?"Digital dice":"Physical dice"),total)', 'de(le(digital?"Digital dice":"Physical dice"),total,meter.node)')
    p.rep('const total=P("p","counter");', 'const total=P("p","counter"), meter=gbkMeter();')
    p.rep('            const weak=count>0 && count<fairRollTarget(bits);', '            meter.set(count,adviceTarget(key,bits));\n            const weak=count>0 && count<fairRollTarget(bits);')
    # F-06. Short records were mixed with device randomness when created here.
    p.rep('return [label, why + "Hashing adds no randomness.', '''const mixed = rolls.length > 0 && rolls.length < fairRollTarget(bits) ?
            "If you made this record in Seed Shifter, device randomness was mixed in. These rolls then open a different wallet. Use the words. " : "";
        return [label, mixed + why + "Hashing adds no randomness.''')

def wallet_lab(p, page):
    """F-12 one clear warning. F-13 more keystore files and clearer errors."""
    known = [
        ("Wallet Lab is outside this exercise. Do not sign or connect devices.", "Wallet Lab is experimental and has had no outside security audit. " + LAB),
        ("Outside this exercise, including Sepolia. Do not sign or connect devices.", "No outside security audit. " + LAB),
        ("Sepolia \\xB7 Outside this exercise. Hardware tests used simulations only.", "Sepolia test network. Hardware tests used simulations only."),
        ("Outside this exercise. Hardware tests used simulations only.", "No outside security audit. " + LAB + " Hardware tests used simulations only."),
        ("Device connection outside this exercise", "Device connection \\xB7 experimental"),
        ("Hardware signing outside this exercise", "Hardware signing \\xB7 experimental"),
        ("Sepolia example outside this exercise", "Sepolia example \\xB7 experimental"),
        ("Software accounts outside this exercise", "Software accounts \\xB7 experimental"),
        ("Leave transfer and account controls alone.", "Experimental. No outside security audit. " + LAB),
        ("Token transfers are outside this exercise. Do not unlock accounts.", "Token transfers are experimental. " + LAB),
        ("Use 1 wei through 1 ETH for this exercise.", "Enter an amount from 1 wei to 1 ETH."),
    ]
    for old, new in known: p.s = p.s.replace(old, new)
    if re.search(r"this exercise", p.s): raise SystemExit(p.name + ": exercise wording left")

    p.rx(r'(\w+)\(t,"version","id","address",n\);let r=t\.get\("id"\)', r'\1(t,"version","id",n,...(t.has("address")?["address"]:[]));let r=t.get("id")')
    p.rep('ne(typeof o=="string"&&/^[a-fA-F0-9]{40}$/.test(o));', 'ne(o===void 0||typeof o=="string"&&/^(0x)?[a-fA-F0-9]{40}$/.test(o)),o=o?.slice(-40);')
    p.rx(r'let d=(\w+)\(c\.get\("salt"\),32\);', r'let x=c.get("salt");ne(typeof x=="string"&&x.length>=32&&x.length<=64&&x.length%2===0);let d=\1(x,x.length/2);')
    p.rep('ne(u===i||u.toLowerCase()===i);', 'ne(i===void 0||u===i||u.toLowerCase()===i);')
    p.rx(r'let n,r,o,s;try\{ne\(typeof window>"u"', 'let n,r,o,s,k=0;try{ne(typeof window>"u"')
    p.rep('ne(a);let{address:i,', 'ne(a),k=1;let{address:i,')
    p.rx(r'=(\w+)\(e\);n=new TextEncoder\(\)\.encode\(t\)', r'=\1(e);k=2,n=new TextEncoder().encode(t)')
    generic = 'throw Error("Could not unlock this keystore. Check the file, supported settings and password.")'
    p.rep('y}catch{' + generic, 'y}catch{throw Error(k===1?"Unsupported keystore file. See Supported files and privacy, or export the account again from its wallet.":k===2?"Could not unlock this keystore. The password is wrong or the file is damaged.":"Could not unlock this keystore. Check the password and the browser.")')
    p.rep('.decode(t),e.password)}catch{' + generic, '.decode(t),e.password)}catch(n){throw n instanceof Error&&/^(Could not unlock|Unsupported) /.test(n.message)?n:Error("Unsupported keystore file. Choose one V3 JSON file up to 16 KiB.")')
    p.rep('/^(Could not unlock this keystore\\\\. Check the file, supported settings and password\\\\.$|', '/^(Could not unlock this keystore\\\\. |Unsupported keystore file\\\\. |')
    p.rep('"Single-account V3 with an address, AES-128-CTR and bounded scrypt or PBKDF2-HMAC-SHA256 settings. Extra fields,', '"Single-account V3 with AES-128-CTR, a 16- to 32-byte salt and bounded scrypt or PBKDF2-HMAC-SHA256 settings. If the file has no address, compare the address shown after unlocking with your own record. Extra fields,')

def digest(data): return "sha256-" + base64.b64encode(hashlib.sha256(data.encode()).digest()).decode()

def reseal(html, name):
    """Recompute every pinned script and style hash."""
    blocks = {k: re.findall(rf'<{k}>(.*?)</{k}>', html, re.S) for k in ("script", "style")}
    for kind, key in (("script", "script-src"), ("style", "style-src")):
        want = " ".join(f"'{digest(b)}'" for b in blocks[kind])
        m = re.search(key + r"((?: 'sha256-[A-Za-z0-9+/=]+')+)", html)
        if not m or len(m.group(1).split()) != len(blocks[kind]): raise SystemExit(f"{name}: unexpected {key}")
        html = html.replace(m.group(0), key + " " + want, 1)
    return html

def page_text(path, ed, outcome, toggle, kind, example):
    name = path.stem
    html = read(path); label = f"{path.parent.parent.name}/{name}"
    if name in ("expert", "workbench"):
        parts = html.rsplit("<script>", 1); code, tail = parts[1].split("</script>", 1)
        key = (ed, name, hashlib.sha256(code.encode()).hexdigest())
        if key not in DONE:  # the same application code is in three packages
            q = Page(label, code); app(q, ed, name, outcome, toggle); DONE[key] = q.s
        html = parts[0] + "<script>" + DONE[key] + "</script>" + tail
        html = html.replace("</style>", STYLE + "</style>", 1)
    h = Page(label, html)
    if name == "watch-only":
        build = {"B2": "2", "B3": "3", "B4": "4 Pro"}[ed]
        h.rx(r'"Experimental Build [^"]*"', f'"Experimental Build {build} / Watch only. Practice only. Choose Load public BIP84 example to start."')
        h.rx(r'"v2\.5\.0 · (B\d) · R3\.1 D1"', rf'"v2.5.0 · \1 · {LABEL}"')
        h.rx(r'if\((\w+)\(t\),typeof e!="string"\|\|e\.length>300\)', r'if(\1(t),typeof e=="string"&&(e=e.trim()),typeof e!="string"||e.length>300)', 2)
    if name in ("watch-only", "recovery-card", "wallet-record"):
        h.rx(r'(<title>[^<]*)</title>', r'\1 · SLIP39 ' + LABEL + '</title>')
    if name in ("recovery-card", "wallet-record"):
        h.rx(r'(<span class="pf-edition">.*?R3\.1)</span>', r'\1 · ' + LABEL + '</span>')
    if name == "wallet-record": record(h)
    if name == "recovery-card": card(h, example)
    navigation(h, name, kind == "single", kind == "Collection")
    if name == "index": h.rep('<span class="tag">Open preview →</span>', '<span class="tag">Open SLIP39 →</span>')
    if name == "index" and ed in ("B2", "B4"):
        h.rep("Signing controls are outside this exercise.", "Wallet Lab has had no outside security audit.")
    h.s = h.s.replace(OLD + " preview", LABEL).replace(OLD, LABEL)
    return reseal(h.s, label)

def navigation(h, name, standalone, collection):
    """SSC-07, SSC-09 and SSC-12. Theme for the SLIP39 link, a way back, no outside link on tool pages."""
    tool = name in ("expert", "workbench", "watch-only", "recovery-card", "wallet-record")
    if name in ("index", "chooser"):
        h.rx(r'\(\?:word-list\|create\|restore\)', '(?:word-list|create|restore|slip39)')
    if name == "chooser": return
    if not standalone and not collection:
        h.rx(r'    const companion = document\.createElement\("a"\);\n(?:    companion\.[^\n]*\n)+', '')
        h.rep("nav.append(home, companion);", "nav.append(home);")
        h.rx(r' \.collection-nav a:last-child\{margin-left:auto\}\n', '')
        h.rx(r' \.collection-nav a:last-child:after\{[^\n]*\n', '')
    if standalone and tool:
        paper = name in ("recovery-card", "wallet-record")
        h.rx(r'(    const destination = [^\n]*\n)', lambda m: m[1] + BACK.replace("WRAP", "pf-wrap" if paper else "wrap").replace("AFTER", ".pf-mast" if paper else "header"))
        h.rep('      if (!landing) return;\n      const mode = allow(picker.value);\n      const query = mode === "auto" ? "" : "?theme=" + mode;\n',
              '      const mode = allow(picker.value);\n      const query = mode === "auto" ? "" : "?theme=" + mode;\n      home.href = "../index.html" + query;\n      if (!landing) return;\n')
        h.rep("</style>", BACK_STYLE + "</style>")

BACK = """    const nav = document.createElement("nav");
    nav.className = "collection-nav WRAP";
    nav.setAttribute("aria-label", "Start page");
    const home = document.createElement("a");
    home.textContent = "Start page";
    nav.append(home);
    document.querySelector("AFTER").after(nav);
    home.addEventListener("click", event => {
      if (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
      const privateSession = document.getElementById("session") && !document.body.classList.contains("demo");
      if ((privateSession || document.body.classList.contains("lab")) &&
          !window.confirm("Return to the start page? Leaving clears this session and any unsaved work.")) event.preventDefault();
    });
"""
BACK_STYLE = """
.collection-nav{display:none}
@media screen {
 .collection-nav{display:flex;flex-wrap:wrap;align-items:center;gap:3px 12px;margin:0 auto;padding-top:7px}
 .collection-nav a{display:inline-flex;align-items:center;gap:8px;min-height:38px;color:var(--teal,var(--accent,var(--ink)));text-decoration:none;font:600 .91rem/1.35 "Segoe UI",Arial,sans-serif}
 .collection-nav a:hover{text-decoration:underline;text-underline-offset:4px}
 .collection-nav a:focus-visible{outline:3px solid var(--focus,Highlight);outline-offset:2px}
 .collection-nav a:before{content:"←" / "";font-size:1.14rem}
 .collection-nav+.strip.wrap{padding-top:4px}
}
"""

def card(h, example):
    """SSF-03. The recovery card explains native SLIP39 shares, not only Split backup shares."""
    mark = h.name_of(r'(<svg class="pf-tab"[^>]*><path[^>]*/></svg>)02</span>')
    named = "shamir-mnemonic 0.3.0" in h.s  # B3 and B4 already name the tested tools in section 02
    tools = "Tested offline with the same two libraries." if named else "Tested offline with the Python libraries shamir-mnemonic 0.3.0 and embit 0.8.0."
    kinds = '''<p><strong>Two kinds of shares look the same.</strong> &nbsp; Check the backup type on the record. Split backup (BIP39 Entropy EN v1): section 02. SLIP39 wallet: section 03. If the type is missing, try both and compare the first address.</p>
'''
    native = f'''<section class="pf-block"><h2 class="pf-heading"><span class="pf-key">{mark}03</span><span>Combine SLIP39 wallet shares</span></h2>
<p>Use this for shares from Create SLIP39 shares or another SLIP39 wallet. Combine the required shares of each required group with the exact <strong>SLIP39 passphrase</strong>, which is empty or 1 to 50 printable ASCII characters. A wrong passphrase gives another wallet without an error.</p>
<p>The 16 or 32 recovered bytes are the <strong>BIP32 seed itself</strong>. Do not turn them into BIP39 words. Do not add a BIP39 passphrase. {tools}</p>
</section>
'''
    h.rep('>04</span>', '>05</span>'); h.rep('>03</span>', '>04</span>')
    first = h.s.index("</section>", h.s.index(">01</span>"))
    h.s = h.s[:first] + kinds + h.s[first:]
    if named: h.rep(".\nNative SLIP-0039 wallet recovery can produce a different wallet.</p>", ".</p>")  # section 03 replaces it
    end = h.s.index("</section>\n", h.s.index(">02</span>")) + len("</section>\n")
    h.s = h.s[:end] + native + h.s[end:]
    # The longer card still prints on one A4 or Letter page.
    if not named: h.rep("</section>\n</main>", "</section>\n" + example + "</main>")  # SSC-04
    size = "--pf-space:2.1mm;font-size:9.5pt;line-height:1.23"
    h.rep("</style>", """
@page{size:auto;margin:10mm 12mm}
@media print{.paper[data-edition][data-form="recovery-card"]{SIZE}.paper p+p,.paper .pf-addresses+p{margin-top:.4em}.paper .pf-title{font-size:17pt}}
</style>""".replace("SIZE", size))
    h.rep("</div>\n</section>\n</main>", """</div>
<p>As <strong>SLIP39 wallet shares</strong> (section 03, empty passphrase), the first address at m/84'/0'/0'/0/0 is <b>bc1qsqs4ja3sm84vhtc7k3palld0nwga7tf47azjsq</b> instead.</p>
</section>
</main>""")

def record(h):
    """F-14 and SSF-01. Record the backup type and what a dice or SLIP39 wallet needs."""
    line = '''<dl class="pf-line"><div class="pf-col pf-thirds"><dt><span>SLIP39 groups needed (such as 1 of 1)</span><span class="pf-separator"> · </span><span>words in each share (20 or 33)</span><span class="pf-separator"> · </span><span>dice method and roll count, never the rolls</span></dt><dd><span></span><span></span><span></span></dd></div></dl>
<dl class="pf-line"><div><dt>SLIP39 shares needed in each group (such as group A: 2 of 3 · group B: 3 of 5)</dt><dd></dd></div></dl>
'''
    kind = '''<dl class="pf-line"><div class="pf-col pf-thirds"><dt><span>Backup type, mark one: BIP39 words</span><span class="pf-separator"> · </span><span>Split backup (BIP39 Entropy EN v1)</span><span class="pf-separator"> · </span><span>SLIP39 wallet shares</span></dt><dd><span></span><span></span><span></span></dd></div></dl>
'''
    h.rep("</style>", """
@media print{.paper{--pf-write:5.4mm}.paper[data-form="wallet-record"]{--pf-write:4.9mm}.paper[data-edition="B2"][data-form="wallet-record"]{--pf-write:5.9mm}}
</style>""")
    h.s = h.s.replace('<dl class="pf-line">', kind + '<dl class="pf-line">', 1)
    h.rx(r'<span>BIP39 passphrase required \(yes / no\)</span>', '<span>BIP39 or SLIP39 passphrase required (yes / no)</span>')
    if "Separate passphrase backup exists" not in h.s:  # SSC-06, B2
        h.rep('<dl class="pf-line"><div class="pf-col pf-thirds"><dt><span>Network or EVM chain ID</span>', '''<dl class="pf-line"><div class="pf-col pf-halves"><dt><span>Separate passphrase backup exists (yes / no)</span><span class="pf-separator"> · </span><span>storage or custody label only</span></dt><dd><span></span><span></span></dd></div></dl>
<dl class="pf-line"><div class="pf-col pf-thirds"><dt><span>Network or EVM chain ID</span>''')
    a = h.s.index("</section>")
    h.s = h.s[:a] + line + h.s[a:]

def sums(folder):
    files = sorted(f for f in names(folder) if f != "SHA256SUMS")
    write(folder / "SHA256SUMS", "".join(f"{sha(folder / f)}  {f}\n" for f in files))

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def pack(folder, target):
    """Same input gives the same ZIP."""
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(x for x in folder.rglob("*") if x.is_file()):
            info = zipfile.ZipInfo(f.relative_to(folder).as_posix(), (2026, 12, 24, 0, 0, 0))
            info.create_system = 3; info.compress_type = zipfile.ZIP_DEFLATED; info.external_attr = 0o644 << 16
            z.writestr(info, f.read_bytes())

def edition(folder, ed, outcome, toggle, kind, example):
    for f in [folder / "index.html", *sorted((folder / "release").glob("*.html"))]:
        write(f, page_text(f, ed, outcome, toggle, kind, example))
    start = folder / "START-HERE.txt"; write(folder / "HISTORY.txt", OLDER + read(start)); start.unlink()
    name = {"B2": "B2 Classic", "B3": "B3 Lite", "B4": "B4 Pro"}[ed]
    text = read(TEXT / "START-HERE.txt")
    text = re.sub(r"\[lab\](.*?)\[/lab\]\n", r"\1" if ed != "B3" else "", text, flags=re.S)
    text = re.sub(r"\[pro\](.*?)\[/pro\]\n", r"\1" if ed == "B4" else "", text, flags=re.S)
    text = re.sub(r"\[fixed\](.*?)\[/fixed\]\n", r"\1" if ed != "B4" else "", text, flags=re.S)
    write(start, text.replace("{name}", name).replace("{label}", LABEL))

def main(src, out):
    if out.exists(): raise SystemExit(f"{out} already exists. Choose a new folder.")
    if sha(BROADCASTER / "Seed-Shifter-Broadcast.html") != BROADCASTER_SUM: raise SystemExit("Unexpected Ethereum Broadcaster")
    outcome, toggle, example = outcome_source(src), toggle_source(src), example_source(src); out.mkdir(parents=True); zips = out / "downloads"; zips.mkdir()
    old, new = {}, {}
    def note(before, after, key):
        for n, f in names(before).items(): old[(key, n)] = sha(f)
        for n, f in names(after).items(): new[(key, n)] = sha(f)
    single = {}
    for ed in ("B2", "B3", "B4"):
        a = next(src.glob(f"Seed-Shifter-{ed}-*")); b = out / a.name.replace(OLD, NEW)
        shutil.copytree(a, b); edition(b, ed, outcome, toggle, "single", example); sums(b); single[ed] = (a, b)
        pack(b, zips / (b.name + ".zip")); note(a, b, ed)
    inner = {"B2": "Classic", "B3": "Lite", "B4": "Pro"}
    for kind in ("All", "Collection"):
        a = next(src.glob(f"Seed-Shifter-R3.1-*-{kind}")); b = out / a.name.replace(OLD, NEW)
        shutil.copytree(a, b); swap = {}
        chooser = Page(kind + " chooser", read(b / "index.html"))
        for ed in inner:
            z = b / ed / (inner[ed] + ".zip"); before = (sha(z), z.stat().st_size)
            edition(b / ed, ed, outcome, toggle, kind, example)
            shutil.copyfile(zips / (single[ed][1].name + ".zip"), z)
            sums(b / ed); swap[before[0]] = sha(z)
            chooser.s = chooser.s.replace(f"{before[1]:,} bytes", f"{z.stat().st_size:,} bytes")
            # SSC-05. One label per edition. Two old sizes can be the same as a new one.
            chooser.rx(rf'({inner[ed]}\.zip(?:</span><small class="web">| · ))\d+\.\d\d MB', rf'\g<1>{z.stat().st_size/1e6:.2f} MB', 2)
            row = f'<div><strong>START-HERE.txt</strong><code>{old[(ed, "START-HERE.txt")]}</code></div>'
            chooser.rep(row, f'<div><strong>HISTORY.txt</strong><code>{new[(ed, "HISTORY.txt")]}</code></div><div><strong>START-HERE.txt</strong><code>{new[(ed, "START-HERE.txt")]}</code></div>')
            for (e, name), h in old.items():
                if e == ed and name != "START-HERE.txt" and (e, name) in new and new[(e, name)] != h: swap[h] = new[(e, name)]
        chooser.rep("all 83 ", "all 84 ", 4)
        for h, n in swap.items():
            chooser.s = chooser.s.replace(h, n)
        chooser.rx(r'(Updated address comparisons</t[hd]>\s*<td[^>]*>(?:(?!</td>).)*</td>\s*<td)[^>]*>(?:(?!</td>).)*</td>', r'\1>Yes</td>', flags=re.S)
        chooser.s = chooser.s.replace(OLD + " preview", LABEL).replace(OLD, LABEL)
        navigation(chooser, "chooser", False, kind == "Collection")
        chooser.rx(r"[0-9a-f]{40}(/Ethereum-Broadcaster/downloads/Seed-Shifter-Broadcast-)0\.1\.1(\.zip)", rf"{BROADCASTER_COMMIT}\g<1>0.1.2\2")
        chooser.rep("Seed-Shifter-Broadcast-0.1.1.zip", "Seed-Shifter-Broadcast-0.1.2.zip")
        chooser.rep("<span>v0.1.1</span>", "<span>v0.1.2</span>"); chooser.rep("Ethereum Broadcaster 0.1.1 ZIP", "Ethereum Broadcaster 0.1.2 ZIP")
        # SSC-09. Larger targets for two small links.
        chooser.rep("</style>", '#guide a[href="#checksums"],a[href="TESTS.txt"]{display:inline-block;padding:4px 2px}\n[data-mode=download] a.offline{display:none}\n</style>')
        if kind == "Collection":
            for f in ("NOTICES.txt", "README.md", "Seed-Shifter-Broadcast.html"): shutil.copyfile(BROADCASTER / f, b / "Ethereum-Broadcaster" / f)
        write(b / "index.html", reseal(chooser.s, chooser.name))
        write(b / "HISTORY.txt", OLDER + read(b / "TESTS.txt")); shutil.copyfile(TEXT / "TESTS.txt", b / "TESTS.txt")
        sums(b); pack(b, zips / (b.name + ".zip"))
    write(zips / "SHA256SUMS.txt", "".join(f"{sha(z)}  {z.name}\n" for z in sorted(zips.glob("*.zip"))))
    print("built", len(list(zips.glob("*.zip"))), "packages in", out)

if __name__ == "__main__":
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
