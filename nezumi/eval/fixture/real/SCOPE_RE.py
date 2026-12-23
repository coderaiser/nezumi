import re


def _check_scopes(msg, entries, _assertions_count, _state) -> list:
    at = entries[0].at
    if not re.match('^[\\w\\-/\\d\\s]+:.*', msg):
        return [f"Scope should be defined before first colon: 'scope: subject', received: {msg!r}", at]
    return []
