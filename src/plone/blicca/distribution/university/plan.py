from plone.blicca.distribution.university import central
from plone.blicca.distribution.university import faculties as units
from plone.blicca.distribution.university import news
from plone.blicca.distribution.university.items import FULL
from plone.blicca.distribution.university.structure import university


def _faculties(scope):
    names = scope.faculties
    return [f for f in university() if names is None or f.path.rpartition("/")[2] in names]


def build(scope=FULL):
    """All items of the site, parents and the targets of relations first."""
    faculties = _faculties(scope)
    institutes = [i for faculty in faculties for i in faculty.institutes[: scope.institutes]]
    chairs = [chair for institute in institutes for chair in institute.chairs[: scope.chairs]]
    projects = {chair.path: list(units.project_pages(chair)) for chair in chairs}
    items = [*central.images(), *central.home(), *central.pages()]
    items += [units.faculty_page(faculty, chairs) for faculty in university()]
    items += [units.institute_page(institute) for institute in institutes]
    for chair in chairs:
        items.append(units.chair_page(chair, projects[chair.path]))
        items += units.person_pages(chair)
        items += units.course_pages(chair)
        items += units.chair_subpages(chair)
        items += projects[chair.path]
    for faculty in faculties:
        items += units.programme_pages(faculty)
    items += news.year_pages()
    for institute in institutes:
        members = [chair for chair in chairs if chair.institute is institute]
        items += news.news_items(institute, members)
        items += news.events(institute, members)
    return items
