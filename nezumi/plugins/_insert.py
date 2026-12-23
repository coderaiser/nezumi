def insert_above(statement, line):
    """The comments and blank lines go above the new line."""
    holder = statement.parent.node
    body = holder.body
    index = body.index(statement.node)
    line.leading_lines = statement.node.leading_lines
    statement.node.leading_lines = []
    holder.body = [*body[:index], line, *body[index:]]
