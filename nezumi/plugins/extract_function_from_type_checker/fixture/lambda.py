is_method = createTypeChecker(
    [
        ('+: node.func', lambda func: func.value in METHODS),
    ]
)
