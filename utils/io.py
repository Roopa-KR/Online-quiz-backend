def clear_screen():
    print("\n" * 2)


def print_banner(title):
    print("=" * 60)
    print(title.center(60))
    print("=" * 60)


def print_line():
    print("-" * 60)


def prompt_text(message):
    try:
        return input(message).strip()
    except EOFError:
        return ""


def prompt_non_empty(message):
    while True:
        value = prompt_text(message)
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def print_table_rows(rows):
    if not rows:
        print("No records found.")
        return

    headers = rows[0].keys()
    print(" | ".join(headers))
    print("-" * 60)
    for row in rows:
        print(" | ".join(str(row[key]) for key in headers))