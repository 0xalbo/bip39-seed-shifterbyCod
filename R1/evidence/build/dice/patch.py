"""B4 Expert flexible dice presentation and recovery routing corrections."""

def patch(s, release, edition, page):
    if (release, edition, page) != ("Flexible-Dice", "B4", "expert"):
        return s
    def replace_once(old, new):
        nonlocal s
        if s.count(old) != 1:
            raise ValueError(f"B4 dice patch anchor missing or duplicated: {old[:55]}")
        s = s.replace(old, new)

    # PC-02. Enable the format on the two dedicated recovery routes only.
    # Share combination continues to pass only its recovered phrase to rs.
    replace_once('function rs(e,inspectChild){const restoreGuard=referenceGuard();',
                 'function rs(e,inspectChild,allowDice=false){const restoreGuard=referenceGuard();')
    replace_once('const dicePanel=inspectChild ? diceReplayControls() : null;',
                 'const dicePanel=allowDice ? diceReplayControls() : null;')
    replace_once('restore:()=>rs(void 0,e),split:', 'restore:()=>rs(void 0,e,true),split:')
    replace_once('K("Clear & rehearse recovery",()=>{Zt(),rs("")})',
                 'K("Clear & rehearse recovery",()=>{Zt(),rs("",undefined,true)})')

    # PC-03. Neither an empty first entry nor a partial second entry is a match.
    replace_once('total.textContent=rollUnits(count)+(digital?"":" · "+confirm.length+" confirmed");',
                 '''const matched=count>0 && value===confirm;
            total.textContent=rollUnits(count)+(digital?"":" · "+confirm.length+
                (matched?" confirmed":" in second entry"));''')

    # PC-06. Replay the exact original record. Never inflate or truncate it.
    # report() supplies both the live hint and the derived-result banner.
    replace_once('''            return ["CAUTION · Dice only", "All entered faces are hashed in order. Extra device randomness cannot be reproduced from the rolls alone. Never fund this example."];''',
                 '''            const target = fairRollTarget(bits);
            if (rolls.length < target) {
                return ["CAUTION — WEAK SEED", rollUnits(rolls.length) +
                    " can supply at most " + (rolls.length * Math.log2(6)).toFixed(1) +
                    " bits assuming fair independent dice. A new " + words +
                    "-word example needs at least " + target + " rolls to reach " + bits +
                    " bits. For recovery, use the original rolls exactly. Never pad them. " +
                    "Extra device randomness cannot be reproduced from the rolls alone. Never fund this example."];
            }
            return ["CAUTION · Dice only", "All entered faces are hashed in order. Extra device randomness cannot be reproduced from the rolls alone. Never fund this example."];''')
    return s
