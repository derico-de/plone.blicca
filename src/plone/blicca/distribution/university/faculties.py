"""Faculties, institutes and chairs with their courses, people and projects."""

from datetime import datetime

from plone.blicca.distribution.university import blocks
from plone.blicca.distribution.university.items import Item
from plone.blicca.distribution.university.items import join
from plone.blicca.distribution.university.items import link
from plone.blicca.distribution.university.items import moment
from plone.blicca.distribution.university.items import random_for
from plone.blicca.distribution.university.items import slug
from plone.blicca.distribution.university.markup import bullet
from plone.blicca.distribution.university.markup import leaf
from plone.blicca.distribution.university.markup import node
from plone.blicca.distribution.university.markup import table
from plone.blicca.distribution.university.pdf import document
from plone.blicca.distribution.university.structure import PEOPLE
from plone.blicca.distribution.university.structure import ROLES
from plone.blicca.distribution.university.structure import table as data


PRIVATE_SHARE = 0.06
TEACHING_ROLES = list(ROLES)[:3]
COURSE_KINDS = ("Vorlesung", "Übung", "Seminar")
COLLOQUIUM = "Kolloquium"
PAPERS = "publikationen"
THESES = "abschlussarbeiten"
TERMS = ("Wintersemester", "Sommersemester")
THESIS_SUBTITLES = (
    "Eine Bestandsaufnahme",
    "Vergleich zweier Verfahren",
    "Fallstudie aus der Region",
    "Neue Daten, alte Fragen",
    "Methoden und Grenzen",
    "Ein systematischer Überblick",
)
PROJECTS_PER_CHAIR = 2


def _paragraph(*children):
    return node("p", [leaf(child) if isinstance(child, str) else child for child in children])


def _reference(label, path):
    return node("a", label, url=link(path))


def _facts(rows):
    return table([("Angabe", "Details"), *rows])


def faculty_page(faculty, chairs):
    """``chairs`` are those being created, so the dean's office links only to them."""
    description = faculty.intro
    news = (blocks.types("News Item"), blocks.tagged(faculty.tag))
    events = (blocks.types("Event"), blocks.tagged(faculty.tag))
    deans = [chair.professor for chair in chairs if chair.institute.faculty is faculty][:3]
    number = len(faculty.chairs)
    return Item(
        faculty.path,
        "Page Node",
        faculty.name,
        description,
        (faculty.tag,),
        blocks=[
            *blocks.heading(faculty.name, description),
            blocks.image(f"bilder/{faculty.image}", faculty.alt, "motiv"),
            _paragraph(
                f"{len(faculty.institutes)} Institute und {number} Lehrstühle gehören zur"
                " Fakultät. Fragen zu einem Fach beantworten die Lehrstühle direkt, alles"
                " Übergreifende klärt das Dekanat."
            ),
            blocks.listing("institute", headline="Institute", variation="grid", batchSize=12),
            blocks.listing(
                "studiengaenge",
                blocks.types("Page Node"),
                blocks.tagged(faculty.tag),
                blocks.below("studium/studiengaenge", 1),
                headline="Studiengänge",
                sort="sortable_title",
                batchSize=8,
                filters=[
                    blocks.tag_filter("Abschluss", ("Bachelor", "Master", "Staatsexamen")),
                ],
            ),
            blocks.promo(
                "beratung",
                "Unsicher, ob das Fach passt?",
                "In der offenen Sprechstunde kannst du alles fragen, ganz ohne Anmeldung.",
                "studium",
                ("Zur Studienberatung", "studium/beratung"),
                ("Fristen ansehen", "studium/bewerbung"),
                theme="accent",
            ),
            blocks.listing(
                "meldungen",
                *news,
                headline="Aus der Fakultät",
                variation="grid",
                sort="effective",
                newest_first=True,
                limit=6,
            ),
            blocks.listing(
                "termine",
                *events,
                headline="Veranstaltungen",
                sort="start",
                newest_first=True,
                limit=5,
            ),
            *([blocks.references("Dekanat", deans)] if deans else []),
        ],
        image=faculty.image,
        image_caption=faculty.alt,
        in_navigation=True,
    )


def institute_page(institute):
    faculty = institute.faculty
    topics = [topic for chair in institute.chairs for topic in chair.topics[:1]]
    description = f"Forschung und Lehre zu Themen wie {join(topics)}."
    return Item(
        institute.path,
        "Page Node",
        institute.name,
        description,
        (faculty.tag, institute.name),
        blocks=[
            *blocks.heading(institute.name, description),
            _paragraph(
                f"Das {institute.name} gehört zur ",
                _reference(faculty.name, faculty.path),
                f". Hier arbeiten {sum(len(chair.staff) for chair in institute.chairs)}"
                f" Menschen an {len(institute.chairs)} Lehrstühlen.",
            ),
            blocks.listing("lehrstuehle", headline="Lehrstühle", batchSize=10),
            blocks.listing(
                "menschen",
                blocks.types("Page Node"),
                blocks.tagged(institute.name),
                blocks.below(PEOPLE, 1),
                headline="Menschen am Institut",
                sort="getId",
                batchSize=10,
                filters=[
                    blocks.search_filter("Name oder Thema"),
                    blocks.tag_filter("Aufgabe", ROLES),
                ],
            ),
            blocks.listing(
                "meldungen",
                blocks.types("News Item"),
                blocks.tagged(institute.name),
                headline="Aktuelles aus dem Institut",
                sort="effective",
                newest_first=True,
                limit=5,
            ),
        ],
    )


def _chair_values(chair, random):
    return {
        "chair": chair.name,
        "institute": chair.institute.name,
        "topics": join(chair.topics),
        "year": random.randint(1974, 2022),
    }


def chair_page(chair, projects):
    random = random_for(chair.path)
    texts, values = data("texts")["chair"], _chair_values(chair, random)
    description = f"Themen: {join(chair.topics)}."
    nodes = [
        *blocks.heading(chair.name, description),
        _paragraph(random.choice(texts["intro"]).format(**values)),
        node("h2", "Forschung"),
    ]
    for topic, text in zip(chair.topics, random.sample(texts["research"], 3), strict=True):
        nodes += [node("h3", topic), _paragraph(text.format(**values | {"topic": topic}))]
    nodes += [
        _paragraph(
            "Alle Titel stehen unter ", _reference("Publikationen", f"{chair.path}/{PAPERS}"), "."
        ),
        node("h2", "Lehre"),
        _paragraph(random.choice(texts["teaching"])),
        _paragraph(
            "Freie Themen findest du unter ",
            _reference("Abschlussarbeiten", f"{chair.path}/{THESES}"),
            ".",
        ),
    ]
    nodes.append(
        blocks.listing(
            "lehrveranstaltungen",
            blocks.types("Page Node"),
            blocks.tagged(*COURSE_KINDS, COLLOQUIUM),
            blocks.below(chair.path, 1),
            sort="sortable_title",
            batchSize=6,
            filters=[blocks.tag_filter("Art und Semester", (*COURSE_KINDS, COLLOQUIUM, *TERMS))],
        )
    )
    nodes.append(blocks.references("Team", chair.staff))
    published = [project for project in projects if project.published]
    if published:
        nodes.append(blocks.references("Projekte", published))
    return Item(
        chair.path,
        "Page Node",
        chair.name,
        description,
        chair.tags,
        blocks=nodes,
        in_navigation=True,
    )


def _courses(chair):
    for topic in chair.topics:
        for kind in COURSE_KINDS:
            yield kind, topic
    yield COLLOQUIUM, chair.name


def course_pages(chair):
    texts = data("texts")["module"]
    for kind, topic in _courses(chair):
        title = f"{kind}: {topic}"
        path = f"{chair.path}/{slug(title)}"
        random = random_for(path)
        lecturer = random.choice([
            person for person in chair.staff if person.role in TEACHING_ROLES
        ])
        term, credits = random.choice(TERMS), random.choice((3, 5, 6, 9))
        goals = random.sample(texts["goals"], random.randint(3, 6))
        methods = random.sample(texts["method"], random.randint(1, 3))
        description = f"{kind} im {term}, {credits} Leistungspunkte."
        yield Item(
            path,
            "Page Node",
            title,
            description,
            (chair.institute.faculty.tag, kind, term),
            blocks=[
                *blocks.heading(title, description),
                _paragraph(random.choice(texts["intro"]).format(topic=topic)),
                *[_paragraph(method) for method in methods],
                node("h2", "Lernziele"),
                *[bullet(goal) for goal in goals],
                node("h2", "Auf einen Blick"),
                _facts([
                    ("Umfang", f"{credits} Leistungspunkte"),
                    ("Angebot", f"jedes {term}"),
                    ("Prüfung", random.choice(texts["exam"])),
                    ("Sprache", random.choice(("Deutsch", "Deutsch", "Englisch"))),
                ]),
                _paragraph(
                    "Fragen beantwortet ",
                    _reference(lecturer.name, lecturer.path),
                    " am Lehrstuhl für ",
                    _reference(chair.name, chair.path),
                    ".",
                ),
                blocks.metadata("Einordnung", "subjects", "relatedItems"),
            ],
            published=random.random() >= PRIVATE_SHARE,
            related=(chair.path, lecturer.path),
        )


def _publication_lines(chair, random):
    for year in range(2026, 2026 - random.randint(4, 12), -1):
        yield node("h2", str(year))
        for _ in range(random.randint(2, 5)):
            authors = random.sample(chair.staff, random.randint(1, min(3, len(chair.staff))))
            first = random.randint(3, 240)
            yield bullet(
                f"{'; '.join(author.citation for author in authors)} ({year}):"
                f" {random.choice(chair.topics)}. {random.choice(THESIS_SUBTITLES)}."
                f" Auenstädter Beiträge {year - 1980},"
                f" S. {first}–{first + random.randint(8, 34)}."
            )


def chair_subpages(chair):
    path = f"{chair.path}/{PAPERS}"
    title, description = "Publikationen", f"Veröffentlichungen des Lehrstuhls für {chair.name}."
    yield Item(
        path,
        "Page Node",
        title,
        description,
        chair.tags,
        blocks=[
            *blocks.heading(title, description),
            *_publication_lines(chair, random_for(path)),
        ],
    )
    path = f"{chair.path}/{THESES}"
    random = random_for(path)
    title, description = "Abschlussarbeiten", f"Freie und vergebene Themen: {chair.name}."
    rows = [
        (
            f"{random.choice(chair.topics)}: {subtitle}",
            random.choice(("Bachelor", "Master")),
            random.choice(("frei", "frei", "vergeben", "abgeschlossen")),
        )
        for subtitle in random.sample(THESIS_SUBTITLES, random.randint(3, 6))
    ]
    yield Item(
        path,
        "Page Node",
        title,
        description,
        chair.tags,
        blocks=[
            *blocks.heading(title, description),
            table([("Thema", "Abschluss", "Stand"), *rows]),
            _paragraph(
                "Eigene Vorschläge sind willkommen. Schreib an ",
                _reference(chair.professor.name, chair.professor.path),
                ".",
            ),
        ],
    )


def _contact(person, random):
    building, floor, door = random.choice("ABCDEFR"), random.randint(0, 4), random.randint(1, 40)
    day = random.choice(("Montag", "Dienstag", "Mittwoch", "Donnerstag"))
    return _facts([
        ("E-Mail", person.email),
        ("Durchwahl", f"-{random.randint(1000, 9999)}"),
        ("Raum", f"Haus {building}, {floor}.{door:02}"),
        ("Sprechzeit", f"{day}, {random.randint(9, 15)} Uhr"),
    ])


def person_pages(chair):
    texts = data("texts")["person"]
    for person in chair.staff:
        random = random_for(person.path)
        description = f"{person.role} · {chair.name}"
        nodes = blocks.heading(person.name, description)
        if person.role in ("Sekretariat", "Labor und Technik"):
            nodes.append(_paragraph("Ansprechperson für Termine, Räume, Geräte und Schlüssel."))
        else:
            nodes.append(
                _paragraph(random.choice(texts["about"]).format(topics=join(person.topics)))
            )
            career = random.choice(texts["path"])
            values = {"institute": chair.institute.name, "year": random.randint(1996, 2025)}
            nodes.append(_paragraph(career.format(**values)))
        nodes += [
            node("h2", "Kontakt"),
            _contact(person, random),
            _paragraph("Lehrstuhl für ", _reference(chair.name, chair.path), "."),
        ]
        yield Item(
            person.path,
            "Page Node",
            person.name,
            description,
            (chair.institute.faculty.tag, chair.institute.name, person.role),
            blocks=nodes,
            related=(chair.path,),
        )


def project_pages(chair):
    texts = data("texts")["project"]
    base = random_for(f"{chair.path}#projekte")
    for topic in base.sample(chair.topics, PROJECTS_PER_CHAIR):
        title = base.choice(texts["names"]).format(topic=topic)
        path = f"forschung/projekte/{slug(title)}"
        random = random_for(path)
        lead = random.choice(chair.staff[:3])
        start, funding = random.randint(2021, 2026), random.choice(texts["funding"])
        end = start + random.randint(2, 5)
        description = f"Projekt am {chair.institute.name}, Laufzeit {start} bis {end}."
        methods = random.sample(texts["method"], random.randint(1, 3))
        yield Item(
            path,
            "Page Node",
            title,
            description,
            (chair.institute.faculty.tag, funding),
            blocks=[
                *blocks.heading(title, description),
                node("h2", "Worum es geht"),
                _paragraph(random.choice(texts["goal"]).format(topic=topic)),
                node("h2", "Wie wir vorgehen"),
                *[_paragraph(method) for method in methods],
                _facts([
                    ("Laufzeit", f"{start} bis {end}"),
                    ("Förderung", funding),
                    ("Volumen", f"{random.randint(8, 190) * 10}.000 Euro"),
                ]),
                _paragraph("Leitung: ", _reference(lead.name, lead.path)),
                blocks.metadata("Mehr dazu", "relatedItems", "subjects"),
            ],
            published=random.random() >= PRIVATE_SHARE,
            effective=moment(random, datetime(2021, 1, 4), datetime(2026, 12, 1)),
            related=(chair.path, lead.path),
        )


def _semester_rows(programme, faculty, random):
    topics = [topic for chair in faculty.chairs for topic in chair.topics]
    semesters = {"Bachelor": 6, "Master": 4, "Staatsexamen": 10}[programme.level]
    for semester in range(1, semesters):
        yield str(semester), ", ".join(random.sample(topics, 3)), "30"
    yield str(semesters), "Abschlussarbeit und Prüfung", "30"


def programme_pages(faculty):
    texts = data("texts")["programme"]
    for programme in faculty.programmes:
        random = random_for(programme.path)
        title, level = programme.title, programme.level
        access = random.choice(("Zulassungsfrei", "Zulassungsfrei", "Zulassungsbeschränkt"))
        rows = list(_semester_rows(programme, faculty, random))
        description = f"{level} an der {faculty.name}, Regelstudienzeit {len(rows)} Semester."
        plan, rules = f"{programme.path}/studienverlauf", f"{programme.path}/pruefungsordnung.pdf"
        yield Item(
            programme.path,
            "Page Node",
            title,
            description,
            (level, faculty.tag, access),
            blocks=[
                *blocks.heading(title, description),
                blocks.columns(
                    (
                        "58%",
                        [
                            _paragraph(
                                random.choice(texts["about"]).format(programme=programme.name)
                            ),
                            node("h2", "Passt das zu mir?"),
                            *[bullet(text) for text in random.sample(texts["fit"], 3)],
                        ],
                    ),
                    (
                        "42%",
                        [
                            _facts([
                                ("Abschluss", programme.degree),
                                ("Dauer", f"{len(rows)} Semester"),
                                ("Zugang", access),
                                ("Beginn", random.choice(TERMS)),
                            ]),
                            node("p", [_reference("Studienverlauf ansehen", plan)]),
                            node("p", [_reference("Prüfungsordnung (PDF)", rules)]),
                        ],
                    ),
                ),
                node("h2", "Berufsfelder"),
                *[bullet(text) for text in random.sample(texts["careers"], 4)],
                node("toggle", "Kann ich in Teilzeit studieren?"),
                node(
                    "p",
                    "Ja. Die Regelstudienzeit verlängert sich dann entsprechend, die Prüfungen"
                    " bleiben dieselben.",
                    indent=1,
                ),
                node("toggle", "Muss ich Vorkurse besuchen?"),
                node("p", "Nein, wir empfehlen sie aber nach einer längeren Pause.", indent=1),
                blocks.promo(
                    "bewerbung",
                    "Bereit für den ersten Schritt?",
                    "Alle Fristen und Unterlagen findest du auf einer Seite.",
                    faculty.path,
                    ("Jetzt bewerben", "studium/bewerbung"),
                    ("Zur Fakultät", faculty.path),
                    theme="accent",
                ),
            ],
            image=faculty.image,
            image_caption=faculty.alt,
        )
        plan_title = "Studienverlauf"
        plan_description = f"Empfohlener Ablauf für {title}."
        yield Item(
            plan,
            "Page Node",
            plan_title,
            plan_description,
            (faculty.tag,),
            blocks=[
                *blocks.heading(plan_title, plan_description),
                table([("Semester", "Inhalte", "Leistungspunkte"), *rows]),
                _paragraph("Zurück zum Studiengang ", _reference(title, programme.path), "."),
            ],
        )
        yield Item(
            rules,
            "File",
            f"Prüfungsordnung {title}",
            "Beispieldokument für die Demo.",
            (faculty.tag,),
            file=document(
                f"Prüfungsordnung {title}",
                [
                    "Universität Auenstadt",
                    faculty.name,
                    "",
                    "§ 1 Diese Ordnung ist ein Beispiel und regelt nichts.",
                    f"§ 2 Die Regelstudienzeit beträgt {len(rows)} Semester.",
                    "§ 3 Jede Prüfung kann zweimal wiederholt werden.",
                ],
            ),
        )
