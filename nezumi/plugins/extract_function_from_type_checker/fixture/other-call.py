is_method = create([('+: node.func', lambda func: func.value)])
is_empty = createTypeChecker('x')
is_none = createTypeChecker()
is_name = createTypeChecker(['-: node', check, ('+: node', check)])
is_number = createTypeChecker([('+: node', lambda x: x == n) for n in numbers])
is_text = [createTypeChecker([('+: node', lambda x: x == n)]) for n in texts]
is_void = createTypeChecker([()])
