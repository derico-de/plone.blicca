import pytest
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.blicca.auroraeditor.blockaddons import loadable_addons
from plone.distribution.api import distribution
from Products.CMFPlone.interfaces import INonInstallable
from zope.browsermenu.interfaces import IBrowserMenu
from zope.component import getUtility

from plone import api
from plone.blicca.distribution.handler import UNIVERSITY_PROFILE
from plone.blicca.distribution.testing import DEFAULT_ADDONS
from plone.blicca.distribution.testing import THEME


def test_site_distribution(integration):
    site = integration["portal"]
    blicca = distribution.get_current_distribution(site)
    assert blicca.name == "blicca"
    assert blicca.title == "Plone Blicca with Blocks"
    assert not blicca.headless
    assert "EasyForm" in site.portal_types
    assert "volto.blocks" not in site.portal_types["Document"].behaviors


def test_example_content_offers_bakery_first(integration):
    schema = distribution.get_current_distribution(integration["portal"]).schema
    field = schema["properties"]["example_content"]
    assert field["default"] == "bakery"
    assert [option["const"] for option in field["oneOf"]] == ["bakery", "university"]


def test_university_profile_is_not_offered_as_an_addon(integration):
    profile = UNIVERSITY_PROFILE.removeprefix("profile-")
    assert api.portal.get_tool("portal_setup").profileExists(profile)
    hidden = getUtility(INonInstallable, name="plone.blicca.distribution")
    assert profile in hidden.getNonInstallableProfiles()


@pytest.mark.parametrize("package", DEFAULT_ADDONS)
def test_default_addon_installed(integration, package):
    installer = api.addon.get_installer(integration["portal"])
    assert installer.is_product_installed(package)


def test_empty_site_gets_the_theme_without_its_starter_pages(integration):
    site = integration["portal"]
    assert api.addon.get_installer(site).is_product_installed(THEME)
    assert not {"front-page", "demo-content", "contact"} & set(site.objectIds())
    assert not site.getDefaultPage()


@pytest.mark.parametrize("example_content", ["bakery", "university"])
def test_demo_gets_no_starter_pages_from_the_theme(integration, example_content):
    site = integration["portal"]
    setRoles(site, TEST_USER_ID, ["Manager"])
    ids = site.objectIds()
    blicca = distribution.get_current_distribution(site)
    blicca.post_handler(blicca, site, {"setup_content": True, "example_content": example_content})
    assert site.objectIds() == ids


@pytest.mark.parametrize("container_type", [None, "Folder", "Page Node"])
def test_add_menu_offers_aurora_page_not_classic_page(integration, container_type):
    site = integration["portal"]
    setRoles(site, TEST_USER_ID, ["Manager"])
    container = site
    if container_type:
        container = api.content.create(container=site, type=container_type, title="Container")
    menu = getUtility(IBrowserMenu, name="plone_contentmenu_factory", context=container)
    items = menu.getMenuItems(container, integration["request"])
    types = {item.get("id") for item in items}
    assert "Page Node" in types
    assert "Document" not in types


def test_existing_classic_page_remains_editable(integration):
    site = integration["portal"]
    setRoles(site, TEST_USER_ID, ["Manager"])
    site.portal_types["Document"].global_allow = True
    page = api.content.create(container=site, type="Document", title="Original")
    blicca = distribution.get_current_distribution(site)
    blicca.post_handler(blicca, site, {})
    assert page.restrictedTraverse("@@edit") is not None
    page.setTitle("Updated")
    assert page.Title() == "Updated"


def test_nestable_aurora_pages(integration):
    site = integration["portal"]
    setRoles(site, TEST_USER_ID, ["Manager"])
    parent = api.content.create(container=site, type="Page Node", title="Parent")
    child = api.content.create(container=parent, type="Page Node", title="Child")
    assert "volto.blocks" in child.getTypeInfo().behaviors
    assert child.getLayout() == "aurora-blocks-view"


def test_aurora_can_load_block_bundles(integration):
    addons = loadable_addons(integration["portal"])
    types = {block_type for addon in addons for block_type in addon.types}
    assert {
        "actions",
        "derico.metadata",
        "derico.metadataSection",
        "listing",
        "plone-collective.referencelist",
        "promo",
    } <= types
