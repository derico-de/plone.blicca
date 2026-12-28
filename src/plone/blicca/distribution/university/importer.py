import logging
from datetime import datetime
from pathlib import Path
from time import monotonic

import pytz
import transaction
from DateTime import DateTime
from plone.app.linkintegrity.handlers import modifiedContent
from plone.app.textfield.value import RichTextValue
from plone.dexterity.utils import createContent
from plone.namedfile.file import NamedBlobFile
from plone.namedfile.file import NamedBlobImage
from plone.portlets.constants import CONTEXT_CATEGORY
from plone.portlets.interfaces import ILocalPortletAssignmentManager
from plone.portlets.interfaces import IPortletManager
from plone.uuid.interfaces import ATTRIBUTE_NAME
from z3c.relationfield import RelationValue
from zope.component import getMultiAdapter
from zope.component import getUtility
from zope.intid.interfaces import IIntIds

from plone import api
from plone.blicca.distribution.university import central
from plone.blicca.distribution.university.items import FULL
from plone.blicca.distribution.university.plan import build


logger = logging.getLogger(__name__)
PICTURES = Path(__file__).parent / "images"
BATCH = 250
# plone.event calls methods that only pytz time zones have.
TIMEZONE = pytz.timezone("Europe/Berlin")
WIDE_SECTIONS = (central.HOME, "universitaet", "studium", "forschung", "fakultaeten", "personen")
WIDE_SECTIONS += ("aktuelles", "veranstaltungen", "service", "international")


def plate(nodes):
    return {"main": {"@type": "plate", "value": nodes}}


def _picture(name):
    data = (PICTURES / f"{name}.jpg").read_bytes()
    return NamedBlobImage(data=data, contentType="image/jpeg", filename=f"{name}.jpg")


def _localized(value):
    return TIMEZONE.localize(value) if isinstance(value, datetime) else value


def _relations(site, item):
    intids = getUtility(IIntIds)
    targets = [site.unrestrictedTraverse(path) for path in item.related]
    return [RelationValue(intids.getId(target)) for target in targets]


def _fields(site, item):
    """Values by attribute name: createContent would set a field like ``subjects`` on the object."""
    fields = {
        "id": item.id,
        ATTRIBUTE_NAME: item.uid,
        "title": item.title,
        "description": item.description,
        "subject": item.subjects,
        "effective_date": DateTime(item.effective.isoformat(sep=" ")),
        "language": api.portal.get_default_language(),
        "exclude_from_nav": not item.in_navigation,
        **{name: _localized(value) for name, value in item.details.items()},
    }
    if item.blocks is not None:
        fields |= {"blocks": plate(item.blocks), "blocks_layout": {"items": []}}
    if item.text is not None:
        fields["text"] = RichTextValue(item.text, "text/html", "text/x-html-safe")
    if item.image:
        fields |= {"image": _picture(item.image), "image_caption": item.image_caption}
    if item.file is not None:
        fields["file"] = NamedBlobFile(item.file, "application/pdf", item.id)
    if item.related:
        fields["relatedItems"] = _relations(site, item)
    return fields


def add_item(site, item):
    container = site.unrestrictedTraverse(item.parent) if item.parent else site
    content = createContent(item.portal_type, **_fields(site, item))
    if item.portal_type == "Page Node" and not item.blocks:
        content.setLayout("listing_view")
    container._setObject(item.id, content)
    if item.published and api.portal.get_tool("portal_workflow").getChainFor(content):
        api.content.transition(container[item.id], to_state="published")


def _refresh_links(site, plan):
    """Record the links to items that did not exist yet when their page was added."""
    position = {item.uid: number for number, item in enumerate(plan)}
    for number, item in enumerate(plan):
        if any(position[uid] > number for uid in item.linked_uids):
            modifiedContent(site.unrestrictedTraverse(item.path), None)


def _set_up_site(site):
    site.setDefaultPage(central.HOME)
    site.footer = {"blocks": plate(central.footer()), "blocks_layout": {"items": []}}
    for column in ("plone.leftcolumn", "plone.rightcolumn"):
        portlets = getUtility(IPortletManager, name=column)
        for name in WIDE_SECTIONS:
            manager = getMultiAdapter((site[name], portlets), ILocalPortletAssignmentManager)
            manager.setBlacklistStatus(CONTEXT_CATEGORY, True)


def create_university(site, scope=FULL, checkpoint=transaction.savepoint):
    """``checkpoint`` runs after every batch of items and keeps the memory use flat."""
    if central.HOME in site:
        logger.info("%s already has the university content.", site.absolute_url())
        return
    started, plan = monotonic(), build(scope)
    for number, item in enumerate(plan, 1):
        add_item(site, item)
        if number % BATCH == 0 or number == len(plan):
            checkpoint()
            logger.info("%d of %d items, %.0f s", number, len(plan), monotonic() - started)
    _refresh_links(site, plan)
    _set_up_site(site)
    checkpoint()
    logger.info("University content created in %.0f s", monotonic() - started)
