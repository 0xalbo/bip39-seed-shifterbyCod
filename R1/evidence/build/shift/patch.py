"""PC-07. Keep the signed-shift grammar and use it for displayed numeric values."""
from __future__ import annotations


def patch(s: str, release: str, edition: str, page: str) -> str:
    if page not in ('expert', 'workbench'):
        return s

    # These are the two minified variants of the same legacy dial.
    if page == 'expert':
        formatter, variable = 'e0', 'I'
    else:
        formatter, variable = 'qm', 'A'

    def replace(old: str, new: str) -> None:
        nonlocal s
        if s.count(old) != 1:
            raise ValueError(f'PC-07 anchor mismatch on {release}/{edition}/{page}: {old}')
        s = s.replace(old, new, 1)

    # Use an ASCII minus for all copyable numeric text, including the ruler.
    # The decorative step-down button retains its symbol and accessible name.
    fmt = f'function {formatter}(e){{return e>0?"+"+e:String(e)'
    replace(fmt + r'.replace("-","\u2212")}', fmt + '}')

    # Keep the original accessible description. On an empty required control,
    # let the browser expose valueMissing instead of overriding it as valid.
    desc = 'c.id="legacy-direction",e.setAttribute("aria-describedby",c.id)'
    replace(desc, desc + ',e.required=true')
    replace(f'e.setAttribute("aria-invalid",String({variable}===null&&!!e.value))',
            f'e.value?e.setAttribute("aria-invalid",String({variable}===null)):e.removeAttribute("aria-invalid")')
    replace(r'Enter a signed whole number within \xB11 trillion.',
            r'Enter a signed whole number within \xB11 trillion. Use a hyphen for negative shifts, like -10.')
    return s
