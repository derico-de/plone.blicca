from plone.app.testing import IntegrationTesting
from plone.app.testing import PLONE_SITE_ID
from plone.distribution.testing.layer import PloneDistributionFixture


DEFAULT_ADDONS = (
    "plone.blicca.auroraeditor",
    "collective.blicca.footerblocks",
    "collective.blicca.referencelist",
    "derico.blicca.actionsblock",
    "derico.blicca.listingfilters",
    "derico.blicca.metadatablock",
    "derico.blicca.promoblock",
    "plone.app.caching",
    "collective.easyform",
)
DEMO_THEME = "plonetheme.clara"


class BliccaFixture(PloneDistributionFixture):
    PACKAGE_NAME = "plone.blicca.distribution"
    SITES = (
        (
            "blicca",
            {
                "site_id": "bakery",
                "title": "Test bakery",
                "default_language": "de",
                "setup_content": True,
            },
        ),
        ("blicca", {"site_id": PLONE_SITE_ID, "title": "Blicca", "setup_content": False}),
    )
    _distribution_products = (
        *PloneDistributionFixture._distribution_products,
        ("collective.volto.footer", {"loadZCML": True}),
        *((package, {"loadZCML": True}) for package in (*DEFAULT_ADDONS, DEMO_THEME)),
    )

    def setUpDefaultContent(self, app):
        # Match Zope's cache size so the import commit does not evict the new site manager.
        app._p_jar.db().setCacheSize(5000)
        super().setUpDefaultContent(app)


INTEGRATION_TESTING = IntegrationTesting(bases=(BliccaFixture(),), name="Blicca:Integration")
