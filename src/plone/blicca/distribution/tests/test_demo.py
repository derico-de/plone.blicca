from types import SimpleNamespace

import pytest
from plone.app.testing import logout
from plone.browserlayer.layer import mark_layer
from plone.distribution.api import distribution
from zope.component import getMultiAdapter
from zope.component import hooks

from plone import api


def test_demo_is_opt_in(integration):
    site = integration["portal"]
    blicca = distribution.get_current_distribution(site)
    assert blicca.schema["properties"]["setup_content"]["default"] is False
    assert blicca.uischema.get("setup_content", {}).get("ui:widget") != "hidden"
    assert "willkommen" not in site
    assert "rezepte" not in site


@pytest.fixture
def bakery(integration):
    site = integration["app"]["bakery"]
    with hooks.site(site):
        logout()
        yield site


def test_bakery_pages(bakery):
    assert bakery.Title() == "Test bakery"
    assert bakery.getDefaultPage() == "willkommen"
    assert bakery.footer["blocks"]["main"]["@type"] == "plate"
    assert api.portal.get_registry_record("plone.site_logo")
    assert bakery.sauerteig.pflegen.auffrischen.portal_type == "Page Node"
    pages = api.content.find(portal_type="Page Node")
    assert len(pages) == 17
    for brain in pages:
        page = brain.getObject()
        assert brain.review_state == "published"
        assert page.blocks["main"]["@type"] == "plate"
        assert page.blocks["main"]["value"]


def test_demo_promos_and_recipe_filters(bakery, integration):
    request = integration["request"]
    mark_layer(bakery, SimpleNamespace(request=request))
    home = getMultiAdapter((bakery.willkommen, request), name="aurora-blocks-view").render()
    assert 'class="promo-image"' in home
    assert f'href="/{bakery.id}/rezepte/hausbrot"' in home
    recipes = getMultiAdapter((bakery.rezepte, request), name="aurora-blocks-view")
    request.set("ACTUAL_URL", bakery.rezepte.absolute_url())
    listing = recipes.render()
    assert listing.count("<article") == 6
    assert 'data-listing-value="Brötchen"' in listing
    request.form["rezeptsuche.Subject"] = ["Kuchen"]
    cakes = recipes.render()
    assert cakes.count("<article") == 2
    request.form["rezeptsuche.SearchableText"] = "Brombeeren"
    result = recipes.render()
    assert result.count("<article") == 1
    assert "Brombeertarte" in result
