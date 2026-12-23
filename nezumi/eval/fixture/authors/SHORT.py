def _transform(body, param):
    source = code_of(body)
    for shape, name in _COMPUTED.items():
        if source == shape.format(param):
            return name
    converted = _only_argument(body, param)
    if converted in _CONVERSIONS:
        return f'to_{converted}'
    attribute = _attribute_of(body, param)
    if attribute:
        return f'get_{attribute}'
    method = _method_of(body, param)
    if method and '_' in method:
        return method
    return f'{method}_{param}' if method and len(param) >= 3 else None
