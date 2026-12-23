def _is_consistent(rules):
    is_same = any((all(map(check, rules)) for check in (isSimpleString, isName)))
    return is_same or any(map(lambda rule: isTuple(rule) and len(rule.node.elements) in _COMPARED, rules))
