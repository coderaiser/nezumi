def match():
    return {CALL: lambda variables, path: any(map(lambda arg: keyword_of(arg) in USELESS, path.node.args)) and qualified(path, variables['__a']) in DOWNLOADS}
