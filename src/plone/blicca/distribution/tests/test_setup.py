import pytest
from plone.app.testing import setRoles
from plone.app.testing import TEST_USER_ID
from plone.blicca.auroraeditor.blockaddons import loadable_addons
from plone.distribution.api import distribution

from plone import api
from plone.blicca.distribution.testing import DEFAULT_ADDONS


def test_site_distribution(integration):
    site = integration["portal"]
    blicca = distribution.get_current_distribution(site)
    assert blicca.name == "blicca"
    assert not blicca.headless
    assert "EasyForm" in site.portal_types
    assert "volto.blocks" not in site.portal_types["Document"].behaviors


@pytest.mark.parametrize("package", DEFAULT_ADDONS)
def test_default_addon_installed(integration, package):
    installer = api.addon.get_installer(integration["portal"])
    assert installer.is_product_installed(package)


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
