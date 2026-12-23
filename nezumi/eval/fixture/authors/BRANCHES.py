def _chain(node):
    cases, names = ([], set())
    while node and isIf(node):
        case = _case(node)
        if not case or (cases and node.leading_lines):
            return None
        names.add(case[0])
        cases.append((case[1], node.body.body))
        node = node.orelse
    if node and (not isIndentedBlock(node.body)):
        return None
    if len(names) != 1 or len(cases) < 3:
        return None
    return (names.pop(), cases, node.body.body if node else None)
