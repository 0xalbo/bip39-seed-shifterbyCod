
// Applies to the original BIP39 phrase only. The original submit handlers and
// independent checksum/word-list checks remain in place.
function attachEnglishCheck(field, action, format, consent) {
    if (!field || !action || !field.labels?.length) return;
    const split = field.id === "original";
    const lengths = split ? [12,24] : [12,15,18,21,24];
    const lengthHint = split ? "12 or 24 words" : "12, 15, 18, 21 or 24 words";
    const lowercaseOnly = !!consent || __B2_CASE__;
    const visible = field instanceof HTMLTextAreaElement;
    const dictionary = new Set(Le);
    const panel = document.createElement("div");
    panel.id = "word-check";
    const line = document.createElement("div");
    line.id = "word-status";
    line.setAttribute("role","status");
    line.setAttribute("aria-atomic","true");
    const controls = document.createElement("div");
    controls.className = "word-actions";
    panel.append(line, controls);
    field.labels[0].after(panel);
    const described = field.getAttribute("aria-describedby") || "";
    const phrase = () => !format || format.value === "words";
    function tokenAt(value, index) {
        const match = Array.from(value.matchAll(/\S+/gu))[index];
        if (!match) return null;
        return { start:match.index, end:match.index+match[0].length };
    }
    function focusToken(position) {
        if (!field.isConnected || !phrase()) return;
        const token = tokenAt(field.value, position);
        if (!token) return;
        field.focus();
        field.setSelectionRange(token.start,token.end);
    }
    function choose(position, word) {
        if (!field.isConnected || !phrase() || !visible || !dictionary.has(word)) return;
        const token = tokenAt(field.value, position);
        if (!token) return;
        const prefix = field.value.slice(token.start,token.end).toLowerCase();
        if (prefix.length < 2 || !word.startsWith(prefix) || dictionary.has(prefix)) return;
        field.focus();
        const gap = token.end === field.value.length && position+1 < lengths.at(-1) ? " " : "";
        field.setRangeText(word+gap,token.start,token.end,"end");
        field.dispatchEvent(new Event("input",{bubbles:true}));
    }
    function addButton(text, position, completion) {
        const button = document.createElement("button");
        button.type = "button";
        button.textContent = text;
        if (completion) {
            button.className = "word-choice";
            button.onclick = () => choose(position, text);
        } else {
            button.id = "word-edit";
            button.onclick = () => focusToken(position);
        }
        button.onmousedown = event => event.preventDefault();
        controls.append(button);
    }
    function show(kind, message) {
        panel.dataset.state = kind;
        if (line.textContent !== message) line.textContent = message;
        if (kind === "error") field.setAttribute("aria-invalid","true");
        else field.removeAttribute("aria-invalid");
        action.disabled = kind !== "valid" || !!(consent && !consent.checked);
    }
    function update(typing = false) {
        controls.replaceChildren();
        panel.hidden = !phrase();
        if (panel.hidden) {
            line.textContent = "";
            field.removeAttribute("aria-invalid");
            if (described) field.setAttribute("aria-describedby",described);
            else field.removeAttribute("aria-describedby");
            action.disabled = false;
            return;
        }
        field.setAttribute("aria-describedby",(described+" word-status").trim());
        if (field.value.length > 2048) return show("error","Use at most 2,048 characters.");
        const tokens = Array.from(field.value.matchAll(/\S+/gu));
        const count = tokens.length;
        if (!count) return show("idle","BIP39 English · "+lengthHint+". Checked offline as you type.");
        if (count > lengths.at(-1)) {
            addButton("Edit word 25",24,false);
            return show("error",count+" words · Use "+lengthHint+".");
        }
        for (let index = 0; index < count; index++) {
            const token = tokens[index];
            const raw = token[0];
            const letters = /^[a-zA-Z]+$/.test(raw);
            const word = letters && !lowercaseOnly ? raw.toLowerCase() : raw;
            if (dictionary.has(word)) continue;
            const number = index+1;
            const editing = typing && document.activeElement === field &&
                field.selectionStart === field.selectionEnd &&
                field.selectionEnd === token.index+raw.length;
            if (editing && letters && Le.some(item => item.startsWith(word))) {
                if (visible && word.length >= 2) {
                    for (const item of Le) {
                        if (item.startsWith(word)) addButton(item,index,true);
                        if (controls.childElementCount === 5) break;
                    }
                }
                return show("pending","Finish word "+number+".");
            }
            addButton("Edit word "+number,index,false);
            const reason = lowercaseOnly && letters && /[A-Z]/.test(raw) ?
                "Use lowercase English words." : "Use a word from the 2,048-word English list.";
            return show("error","Check word "+number+". "+reason);
        }
        if (!lengths.includes(count)) {
            return show("idle",count+(count===1?" word":" words")+" · Use "+lengthHint+".");
        }
        // Run the same validator as Restore. Never infer a replacement
        // from the checksum or retain the temporary entropy bytes.
        try {
            un(field.value).fill(0);
        } catch {
            return show("error",count+" listed words · Checksum failed. Check the words and their order.");
        }
        show("valid",count+" English words · Checksum passed. Confirm the wallet with known addresses.");
    }
    function input(event) {
        const typing = event.inputType === "insertText" || event.inputType === "deleteContentBackward"
            || event.inputType === "deleteContentForward";
        update(typing && !event.isComposing);
        // A pending share calculation may release its own button after
        // this event bubbles. Reapply only the block on invalid input.
        if (split && panel.dataset.state !== "valid") queueMicrotask(() => {
            if (field.isConnected && panel.dataset.state !== "valid") action.disabled = true;
        });
    }
    field.addEventListener("input", input);
    field.addEventListener("change", () => {
        if (panel.dataset.state !== "pending" && !controls.childElementCount) update();
    });
    function finish(event) {
        if (event.relatedTarget === field || panel.contains(event.relatedTarget)) return;
        if (panel.dataset.state === "pending") update();
    }
    field.addEventListener("blur",finish);
    panel.addEventListener("focusout",finish);
    format?.addEventListener("input",() => update());
    consent?.addEventListener("change",() => update());
    if (consent) field.addEventListener("paste",() => update());
    if (visible) {
        const mask = () => { if (panel.dataset.state === "pending") update(); };
        document.addEventListener("session-masked",mask);
        an(() => document.removeEventListener("session-masked",mask));
    }
    update();
}
function checkEnglishForm() {
    const byId = id => document.getElementById(id);
    const original = byId("original");
    if (original) attachEnglishCheck(original, byId("make"));
    else attachEnglishCheck(byId("words"),byId("derive"),byId("inputMode"));
}

