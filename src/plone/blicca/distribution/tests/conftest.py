from pytest_plone import fixtures_factory

from plone.blicca.distribution.testing import INTEGRATION_TESTING


globals().update(fixtures_factory(((INTEGRATION_TESTING, "integration"),)))
