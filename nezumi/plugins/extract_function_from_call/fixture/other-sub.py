text = template.sub(lambda found: found, source)
total = app.reduce(lambda a: a, items)
first = db.groupby(lambda a: a)
