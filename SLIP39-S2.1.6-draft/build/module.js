// S2.1.3. Guided backup check, leave guard, roll meter, share timer and backup type question.
// Plain DOM only. No network, storage, clipboard reads or randomness here.
function gbk(){return gbk.state??={unsaved:"",leaving:false,href:"",dialog:null,lab:false};}
function gbkNode(tag,cls,...kids){const node=document.createElement(tag);if(cls)node.className=cls;node.append(...kids);return node;}
function gbkButton(text,id,run,cls=""){const node=gbkNode("button",cls,text);node.type="button";node.id=id;node.onclick=run;return node;}
function gbkMark(kind){const state=gbk();state.unsaved=kind;state.href=location.href;}
// Every screen change clears the mark. Automatic clearing after 15 idle minutes never asks.
function gbkReset(){const state=gbk();state.unsaved="";state.lab=false;if(state.dialog?.open)state.dialog.close();}
function gbkRolls(){
    const page=document.querySelector("main");
    // Dice typed for a restore count until the result is on the page.
    const replay=page.querySelector("#inputMode")?.value==="dice"&&!page.querySelector("#dice-note")?["words"]:[];
    for(const id of ["first","slip-rolls",...page.querySelector("#dice-note")?[]:["dice-faces"],...replay]){
        const count=(document.getElementById(id)?.value||"").replace(/\s/g,"").length;
        if(count)return count;
    }
    for(const node of page.querySelectorAll("#roll-count,.counter,.roll-count")){
        const cover=node.closest("[hidden]"), count=/^\s*(\d+)/.exec(node.textContent);
        if((!cover||cover===page)&&count&&Number(count[1]))return Number(count[1]);
    }
    return 0;
}
function gbkPending(){return gbk().unsaved||(gbkRolls()?"rolls":"");}
function gbkAsk(leave,custom){
    const state=gbk(),kind=gbkPending();
    if(state.dialog?.open)return;
    const [title,text,no="Stay on this page",yes=kind==="rolls"?"Erase rolls":"Leave and erase"]=custom||{
        backup:["Leave without your backup?","These words are shown only once. After you leave, this page cannot show them again. Make sure they are on paper first."],
        shares:["Leave without your shares?","These shares are shown only once. After you leave, this page cannot show them again. Make sure every share is on paper first."],
        rolls:["Erase your dice rolls?","You have "+gbkRolls()+" rolls on this page. Leaving erases them, and this page cannot bring them back."]
    }[kind];
    const dialog=gbkNode("dialog",""),heading=gbkNode("h2","",title);
    dialog.id="leave-dialog";heading.id="leave-title";
    dialog.setAttribute("aria-labelledby","leave-title");
    const stay=gbkButton(no,"leave-no",()=>dialog.close(),"primary");
    const go=gbkButton(yes,"leave-yes",()=>{dialog.close();leave();},"gbk-danger");
    dialog.append(heading,gbkNode("p","",text),gbkNode("div","row",stay,go));
    dialog.addEventListener("close",()=>{dialog.remove();if(state.dialog===dialog)state.dialog=null;});
    document.body.append(dialog);state.dialog=dialog;dialog.showModal();stay.focus();
}
// Another randomness source starts an empty record. Ask before typed rolls are lost.
function gbkAskSource(change,why="Another randomness source starts with an empty record"){
    gbkAsk(change,["Erase your dice rolls?","You have "+gbkRolls()+" rolls on this page. "+why+", and this page cannot bring these rolls back.","Keep my rolls","Erase rolls"]);
}
// The same question before another choice in a list clears typed rolls. It runs before the page acts on the change.
function gbkHoldChoice(select,why){
    let held=select.value;
    select.addEventListener("input",event=>{
        const next=select.value;
        if(next===held)return;
        select.value=held;
        if(!gbkRolls()){select.value=held=next;return;}
        event.stopImmediatePropagation();select.dispatchEvent(new Event("change"));
        gbkAskSource(()=>{select.value=held=next;for(const type of ["input","change"])select.dispatchEvent(new Event(type,{bubbles:true}));},why);
    },true);
}
// A roll file replaces typed rolls only after a question.
function gbkReplace(rolls,put){
    if(!gbkRolls())return put();
    gbkAsk(put,["Replace your dice rolls?","You have "+gbkRolls()+" rolls on this page. The file has "+rolls.length+" and would replace them. This page cannot bring your rolls back.","Keep my rolls","Replace rolls"]);
}
// Some phones hand over a chosen file while the page still counts as hidden. Wait until it is back.
function gbkShown(){
    return document.hidden?new Promise(done=>document.addEventListener("visibilitychange",function back(){
        if(document.hidden)return;
        document.removeEventListener("visibilitychange",back);setTimeout(done,0);
    })):Promise.resolve();
}
// Split backup shares and SLIP39 wallet shares can have identical settings. Only the owner can tell them apart.
function gbkKind(){
    const state=gbk();
    if(state.dialog?.open)return Promise.resolve("");
    return new Promise(done=>{
        let answer="";
        const events=new AbortController(),dialog=gbkNode("dialog",""),heading=gbkNode("h2","","Which kind of shares are these?");
        dialog.id="kind-dialog";heading.id="kind-title";
        dialog.setAttribute("aria-labelledby","kind-title");
        const choice=(id,name,detail)=>{
            const button=gbkButton("",id,()=>{answer=id.slice(5);dialog.close();},"gbk-choice");
            button.append(gbkNode("strong","",name),gbkNode("span","",detail));return button;
        };
        dialog.append(heading,
            gbkNode("p","","Two kinds of shares look exactly the same. This page cannot tell them apart. The wrong choice opens a different wallet without an error."),
            choice("kind-slip39","SLIP39 wallet shares","Made with Create SLIP39 shares or in another SLIP39 wallet."),
            choice("kind-split","Split backup shares","Made from BIP39 words with Split backup (BIP39 Entropy EN v1)."),
            gbkNode("p","","Look for the backup type on your paper. If it is not there, try both kinds and compare the first address with your written record."),
            gbkNode("div","row",gbkButton("Cancel","kind-cancel",()=>dialog.close())));
        dialog.addEventListener("close",()=>{
            events.abort();dialog.remove();if(state.dialog===dialog)state.dialog=null;done(answer);
        });
        document.addEventListener("session-masked",()=>{answer="";dialog.close();},{signal:events.signal});
        document.body.append(dialog);state.dialog=dialog;dialog.showModal();dialog.querySelector("button").focus();
    });
}
// Wallet Lab only. It opens after a deliberate confirmation. Going back to the start closes it again.
function gbkLab(open,screen){
    const run=()=>{open();gbk().lab=true;};
    if(gbk().lab){run();return;}
    const agree=document.createElement("input"),go=gbkButton("Open Wallet Lab","lab-open",()=>{if(agree.checked)run();});
    agree.type="checkbox";agree.id="lab-agree";agree.autocomplete="off";go.disabled=true;
    agree.onchange=()=>{go.disabled=!agree.checked;};
    screen("Wallet Lab is closed","Experimental signing tools. You do not need them to practice a backup.",
        gbkNode("section","card",gbkNode("h2","","Before you open it"),
            gbkNode("p","warning","Leave Wallet Lab closed. Do not unlock accounts, sign or connect devices."),
            gbkNode("p","","It has had no outside security audit. Hardware tests used simulations only. Signing tools can move real funds."),
            gbkNode("label","check",agree,"I will use public test values only, with no real funds and no connected device."),
            gbkNode("div","row",gbkButton("Keep it closed","lab-back",()=>document.querySelector("main button.back").click(),"primary"),go)));
}
// End of Wallet Lab only.
function gbkGuard(){
    const state=gbk();state.href=location.href;
    const leaving="header button.brand,button.back,#clear,#clear-hidden,#session,#slip-switch,#slip-again,#slip-restart,#slip-open-create,#slip-open-restore,#slip-replay,#slip-reset,#rehearse,#discard-rolls,#drill";
    document.addEventListener("click",event=>{
        if(state.leaving||!(event.target instanceof Element))return;
        const button=event.target.closest("button");
        if(!button||!button.matches(leaving)||!gbkPending())return;
        event.preventDefault();event.stopImmediatePropagation();
        gbkAsk(()=>{state.leaving=true;try{button.click();}finally{state.leaving=false;}});
    },true);
    for(const type of ["click","input"])document.addEventListener(type,()=>{if(!state.dialog)state.href=location.href;},true);
    // The collection link has its own question. Do not ask twice.
    document.addEventListener("click",event=>{
        if(event.defaultPrevented||!(event.target instanceof Element)||!event.target.closest(".collection-nav a:first-child"))return;
        state.leaving=true;setTimeout(()=>{state.leaving=false;},1000);
    });
    window.addEventListener("beforeunload",event=>{if(!state.leaving&&gbkPending()){event.preventDefault();event.returnValue="leave";}});
}
// Browser Back has already changed the address. Put it back, then ask.
function gbkHold(){
    const state=gbk();
    if(state.leaving){state.leaving=false;return false;}
    if(!gbkPending())return false;
    try{history.pushState(null,"",state.href);}catch{return false;}
    gbkAsk(()=>{state.leaving=true;setTimeout(()=>{state.leaving=false;},1000);history.back();});
    return true;
}
function gbkWords(text,id="phrase"){
    const list=gbkNode("ol","words gbk-words");list.id=id;
    for(const word of text.split(" "))list.append(gbkNode("li","",word)," ");
    return list;
}
// Words from a written list. Numbers, brackets, dashes and full stops around a word do not matter.
function gbkTyped(text){
    return text.toLowerCase().split(/[\s,;]+/).map(word=>word.replace(/^[\d\p{P}\p{S}]+|[\d\p{P}\p{S}]+$/gu,"")).filter(Boolean);
}
// One flow for BIP39 words and SLIP39 shares: write down, check the copy, then addresses.
function gbkFlow({items,conceal,pass=false,current=()=>0,select=()=>{}}){
    const names=["Write it down","Check your copy","Addresses"];
    const steps=gbkNode("ol","gbk-steps",...names.map(name=>gbkNode("li","",gbkNode("span","",name))));
    steps.setAttribute("aria-label","Backup steps");
    const checked=items.map(()=>false);
    let after=null,skipped=false;
    const field=document.createElement("textarea");
    Object.assign(field,{id:"copy-check",rows:3,autocomplete:"off",spellcheck:false,autocapitalize:"none"});
    field.setAttribute("autocorrect","off");
    const caption=gbkNode("span",""),label=gbkNode("label","field",caption,field);
    const status=gbkNode("p","gbk-status");status.id="copy-status";status.setAttribute("role","status");
    status.tabIndex=-1; // keeps the place of keyboard users when the buttons go away
    field.setAttribute("aria-describedby",status.id);
    const verify=gbkButton("Check my copy","copy-verify",check,"primary");
    const skip=gbkButton("Skip for now","copy-skip",()=>{
        skipped=true;skip.hidden=true;if(after)after.hidden=false;
        say("Not checked. Check your paper before you leave this page.","warning");paint();status.focus({preventScroll:true});
    });
    const cover=gbkButton("Show what I typed","copy-show",()=>{cover.hidden=true;label.hidden=false;field.focus();});
    cover.hidden=true;
    const card=gbkNode("section","card gbk-check",gbkNode("h2","","Check your written copy"),
        gbkNode("p","","Type the words from your paper. The words above are hidden while you type. This finds a wrong or missing word while you can still fix it."),
        cover,label,status,gbkNode("div","row",verify,skip));
    card.id="copy-card";
    const done=()=>checked.every(Boolean);
    function say(text,cls=""){status.textContent=text;status.className="gbk-status"+(cls?" "+cls:"");}
    function paint(){
        const at=done()?2:1;
        [...steps.children].forEach((step,i)=>{
            step.classList.toggle("done",done()&&i<2);
            if(done()?i===2:skipped?i===2:i===0)step.setAttribute("aria-current","step");else step.removeAttribute("aria-current");
        });
        steps.classList.toggle("unchecked",skipped&&at===1);
    }
    function sync(){
        const i=current(),name=items[i].name;
        caption.textContent=checked[i]?name+" is already checked. You can check it again.":"Type "+name+" from your paper";
        field.value="";say("");
    }
    field.addEventListener("focus",conceal);
    field.addEventListener("input",()=>{
        conceal();
        const count=read().length;
        say(count?count+" of "+items[current()].text.split(" ").length+" words":"");
    });
    const read=()=>gbkTyped(field.value);
    function check(){
        const i=current(),want=items[i].text.split(" "),typed=read();
        if(!typed.length){say("Type the words from your paper first.","warning");field.focus();return;}
        const wrong=want.flatMap((word,k)=>typed[k]===word?[]:[k+1]);
        if(typed.length!==want.length||wrong.length){
            const first=wrong[0]??want.length+1;
            say(typed.length!==want.length?
                "You typed "+typed.length+" words, but there should be "+want.length+". The first difference is at word "+first+". Compare your paper with the words above.":
                (wrong.length===1?"Word "+first+" does not match.":"Words "+wrong.slice(0,5).join(", ")+(wrong.length>5?" and "+(wrong.length-5)+" more":"")+" do not match.")+" Compare your paper with the words above and correct it.","warning");
            return;
        }
        checked[i]=true;field.value="";
        const name=items[i].name;
        if(done()){
            gbk().unsaved="";
            label.hidden=verify.hidden=skip.hidden=cover.hidden=true;if(after)after.hidden=false;
            say((items.length>1?"All "+items.length+" shares match your written copies.":"Your written copy matches.")+
                (pass?" This check does not cover the passphrase. Write that down too, on a separate paper.":""),"success");
            status.focus({preventScroll:true});
        }else{
            const next=checked.indexOf(false);select(next,i);sync();
            say(name[0].toUpperCase()+name.slice(1)+" matches. Continue with "+items[next].name+".","success");
        }
        paint();
    }
    // A hidden screen must not leave typed words readable after someone else resumes.
    const events=new AbortController();
    function hide(){
        if(!field.isConnected){events.abort();return;}
        if(!field.value||label.hidden)return;
        label.hidden=true;cover.hidden=false;
    }
    document.addEventListener("session-masked",hide,{signal:events.signal});
    document.addEventListener("visibilitychange",()=>{if(document.hidden)hide();},{signal:events.signal});
    window.addEventListener("beforeprint",hide,{signal:events.signal});
    sync();paint();
    return {steps,card,sync,unlock(node){after=node;after.hidden=!(done()||skipped);return node;}};
}
function gbkBackup(words,write,after,pass){
    const flow=gbkFlow({pass:!!pass,items:[{name:"the "+words.split(" ").length+" words",text:words}],
        conceal:()=>write.querySelector("#reveal")?.dispatchEvent(new Event("conceal-secret"))});
    return [flow.steps,write,flow.card,flow.unlock(after)];
}
// When the time is up, a focused control can disappear. Then "home" gives keyboard users a place to continue.
function gbkClock(seconds,hide,home){
    let end=0,timer=0;
    const text=gbkNode("span",""),more=gbkButton("Keep open longer","share-extend",start),node=gbkNode("div","gbk-clock",text,more);
    node.hidden=true;
    function tick(){
        const left=Math.ceil((end-performance.now())/1000);
        if(left<=0||!node.isConnected){
            const live=node.isConnected,held=document.activeElement;
            stop();hide();
            if(live&&held&&held!==document.body&&(!held.isConnected||!held.getClientRects().length))home?.()?.focus({preventScroll:true});
            return;
        }
        text.textContent="Hides in "+Math.floor(left/60)+":"+String(left%60).padStart(2,"0");
        timer=setTimeout(tick,500);
    }
    function start(){clearTimeout(timer);end=performance.now()+seconds*1000;node.hidden=false;tick();}
    function stop(){clearTimeout(timer);node.hidden=true;}
    return {node,start,stop};
}
function gbkMeter(){
    const text=gbkNode("span",""),bar=document.createElement("progress"),node=gbkNode("div","gbk-meter",text,bar);
    bar.setAttribute("aria-label","Dice rolls entered");
    return {node,set(count,goal,enough=goal){
        bar.max=goal;bar.value=Math.min(count,goal);
        text.textContent=count<goal?count>=enough?"You can generate now. "+(goal-count)+" more makes a rejected record very unlikely":goal-count+" more to reach "+goal:"Enough rolls · "+goal+" needed";
        node.classList.toggle("full",count>=goal);
    }};
}
// Rejected batches keep the full record. A longer record goes through the same uniform check.
function gbkRetry(host,count,both,digital){
    const note=gbkNode("div","weak-rolls",gbkNode("strong","","Add more rolls"),
        gbkNode("p","","These "+count+" rolls cannot be turned into words evenly. This is normal and rare. Keep every roll. "+
            (digital?"Choose Roll once":both?"Add one more fair roll at the end of both entries":"Add one more fair roll at the end")+", then generate again. Repeat this until the page accepts the record. Two extra rolls are often needed."));
    note.id="roll-retry";note.setAttribute("role","alert");
    host.replaceChildren(note);note.scrollIntoView({block:"nearest"});
}
function gbkDigits(text){return text.replace(/[ \t\r\n]/g,"");}
function gbkSha256(bytes){return PAGE_SHA256(bytes);} // the page's own function
// A complete address of any kind this page derives. Used only to explain a comparison that failed.
// The capital letters of an 0x address are not checked here. The message for a mismatch says to compare the typing first.
function gbkIsAddress(text){
    if(/^0x/i.test(text))return /^0x[0-9a-f]{40}$/i.test(text);
    if(!/^(bc|tb)1/i.test(text)){
        if(!/^[123mn][1-9A-HJ-NP-Za-km-z]{25,34}$/.test(text))return false;
        // Base58Check: version, 20 bytes and the first four bytes of a double SHA-256.
        let number=0n;
        for(const sign of text)number=number*58n+BigInt("123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz".indexOf(sign));
        if(number>>200n)return false;
        const bytes=Uint8Array.from({length:25},(_,i)=>Number(number>>BigInt(8*(24-i))&255n));
        const sum=gbkSha256(gbkSha256(bytes.slice(0,21)));
        return [0,5,111,196].includes(bytes[0])&&/^1*/.exec(text)[0].length===bytes.findIndex(Boolean)&&[0,1,2,3].every(i=>sum[i]===bytes[21+i]);
    }
    if(text!==text.toLowerCase()&&text!==text.toUpperCase())return false;
    const list="qpzry9x8gf2tvdw0s3jn54khce6mua7l",word=text.toLowerCase(),data=[...word.slice(3)].map(c=>list.indexOf(c));
    if(data.length<14||word.length>90||data.includes(-1))return false;
    // Checksum of BIP173 (version 0) and BIP350 (version 1 and later).
    let sum=1;
    for(const value of [...[0,1].map(i=>word.charCodeAt(i)>>5),0,...[0,1].map(i=>word.charCodeAt(i)&31),...data]){
        const top=sum>>>25;sum=(sum&0x1ffffff)<<5^value;
        [0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3].forEach((part,i)=>{if(top>>>i&1)sum^=part;});
    }
    return sum===(data[0]?0x2bc830a3:1);
}
// Restore without a reference: exports, words and private keys need one deliberate step.
function gbkUnconfirmed(hold,panel,nodes){
    if(!hold)return nodes;
    const agree=document.createElement("input"),rest=gbkNode("div","stack",...nodes);
    agree.type="checkbox";agree.id="no-reference";agree.autocomplete="off";
    rest.hidden=true;panel.classList.add("gbk-held");
    agree.onchange=()=>{
        rest.hidden=!agree.checked;panel.classList.toggle("gbk-held",!agree.checked);
        if(!agree.checked)rest.querySelector("#reveal")?.dispatchEvent(new Event("conceal-secret"));
    };
    return [gbkNode("div","gbk-hold",gbkNode("p","","This wallet is not confirmed. To confirm it, enter an address from your written record under Confirm wallet identity and verify again."),
        gbkNode("label","check",agree,"I have no trusted address to compare. Show the other tools anyway.")),rest];
}
// One rule for roll records everywhere.
function gbkRollPolicy(hybrid){
    return hybrid?"The words are the backup. These rolls alone cannot restore a Hybrid wallet, so you do not need to keep them.":
        "The words are the backup. A kept roll record is a second copy of the wallet. Keep it as private as the words, or destroy it.";
}
function gbkDiceNote(rolls){
    const words={55:12,67:15,80:18,92:21,105:24}[rolls],note=gbkNode("div","warning",gbkNode("strong","","Restored from dice rolls"),
        gbkNode("p","","A roll record has no error check. One wrong digit opens a different wallet without an error. Compare the first address with your written record. If you made the wallet with Hybrid or added device randomness, these rolls open a different wallet. Use the words."));
    if(words)note.append(gbkNode("p","","These "+rolls+" rolls were read as a "+words+"-word wallet. A record made with SHA-256 or another number of rolls in B4 Pro Expert opens a different wallet here. Restore that record in B4 Pro Expert."));
    note.id="dice-note";return note;
}
// Public keys only. This field stays readable, so private text is removed at once.
function gbkPublicOnly(field,warn){
    const text=field.value.trim(),words=text.toLowerCase().split(/[\s,;]+/).map(word=>word.replace(/^[\d\p{P}\p{S}]+|[\d\p{P}\p{S}]+$/gu,"")).filter(Boolean);
    const secret=/(^|[^1-9A-Za-z])[xyztuvYZUV]prv[1-9A-HJ-NP-Za-km-z]{20}/.test(text)||/^(0x)?[0-9a-f]{64}$/i.test(text)||/^[5KL9c][1-9A-HJ-NP-Za-km-z]{50,51}$/.test(text)||
        words.length>=12&&words.every(word=>/^[a-z]{3,8}$/.test(word));
    // The rest of typed words must not remove the message at once.
    if(!secret&&(!field.dataset.cleared||/pub|\(/.test(text))){delete field.dataset.cleared;return;}
    if(secret)field.value="";
    field.dataset.cleared="yes";
    warn(Error("This looks like a private key or recovery words. The field was cleared. Only a public account key or a descriptor belongs here."));
}
// Restore a complete fixed-size record made with the original Seed Shifter rule.
function gbkReplay(text,convert,needed){
    const digits=text.replace(/[ \t\r\n]/g,"");
    if(!/^[1-6]+$/.test(digits))throw Error("Use dice digits 1–6 only. Spaces and line breaks are fine.");
    const bits=[128,160,192,224,256].find(size=>needed(size)===digits.length);
    if(!bits)throw Error("You entered "+digits.length+" rolls. A complete record from this edition has 55, 67, 80, 92 or 105 rolls. Never add or remove rolls. For other counts or tools, use Restore in B4 Pro Expert.");
    const bytes=convert(digits,bits);
    if(!bytes)throw Error("This record never produced a wallet. The original rule rejects this batch. Check every roll.");
    return bytes;
}
// Same deliberate confirmation and manual fallback as the BIP39 roll and Legacy copies.
function gbkCopyRolls(host,digits,live,home){
    host.replaceChildren();
    const say=gbkNode("p","roll-note");say.setAttribute("role","status");
    let busy=false;
    const row=gbkNode("div","row"),cancel=gbkButton("Cancel","slip-copy-cancel",()=>{host.replaceChildren();home.focus({preventScroll:true});});
    const confirm=gbkButton("Confirm copy","slip-copy-confirm",async()=>{
        if(busy||!live()||!confirm.isConnected)return;
        busy=true;confirm.setAttribute("aria-disabled","true");
        try{
            await navigator.clipboard.writeText(digits);
            if(!confirm.isConnected)return;
            const held=row.contains(document.activeElement);
            row.remove();if(held)home.focus({preventScroll:true});
            say.textContent=digits.length+" digits copied. Clear your clipboard history separately.";
        }catch{
            if(!confirm.isConnected||!live())return;
            confirm.remove();cancel.textContent="Close";
            const manual=document.createElement("textarea");
            Object.assign(manual,{id:"slip-copy-manual",className:"roll-manual",readOnly:true,rows:3,autocomplete:"off",spellcheck:false,value:digits});
            manual.setAttribute("aria-label","Roll digits for manual copy");
            say.textContent="Automatic copy is unavailable. Press Ctrl+C or use Copy on the selected digits, then Close.";
            say.after(manual);manual.focus();manual.select();
        }
    },"primary");
    row.append(cancel,confirm);
    host.append(gbkNode("p","warning","Copy only practice rolls. Anyone with these digits and settings can recreate the wallet. Clipboard history, sync and other apps can keep them after you clear this session."),say,row);
    cancel.focus({preventScroll:true});row.scrollIntoView({block:"nearest"});
}
