"""R3 visual changes. Operate only inside the one inline stylesheet."""
def patch(s, ed, form):
    assert s.count('<style>') == s.count('</style>') == 1
    before, _, rest = s.partition('<style>')
    css, _, after = rest.partition('</style>')
    if form == 'index' and ed:
        old = '.version {display:none}'
        new = '.strip .version {flex:none;white-space:nowrap;font-size:.75rem}'
    elif form == 'index':
        old = 'transition:color .16s,background-color .16s,border-color .16s'
        new = 'transition:none'
    elif form in ('watch-only', 'expert', 'workbench'):
        old = 'transition:\n    background 0.15s,\n    border-color 0.15s;'
        new = 'transition: none;'
    else:
        assert form in ('recovery-card', 'wallet-record')
        old = 'border:1px solid var(--edge,currentColor);border-radius:9px;'
        new = 'border:1px solid var(--edge,var(--accent));border-radius:9px;'
    assert css.count(old) == 1, (ed, form, css.count(old))
    return before + '<style>' + css.replace(old, new) + '</style>' + after
