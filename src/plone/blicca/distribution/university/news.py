"""News Items and Events of the institutes."""

from datetime import datetime
from datetime import timedelta

from plone.blicca.distribution.university import blocks
from plone.blicca.distribution.university.faculties import PRIVATE_SHARE
from plone.blicca.distribution.university.items import Item
from plone.blicca.distribution.university.items import link
from plone.blicca.distribution.university.items import moment
from plone.blicca.distribution.university.items import random_for
from plone.blicca.distribution.university.items import slug
from plone.blicca.distribution.university.markup import to_html
from plone.blicca.distribution.university.structure import EVENTS
from plone.blicca.distribution.university.structure import table


NEWS_YEARS = (2024, 2025, 2026)
NEWS_PER_INSTITUTE = 18
EVENTS_PER_INSTITUTE = 16
IMAGE_SHARE = 0.6


def year_pages():
    for year in NEWS_YEARS:
        title, description = str(year), f"Alle Meldungen aus dem Jahr {year}."
        yield Item(
            f"aktuelles/{year}",
            "Page Node",
            title,
            description,
            blocks=[
                *blocks.heading(title, description),
                blocks.listing("meldungen", sort="effective", newest_first=True, batchSize=20),
            ],
        )


def _values(chairs, random):
    chair = random.choice(chairs)
    person = random.choice(chair.staff[:3])
    return {
        "chair": f"[{chair.name}]({chair.path})",
        "person": f"[{person.name}]({person.path})",
        "institute": chair.institute.name,
        "topic": random.choice(chair.topics),
        "year": random.randint(2018, 2024),
        "number": random.randint(12, 60),
    }


def _plain(values):
    """Titles and descriptions take the label of a link only."""
    return {
        key: value[1:].partition("](")[0] if str(value).startswith("[") else value
        for key, value in values.items()
    }


def _paragraphs(kind, random, values, longest):
    paragraphs = table("texts")[kind]["paragraphs"]
    chosen = random.sample(paragraphs, random.randint(2, longest))
    return [paragraph.format(**values) for paragraph in chosen]


def _unique(path, taken):
    candidate, number = path, 2
    while candidate in taken:
        candidate, number = f"{path}-{number}", number + 1
    taken.add(candidate)
    return candidate


def news_items(institute, chairs):
    kinds, faculty, taken = table("texts")["news"], institute.faculty, set()
    institute_id = institute.path.rpartition("/")[2]
    for number in range(NEWS_PER_INSTITUTE):
        random = random_for(f"{institute.path}#meldung-{number}")
        kind, values = random.choice(kinds), _values(chairs, random)
        title, lead = (part.format(**_plain(values)) for part in random.choice(kind["stories"]))
        effective = moment(random, datetime(2024, 10, 1), datetime(2026, 12, 21))
        # The institute keeps the addresses of two institutes apart.
        path = _unique(f"aktuelles/{effective.year}/{slug(title)}-{institute_id}", taken)
        illustrated = random.random() < IMAGE_SHARE
        picture = random.choice((*[faculty.image] * 3, "labor", "hoersaal", "campus", "bibliothek"))
        yield Item(
            path,
            "News Item",
            title,
            lead,
            (kind["tag"], faculty.tag, institute.name),
            text=to_html(_paragraphs("news_body", random, values, 7), link),
            image=picture if illustrated else None,
            published=random.random() >= PRIVATE_SHARE,
            effective=effective,
        )


def events(institute, chairs):
    kinds, taken = table("texts")["event"], set()
    institute_id = institute.path.rpartition("/")[2]
    for number in range(EVENTS_PER_INSTITUTE):
        random = random_for(f"{institute.path}#termin-{number}")
        kind, values = random.choice(kinds), _values(chairs, random)
        title = random.choice(kind["titles"]).format(**_plain(values))
        path = _unique(f"{EVENTS}/{slug(title)}-{institute_id}", taken)
        start = moment(random, datetime(2026, 4, 1), datetime(2027, 9, 30))
        yield Item(
            path,
            "Event",
            title,
            kind["lead"].format(**_plain(values)),
            (kind["tag"], institute.faculty.tag, institute.name),
            text=to_html(_paragraphs("event_body", random, values, 5), link),
            published=random.random() >= PRIVATE_SHARE,
            effective=moment(random, datetime(2025, 10, 1), datetime(2026, 3, 31)),
            details={
                "start": start,
                "end": start + timedelta(hours=kind["hours"]),
                "location": random.choice(table("texts")["event_body"]["places"]),
                "contact_name": _plain(values)["person"],
            },
        )
