import transaction
from plone.dexterity.schema import SCHEMA_CACHE
from Products.CMFPlone.interfaces import INonInstallable
from zope.interface import implementer

from plone import api
from plone.blicca.distribution.university.importer import create_university


@implementer(INonInstallable)
class HiddenProfiles:
    def getNonInstallableProfiles(self):
        return ["plone.blicca.distribution:university"]

    def getNonInstallableProducts(self):
        return []


def install_university(setup_tool):
    site = api.portal.get()

    def commit():
        transaction.commit()
        site._p_jar.cacheGC()

    # A site created in this transaction has behaviors the cache does not know yet.
    SCHEMA_CACHE.clear()
    commit()
    create_university(site, checkpoint=commit)
