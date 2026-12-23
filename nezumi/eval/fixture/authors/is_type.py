def _types_of_comparison(node, root):
    left = node.left
    if len(node.comparisons) != 1 or not isCall(left) or len(left.args) != 1:
        return None
    if not isName(left.func) or left.func.value != 'type_of':
        return None
    selector = selector_of(left.args[0].value, root)
    target = node.comparisons[0]
    items = _items(target.comparator) if type_of(target.operator) == 'In' else None
    if isEqual(target.operator):
        items = [target.comparator]
    if selector is None or not items or (not all(map(lambda node: bool(isSimpleString(node)) and is_type_exists(node.evaluated_value), items))):
        return None
    return [(selector, item.evaluated_value) for item in items]
