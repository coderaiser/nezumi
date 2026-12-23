kept = filter(
    lambda x: x.is_file()
    and x.exists(),
    items,
)
