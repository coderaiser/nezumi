def is_known_method(func):
    return func.value in METHODS


is_method = createTypeChecker(
    [
        ('+: node.func', is_known_method),
    ]
)
