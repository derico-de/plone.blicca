from base64 import b64decode
from types import SimpleNamespace

import pytest
from plone.app.linkintegrity.utils import getOutgoingLinks
from plone.app.testing import login
from plone.app.testing import logout
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.app.testing import TEST_USER_NAME
from plone.browserlayer.layer import mark_layer
from plone.distribution.api import distribution
from plone.portlets.interfaces import IPortletManager
from plone.portlets.interfaces import IPortletRetriever
from zope.component import getMultiAdapter
from zope.component import getUtility

from plone import api
from plone.blicca.distribution.tests.test_university_plan import link_urls
from plone.blicca.distribution.university.importer import add_item
from plone.blicca.distribution.university.importer import create_university
from plone.blicca.distribution.university.items import Item
from plone.blicca.distribution.university.items import Scope
from plone.blicca.distribution.university.markup import node
from plone.blicca.distribution.university.plan import build
from plone.blicca.distribution.university.structure import EVENTS
from plone.blicca.distribution.university.structure import PEOPLE


SMALL = Scope(faculties=("umweltwissenschaften",), institutes=1, chairs=1)
INSTITUTE = "fakultaeten/umweltwissenschaften/oekologie"


@pytest.fixture
def site(integration):
    site = integration["portal"]
    setRoles(site, TEST_USER_ID, ["Manager"])
    create_university(site, SMALL)
    mark_layer(site, SimpleNamespace(request=integration["request"]))
    logout()
    yield site
    login(site, TEST_USER_NAME)


def render(site, path):
    page = site.unrestrictedTraverse(path)
    request = site.REQUEST
    request.set("ACTUAL_URL", page.absolute_url())
    return getMultiAdapter((page, request), name="aurora-blocks-view").render()


def test_every_item_is_created_as_planned(site):
    catalog = api.portal.get_tool("portal_catalog")
    site_path = "/".join(site.getPhysicalPath())
    brains = {brain.UID: brain for brain in catalog.unrestrictedSearchResults(path=site_path)}
    for item in build(SMALL):
        brain = brains[item.uid]
        assert brain.getPath() == f"{site_path}/{item.path}"
        assert brain.portal_type == item.portal_type
        assert brain.Subject == item.subjects
        if item.portal_type not in ("File", "Image"):
            assert brain.review_state == ("published" if item.published else "private")
            assert brain.effective.asdatetime().date() == item.effective.date()


def test_every_published_page_renders(site):
    for item in build(SMALL):
        if item.portal_type == "Page Node" and item.published:
            html = render(site, item.path)
            assert "resolveuid" not in html, item.path
            assert "block-error" not in html, item.path


def test_page_without_blocks_lists_its_content(site):
    login(site, TEST_USER_NAME)
    add_item(site, Item("ordner", "Page Node", "Ordner"))
    add_item(site, Item("ordner/unterseite", "Page Node", "Unterseite", blocks=[node("p", "Text")]))
    assert site.ordner.getLayout() == "listing_view"
    assert site.ordner.unterseite.getLayout() == "aurora-blocks-view"
    assert "Unterseite" in site.ordner.restrictedTraverse("listing_view")()


def test_images_store_their_licence(site):
    assert "CC0 1.0" in site.bilder.campus.Rights()


def test_home_page_shows_the_blocks(site):
    assert site.getDefaultPage() == "startseite"
    home = render(site, "startseite")
    assert 'class="promo-image"' in home
    assert "Fakultät für Informatik" in home
    assert home.count("<article") > 9


def test_chair_lists_its_courses_only(site):
    chair = next(item for item in build(SMALL) if item.parent == INSTITUTE)
    courses = [
        item
        for item in build(SMALL)
        if item.parent == chair.path and item.published and len(item.subjects) == 3
    ]
    site.REQUEST.form["lehrveranstaltungen.Subject"] = ["Kolloquium", "Seminar"]
    html = render(site, chair.path)
    listing = html[html.index('id="listing-lehrveranstaltungen-results"') : html.index("Team</h2>")]
    expected = [item for item in courses if item.subjects[1] in ("Kolloquium", "Seminar")]
    assert listing.count("<article") == len(expected) > 0


@pytest.mark.parametrize("column", ["plone.leftcolumn", "plone.rightcolumn"])
def test_wide_sections_have_no_portlets(site, column):
    manager = getUtility(IPortletManager, name=column)
    for path in ("startseite", INSTITUTE):
        retriever = getMultiAdapter((site.unrestrictedTraverse(path), manager), IPortletRetriever)
        assert not retriever.getPortlets(), path


def test_people_can_be_filtered(site):
    everyone = render(site, PEOPLE).count("<article")
    site.REQUEST.form["personen.Subject"] = ["Informatik"]
    assert render(site, PEOPLE).count("<article") == 0
    site.REQUEST.form["personen.Subject"] = ["Umweltwissenschaften"]
    assert render(site, PEOPLE).count("<article") == everyone
    people = [item for item in build(SMALL) if item.parent == PEOPLE]
    site.REQUEST.form["personen.SearchableText"] = people[0].title
    result = render(site, PEOPLE)
    assert 1 <= result.count("<article") < everyone
    assert people[0].title in result


def test_private_items_are_hidden_from_visitors(site):
    items = [item for item in build(SMALL) if item.parent == EVENTS]
    items += [item for item in build(SMALL) if item.path.startswith(f"{INSTITUTE}/")]
    private = {item.uid for item in items if not item.published}
    assert private
    assert not api.content.find(UID=list(private))
    login(site, TEST_USER_NAME)
    assert len(api.content.find(UID=list(private))) == len(private)


def test_text_links_are_known_to_link_integrity(site):
    for item in build(SMALL):
        urls = link_urls(item.blocks)
        linked = {url.rpartition("/")[2] for url in urls if "resolveuid" in url}
        content = site.unrestrictedTraverse(item.path)
        targets = {relation.to_object.UID() for relation in getOutgoingLinks(content)}
        assert linked <= targets, item.path


def test_events_keep_their_local_time(site):
    for item in build(SMALL):
        if item.portal_type == "Event":
            event = site.unrestrictedTraverse(item.path)
            assert event.start.replace(tzinfo=None) == item.details["start"]
            assert event.start.tzinfo.zone == "Europe/Berlin"
            assert event.location == item.details["location"]


def test_a_second_run_leaves_the_content_alone(site):
    login(site, TEST_USER_NAME)
    before = len(api.content.find())
    create_university(site, SMALL)
    assert len(api.content.find()) == before


@pytest.mark.parametrize(
    "example_content, logo", [("bakery", b"krume.png"), ("university", b"logo.png")]
)
def test_each_demo_brings_its_logo(integration, example_content, logo):
    site = integration["portal"]
    blicca = distribution.get_current_distribution(site)
    answers = {"setup_content": True, "example_content": example_content}
    blicca.post_handler(blicca, site, answers)
    encoded_name = api.portal.get_registry_record("plone.site_logo").split(b";")[0]
    assert b64decode(encoded_name.removeprefix(b"filenameb64:")) == logo
