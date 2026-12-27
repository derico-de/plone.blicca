"""Aurora blocks in the format the editor stores."""

from plone.blicca.distribution.university.items import link
from plone.blicca.distribution.university.items import uid
from plone.blicca.distribution.university.markup import leaf
from plone.blicca.distribution.university.markup import node


OPERATION = "plone.app.querystring.operation"


def heading(title, description):
    return [node("title", title), node("description", description)]


def _block(block_type, **settings):
    return {"@type": block_type, "type": "ploneBlock", "children": [leaf("")], **settings}


def image(path, alt, caption_id):
    return _block("image", id=caption_id, align="center", size="l", alt=alt, url=link(path))


def columns(*widths_and_nodes):
    """Each column is a pair of its width and its nodes."""
    children = [node("column", nodes, width=width) for width, nodes in widths_and_nodes]
    return node("column_group", children, blockWidth="layout")


def promo(block_id, title, description, picture, primary, secondary=None, **settings):
    """``primary`` and ``secondary`` are pairs of a label and a site path."""
    data = {
        "id": block_id,
        "blockWidth": "layout",
        "copyPosition": "middle",
        "title": title,
        "description": description,
        "image": link(picture),
        "imagePlacement": "right",
        "theme": "dark",
        "cta_primary_label": primary[0],
        "cta_primary_link": link(primary[1]),
        "cta_primary_variant": "button",
    }
    if secondary:
        data["cta_secondary_label"] = secondary[0]
        data["cta_secondary_link"] = link(secondary[1])
        data["cta_secondary_variant"] = "link"
    return _block("promo", **{**data, **settings})


def types(*portal_types):
    return {"i": "portal_type", "o": f"{OPERATION}.selection.any", "v": list(portal_types)}


def tagged(*tags):
    return {"i": "Subject", "o": f"{OPERATION}.selection.any", "v": list(tags)}


def below(path, depth=None):
    value = uid(path) if depth is None else f"{uid(path)}::{depth}"
    return {"i": "path", "o": f"{OPERATION}.string.absolutePath", "v": value}


def search_filter(title):
    return {"field": "SearchableText", "title": title}


def tag_filter(title, allowed=()):
    entry = {"field": "Subject", "title": title}
    return {**entry, "allowList": list(allowed)} if allowed else entry


def listing(block_id, *criteria, sort="getObjPositionInParent", newest_first=False, **settings):
    """Without criteria the listing shows the children of its page."""
    limit = settings.pop("limit", None)
    querystring = {"query": list(criteria), "sort_on": sort}
    if newest_first:
        querystring["sort_order"] = "descending"
    if limit:
        querystring |= {"limit": limit, "b_size": limit}
    if "headline" in settings:
        settings.setdefault("headlineTag", "h2")
    data = {"id": block_id, "blockWidth": "layout", "variation": "default", **settings}
    return _block("listing", querystring=querystring, **data)


def references(headline, items, variation="default"):
    return _block(
        "plone-collective.referencelist",
        id=f"liste-{uid(headline)[:8]}",
        blockWidth="layout",
        headline=headline,
        headlineTag="h2",
        variation=variation,
        linkItems=True,
        references=[
            {
                "@id": link(item.path),
                "@type": "Page Node",
                "UID": uid(item.path),
                "title": item.title,
            }
            for item in items
        ],
    )


def metadata(title, *fields):
    return _block(
        "derico.metadataSection",
        title=title,
        layout="table",
        fields=[{"field": name, "showLabel": True} for name in fields],
    )


def actions(category):
    return _block("actions", category=category)
