from types import SimpleNamespace

from nezumi.plugins import (
    extract_chain_from_f_string,
    extract_constant_from_number,
    extract_constant_from_regex,
    extract_function_from_call,
    extract_function_from_type_checker,
    extract_variable_from_condition,
)

PLUGIN = SimpleNamespace(
    name='nezumi',
    rules={
        'extract-function-from-type-checker': extract_function_from_type_checker,
        'extract-function-from-call': extract_function_from_call,
        'extract-chain-from-f-string': extract_chain_from_f_string,
        'extract-variable-from-condition': extract_variable_from_condition,
        'extract-constant-from-number': extract_constant_from_number,
        'extract-constant-from-regex': extract_constant_from_regex,
    },
)
