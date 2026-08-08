
def get_mark(points: int | None,
             max_points: int,
             classification_bounds: list[float]) -> int | None:
    if points is None:
        return None
    mark = 0
    for bound in classification_bounds:
        mark += 1
        if points >= max_points*bound:
            return mark
    return mark + 1
