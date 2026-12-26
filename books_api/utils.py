def paginate(items, page, size):
    start = (page - 1) * size
    return items[start:start + size]


def count_pages(total, size):
    return (total + size - 1) // size
