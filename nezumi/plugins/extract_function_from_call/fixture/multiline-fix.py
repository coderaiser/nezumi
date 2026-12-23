def is_present(x):
    return (x.is_file()
        and x.exists())


kept = filter(
    is_present,
    items,
)
