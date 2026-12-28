"""The university's people and units, read from ``data/`` with fixed random choices."""

import tomllib
from dataclasses import dataclass
from dataclasses import field
from functools import cache
from itertools import product
from pathlib import Path
from random import Random

from plone.blicca.distribution.university.items import random_for
from plone.blicca.distribution.university.items import SEED
from plone.blicca.distribution.university.items import slug


DATA = Path(__file__).parent / "data"
PEOPLE = "universitaet/personen"
EVENTS = "aktuelles/veranstaltungen"
PROFESSOR = "Professur"
ROLES = {
    PROFESSOR: (1, 1),
    "Wissenschaftliche Mitarbeit": (2, 3),
    "Promotion": (1, 3),
    "Labor und Technik": (0, 1),
    "Sekretariat": (0, 1),
}
DEGREE_LEVELS = {"B": "Bachelor", "M": "Master", "S": "Staatsexamen"}


@dataclass
class Person:
    name: str
    path: str
    role: str
    topics: tuple

    @property
    def title(self):
        return self.name

    @property
    def email(self):
        return f"{slug(self.name)}@uni-auenstadt.example"

    @property
    def citation(self):
        first, last = self.name.split(" ", 1)
        return f"{last}, {first[0]}."


@dataclass
class Chair:
    name: str
    topics: tuple
    institute: "Institute"
    path: str
    staff: list = field(default_factory=list)

    @property
    def title(self):
        return self.name

    @property
    def tags(self):
        return (self.institute.faculty.tag, self.institute.name)

    @property
    def professor(self):
        return self.staff[0]


@dataclass
class Institute:
    name: str
    faculty: "Faculty"
    path: str
    chairs: list = field(default_factory=list)

    @property
    def title(self):
        return self.name


@dataclass
class Programme:
    name: str
    degree: str
    path: str

    @property
    def title(self):
        return f"{self.name} ({self.degree})"

    @property
    def level(self):
        return DEGREE_LEVELS[self.degree.removeprefix("LL.")[0]]


@dataclass
class Faculty:
    name: str
    tag: str
    path: str
    image: str
    alt: str
    intro: str
    programmes: list
    institutes: list = field(default_factory=list)

    @property
    def title(self):
        return self.name

    @property
    def chairs(self):
        return [chair for institute in self.institutes for chair in institute.chairs]


@cache
def table(name):
    return tomllib.loads((DATA / f"{name}.toml").read_text(encoding="utf-8"))


def _names():
    people = table("people")
    names = [f"{first} {last}" for first, last in product(*people.values())]
    Random(SEED).shuffle(names)
    # Two names such as "Zöller" and "Zoeller" must not share an address.
    return iter({slug(name): name for name in names}.values())


def _staff(topics, path, names):
    random = random_for(path)
    for role, (fewest, most) in ROLES.items():
        for _ in range(random.randint(fewest, most)):
            name = next(names)
            first, last = name.split(" ", 1)
            yield Person(
                name, f"{PEOPLE}/{slug(f'{last} {first}')}", role, tuple(random.sample(topics, 2))
            )


def _programme(row):
    name, degree = row.split(" | ")
    programme_id = f"{slug(name)}-{slug(degree.replace('.', ''))}"
    return Programme(name, degree, f"studium/studiengaenge/{programme_id}")


@cache
def university():
    """All faculties; the same objects on every call."""
    names = _names()
    faculties = []
    for row in table("faculties")["faculty"]:
        path = f"fakultaeten/{row['id']}"
        faculty = Faculty(
            path=path,
            programmes=[_programme(programme) for programme in row["programmes"]],
            **{key: row[key] for key in ("name", "tag", "image", "alt", "intro")},
        )
        faculties.append(faculty)
        for institute_name, chairs in row["institutes"].items():
            institute_id = slug(institute_name.removeprefix("Institut für "))
            institute = Institute(institute_name, faculty, f"{path}/{institute_id}")
            faculty.institutes.append(institute)
            for chair_row in chairs:
                name, *topics = chair_row.split(" | ")
                chair_path = f"{institute.path}/{slug(name)}"
                staff = list(_staff(topics, chair_path, names))
                institute.chairs.append(Chair(name, tuple(topics), institute, chair_path, staff))
    return tuple(faculties)
