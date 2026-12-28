import re
from dataclasses import dataclass
from dataclasses import field
from datetime import datetime
from datetime import timedelta
from random import Random
from unicodedata import normalize
from uuid import NAMESPACE_URL
from uuid import uuid5


SEED = "Universität Auenstadt"
RESOLVEUID = re.compile(r"resolveuid/([0-9a-f]{32})")
UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "ı": "i", "ø": "o"})


@dataclass(frozen=True)
class Scope:
    """Which part of the university to create; ``None`` means all of them.

    The central pages and the overview page of every faculty always exist,
    because other pages link to them.
    """

    faculties: tuple | None = None
    institutes: int | None = None
    chairs: int | None = None


FULL = Scope()


@dataclass
class Item:
    path: str
    portal_type: str
    title: str
    description: str = ""
    subjects: tuple = ()
    blocks: list | None = None
    text: str | None = None
    image: str | None = None
    image_caption: str = ""
    file: bytes | None = None
    published: bool = True
    in_navigation: bool = False
    effective: datetime = datetime(2024, 9, 2, 9, 0)
    related: tuple = ()
    details: dict = field(default_factory=dict)

    @property
    def id(self):
        return self.path.rpartition("/")[2]

    @property
    def parent(self):
        return self.path.rpartition("/")[0]

    @property
    def uid(self):
        return uid(self.path)

    @property
    def linked_uids(self):
        """The UIDs in links and in the blocks that point to other content."""
        return set(RESOLVEUID.findall(f"{self.blocks}{self.text}"))


def uid(path):
    return uuid5(NAMESPACE_URL, f"https://uni-auenstadt.example/{path}").hex


def link(path):
    if path.startswith("https://"):
        return path
    return f"../resolveuid/{uid(path)}"


def slug(text, limit=70):
    text = normalize("NFKD", text.lower().translate(UMLAUTS))
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9]+", "-", text).strip("-")
    return text if len(text) <= limit else text[:limit].rpartition("-")[0]


def random_for(path):
    """A generator of its own per item, so a changed item leaves all others as they are."""
    return Random(f"{SEED}/{path}")


def moment(random, first, last):
    """A working hour between two dates."""
    day = first + timedelta(days=random.randrange((last - first).days))
    return day.replace(hour=random.randint(8, 17), minute=random.choice((0, 15, 30, 45)))


def join(words):
    *head, last = words
    return f"{', '.join(head)} und {last}" if head else last
