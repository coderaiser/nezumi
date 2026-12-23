import re


def _checker(operation, check):
    sign, _, command = operation.partition(':')
    selector, negation = ('', '')
    if command:
        selector, *rest = re.split(' ->\\s?', command)
        negation = rest[0] if rest else ''
    if negation not in ('', '!'):
        message = f"'!' or nothing expected after '->', got '{negation}' in: '{operation}'"
        raise ValueError(message)
    if isinstance(check, str) and ':' in check:
        message = f"Type name includes ':', most likely the arrow ' -> ' is missing: '{check}'"
        raise ValueError(message)
    return Checker(sign == '+', selector.strip(), bool(negation), check)
