"""The home page, the pages from ``data/pages.toml`` and the images."""

from plone.blicca.distribution.university import blocks
from plone.blicca.distribution.university.items import Item
from plone.blicca.distribution.university.items import link
from plone.blicca.distribution.university.markup import leaf
from plone.blicca.distribution.university.markup import node
from plone.blicca.distribution.university.markup import to_plate
from plone.blicca.distribution.university.structure import EVENTS
from plone.blicca.distribution.university.structure import PEOPLE
from plone.blicca.distribution.university.structure import table
from plone.blicca.distribution.university.structure import university


HOME = "startseite"
IMAGES = "bilder"
IMAGE_TITLES = {
    "campus": "Campus am Fluss",
    "bibliothek": "Bücherregale",
    "hoersaal": "Hörsaal",
    "labor": "Laborkolben",
}
IMAGE_RIGHTS = "CC0 1.0, für diese Demo gezeichnet"
FOOTER_LINKS = ("kontakt", "impressum", "datenschutz")


def _pages():
    return table("pages")["page"]


def images():
    yield Item(
        IMAGES,
        "Page Node",
        "Bilder",
        "Die Illustrationen dieser Website.",
        blocks=[
            *blocks.heading("Bilder", "Die Illustrationen dieser Website."),
            blocks.listing("bilder", variation="grid", batchSize=12),
        ],
    )
    titles = {**IMAGE_TITLES, **{faculty.image: faculty.tag for faculty in university()}}
    for name, title in titles.items():
        yield Item(f"{IMAGES}/{name}", "Image", title, image=name, details={"rights": IMAGE_RIGHTS})


def _degrees():
    levels = {programme.level for faculty in university() for programme in faculty.programmes}
    return sorted(levels)


def _faculty_tags():
    return [faculty.tag for faculty in university()]


def _schedule(key):
    return [entry["tag"] for entry in table("texts")[key]]


def _news(block_id, **settings):
    criteria = (blocks.types("News Item"), blocks.below("aktuelles"))
    return blocks.listing(block_id, *criteria, sort="effective", newest_first=True, **settings)


def _events(block_id, **settings):
    criteria = (blocks.types("Event"), blocks.below(EVENTS))
    return blocks.listing(block_id, *criteria, sort="start", newest_first=True, **settings)


def _listings():
    """The listing below the text of a central page, by path."""
    return {
        "studium/studiengaenge": blocks.listing(
            "studiengaenge",
            blocks.types("Page Node"),
            blocks.below("studium/studiengaenge", 1),
            sort="sortable_title",
            variation="grid",
            batchSize=12,
            filters=[
                blocks.search_filter("Fach oder Stichwort"),
                blocks.tag_filter("Abschluss und Fachrichtung"),
            ],
        ),
        PEOPLE: blocks.listing(
            "personen",
            blocks.types("Page Node"),
            blocks.below(PEOPLE, 1),
            sort="getId",
            batchSize=20,
            filters=[
                blocks.search_filter("Name oder Thema"),
                blocks.tag_filter("Fachrichtung", _faculty_tags()),
            ],
        ),
        "forschung/projekte": blocks.listing(
            "projekte",
            blocks.types("Page Node"),
            blocks.below("forschung/projekte", 1),
            sort="effective",
            newest_first=True,
            batchSize=15,
            filters=[
                blocks.search_filter("Thema"),
                blocks.tag_filter("Fachrichtung und Förderung"),
            ],
        ),
        "aktuelles": _news(
            "meldungen",
            variation="grid",
            batchSize=12,
            filters=[
                blocks.search_filter("Meldungen durchsuchen"),
                blocks.tag_filter("Rubrik", _schedule("news")),
            ],
        ),
        EVENTS: _events(
            "termine",
            batchSize=15,
            filters=[
                blocks.search_filter("Veranstaltungen durchsuchen"),
                blocks.tag_filter("Format", _schedule("event")),
            ],
        ),
        "forschung/schwerpunkte": blocks.listing("schwerpunkte", variation="grid"),
        "fakultaeten": blocks.listing("fakultaeten", variation="grid"),
        "universitaet/service": blocks.listing("service", batchSize=12),
        "forschung": _news(
            "forschungsmeldungen", headline="Aus der Forschung", variation="grid", limit=3
        ),
    }


def pages():
    listings = _listings()
    for page in _pages():
        path, title = page["path"], page["title"]
        nodes = blocks.heading(title, page["description"]) + to_plate(page["body"], link)
        if path in listings:
            nodes.append(listings[path])
        if "cta" in page:
            label, target, second_label, second_target = page["cta"]
            nodes.append(
                blocks.promo(
                    "weiter",
                    title,
                    page["description"],
                    path,
                    (label, target),
                    (second_label, second_target),
                    theme="accent",
                )
            )
        if path == "universitaet/service":
            nodes += [node("h2", "Schnell zum Ziel"), blocks.actions("site_actions")]
        yield Item(
            path,
            "Page Node",
            title,
            page["description"],
            blocks=nodes,
            image=page.get("image"),
            image_caption=page.get("alt", ""),
            in_navigation=not page.get("hidden", False),
        )


def _entry_points():
    texts = table("texts")["home"]["entry_points"]
    return blocks.columns(*[("33%", to_plate(text, link)) for text in texts])


def home():
    title = "Wissen am Fluss"
    description = "Neun Fakultäten, zwei Ufer und viele offene Fragen. Willkommen in Auenstadt."
    yield Item(
        HOME,
        "Page Node",
        title,
        description,
        blocks=[
            blocks.promo(
                "auftakt",
                title,
                description,
                "universitaet/campus",
                ("Studiengang finden", "studium/studiengaenge"),
                ("Die Universität kennenlernen", "universitaet"),
                head_title="Universität Auenstadt",
            ),
            _entry_points(),
            _news("neues", headline="Aktuelles", variation="grid", limit=6),
            blocks.promo(
                "studium",
                "Erst fragen, dann einschreiben",
                "Unsere Studienberatung nimmt sich Zeit, auch wenn du noch gar nichts weißt.",
                "studium/erstsemester",
                ("Beratung vereinbaren", "studium/beratung"),
                ("Zur Bewerbung", "studium/bewerbung"),
                theme="accent",
                imagePlacement="left",
            ),
            _events("termine", headline="Veranstaltungen", limit=5),
            blocks.references("Unsere Fakultäten", university(), variation="grid"),
        ],
    )


def footer():
    def line(*children):
        return node("p", list(children), theme="accent", blockWidth="layout")

    titles = {page["path"]: page["title"] for page in _pages()}
    links = [leaf("")]
    for path in FOOTER_LINKS:
        links += [node("a", titles[path], url=link(path)), leaf(" · ")]
    return [
        line(leaf("Universität Auenstadt", bold=True)),
        line(leaf("Am Tuchmacherufer 1 · 00000 Auenstadt · info@uni-auenstadt.example")),
        line(*links[:-1], leaf("")),
    ]
