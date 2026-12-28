import re
from datetime import datetime

import pytest

from plone.blicca.distribution.university.importer import PICTURES
from plone.blicca.distribution.university.importer import SECTIONS
from plone.blicca.distribution.university.items import FULL
from plone.blicca.distribution.university.items import Scope
from plone.blicca.distribution.university.items import slug
from plone.blicca.distribution.university.items import uid
from plone.blicca.distribution.university.plan import build


ONE_CHAIR = Scope(faculties=("umweltwissenschaften",), institutes=1, chairs=1)


@pytest.fixture(scope="module")
def plan():
    return build(FULL)


def nodes_of(value):
    if isinstance(value, list):
        for entry in value:
            yield from nodes_of(entry)
    elif isinstance(value, dict):
        yield value
        for entry in value.values():
            yield from nodes_of(entry)


def link_urls(value):
    return [node["url"] for node in nodes_of(value) if node.get("type") == "a"]


def test_size_of_the_full_site(plan):
    assert 5000 <= len(plan) <= 6000
    types = {item.portal_type for item in plan}
    assert types == {"Page Node", "News Item", "Event", "File", "Image"}


def test_main_navigation_has_at_most_six_entries(plan):
    sections = tuple(item.path for item in plan if item.in_navigation and not item.parent)
    assert sections == SECTIONS
    # Plone puts the home page in front of them.
    assert len(sections) + 1 <= 6


@pytest.mark.parametrize("section", SECTIONS)
def test_mega_menu_of_a_section_stays_short(plan, section):
    in_menu = [
        item
        for item in plan
        if item.in_navigation and item.path.startswith(f"{section}/") and item.path.count("/") <= 2
    ]
    assert 0 < len(in_menu) <= 20


def test_addresses_and_uids_are_unique(plan):
    assert len({item.path for item in plan}) == len(plan)
    assert len({item.uid for item in plan}) == len(plan)


def test_ids_are_valid_url_segments(plan):
    for item in plan:
        assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*(\.pdf)?", item.id), item.path


def test_slug_spells_out_umlauts():
    assert slug("Größe, Übung & Şahin") == "groesse-uebung-sahin"


@pytest.mark.parametrize("scope", [FULL, ONE_CHAIR])
def test_parents_and_relation_targets_come_first(scope):
    created = {""}
    for item in build(scope):
        assert {item.parent, *item.related} <= created, item.path
        created.add(item.path)


@pytest.mark.parametrize("scope", [FULL, ONE_CHAIR])
def test_published_items_point_to_published_items_only(scope):
    items = build(scope)
    published = {item.uid for item in items if item.published}
    for item in items:
        assert item.linked_uids | {uid(path) for path in item.related} <= published, item.path


def test_path_criteria_name_existing_items(plan):
    uids = {item.uid for item in plan}
    for item in plan:
        for node in nodes_of(item.blocks):
            if node.get("i") == "path":
                assert node["v"].partition("::")[0] in uids, item.path


def test_block_ids_are_unique_within_a_page(plan):
    for item in plan:
        ids = [node["id"] for node in nodes_of(item.blocks) if node.get("@type") and "id" in node]
        assert len(ids) == len(set(ids)), item.path


def test_filters_offer_only_tags_in_use(plan):
    tags = {tag for item in plan for tag in item.subjects}
    for item in plan:
        for node in nodes_of(item.blocks):
            assert set(node.get("allowList", ())) <= tags, item.path


def test_a_small_share_is_private(plan):
    private = [item for item in plan if not item.published]
    assert 0.02 < len(private) / len(plan) < 0.06
    assert {item.portal_type for item in private} == {"Page Node", "News Item", "Event"}


def test_news_is_never_dated_after_the_release(plan):
    news = [item.effective for item in plan if item.portal_type == "News Item"]
    assert min(news) >= datetime(2024, 10, 1)
    assert max(news) < datetime(2026, 12, 22)


def test_images_are_bundled(plan):
    names = {item.image for item in plan if item.image}
    assert names == {picture.stem for picture in PICTURES.glob("*.jpg")}


def test_images_state_their_licence(plan):
    images = [item for item in plan if item.portal_type == "Image"]
    assert images
    assert all("CC0 1.0" in item.details["rights"] for item in images)


def test_imprint_states_the_licence_of_the_images(plan):
    imprint = next(item for item in plan if item.path == "impressum")
    licence = "https://creativecommons.org/publicdomain/zero/1.0/deed.de"
    assert licence in link_urls(imprint.blocks)


def test_plan_is_the_same_every_time(plan):
    assert build(FULL) == plan


def test_no_placeholder_is_left_in_the_copy(plan):
    for item in plan:
        copy = f"{item.title}{item.description}{item.text}"
        assert "{" not in copy and "](" not in copy, item.path
