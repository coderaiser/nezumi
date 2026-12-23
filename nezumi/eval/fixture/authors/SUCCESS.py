import re


def traverse(*, push):

    def visit(_path, array):
        rules = checker_rules(array)
        if len(rules) < _SHORTEST or not re.match('^\\+\\s*:?\\s*->\\s*\\+$', text_of(_string_of(rules[-1])) or ''):
            return
        if _inverted(rules[-2]):
            push(array)
    return traverse_checkers(visit)
