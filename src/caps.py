import re

def parse_caps(s):
    out = {"model": "", "type": "", "cmds": set(), "vcp": {}}
    if not s:
        return out
    m = re.search(r"model\(([^)]*)\)", s)
    if m:
        out["model"] = m.group(1).strip()
    m = re.search(r"type\(([^)]*)\)", s)
    if m:
        out["type"] = m.group(1).strip()
    m = re.search(r"cmds\(([^)]*)\)", s)
    if m:
        out["cmds"] = {int(x, 16) for x in m.group(1).split()}

    i = s.find("vcp(")
    if i < 0:
        return out
    i += 4
    depth, j = 1, i
    while j < len(s) and depth:
        if s[j] == "(":
            depth += 1
        elif s[j] == ")":
            depth -= 1
        j += 1
    inner = s[i:j - 1]

    toks = inner.replace("(", " ( ").replace(")", " ) ").split()
    codes, in_paren, last = {}, False, None
    for t in toks:
        if t == "(":
            in_paren = True
            continue
        if t == ")":
            in_paren = False
            continue
        try:
            v = int(t, 16)
        except ValueError:
            continue
        if in_paren and last is not None:
            codes[last].append(v)
        else:
            last = v
            codes.setdefault(v, [])
    out["vcp"] = codes
    return out

