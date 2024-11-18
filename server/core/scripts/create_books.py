"""
Create nonsense books for testing
Run with:
./manage.py runscript create_books
"""

import csv
from datetime import datetime, timedelta
from random import random, shuffle

from config.settings import base


def run(*args):
    authors = []

    with open(base.BASE_DIR / "tests/exports/authors1k.csv") as csv_file:
        csv_reader = csv.reader(csv_file, delimiter=",")
        for row in csv_reader:
            authors.append(row[0])

    with open("/usr/share/dict/words") as word_file:
        lines = [line.rstrip() for line in word_file]

    with open(base.BASE_DIR / "tests/exports/" / "books_5.csv", mode="w") as books:
        writer_ = csv.writer(
            books, delimiter=",", quotechar='"', quoting=csv.QUOTE_MINIMAL
        )
        writer_.writerow(["name", "author", "published"])
        words = lines.copy()
        temp_authors = authors.copy()
        shuffle(words)
        shuffle(temp_authors)
        for _i in range(20_000):
            if len(temp_authors) == 0:
                temp_authors = authors.copy()
            if len(words) <= 3:
                words = lines.copy()
            title = _rand_title(words)
            writer_.writerow([title, temp_authors.pop(), _rand_date()])


def _rand_title(lines):
    if random.uniform(0, 1) < 0.33:
        return "{} {} {}".format(
            lines.pop().capitalize(), lines.pop().capitalize(), lines.pop().capitalize()
        )
    if random.uniform(0, 1) < 0.33:
        return f"{lines.pop().capitalize()} {lines.pop().capitalize()}"
    return "%s" % (lines.pop().capitalize())


def _rand_date():
    today = datetime.now()
    start_date = today - timedelta(days=150 * 365)
    random_days = random.randint(0, (today - start_date).days)
    random_date = start_date + timedelta(days=random_days)
    return random_date.strftime("%Y-%m-%d")
