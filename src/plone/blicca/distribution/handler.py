from base64 import b64encode
from pathlib import Path

from plone.distribution.handler import default_handler
from plone.distribution.handler import post_handler as plone_post_handler
from Products.CMFCore.indexing import processQueue


THEME_PROFILE = "profile-plonetheme.clara:default"
UNIVERSITY = "university"
UNIVERSITY_PROFILE = "profile-plone.blicca.distribution:university"
UNIVERSITY_LOGO = Path(__file__).parent / "university/images/logo.png"


def _wants_university(answers):
    return answers.get("setup_content") and answers.get("example_content") == UNIVERSITY


def handler(distribution, site, answers):
    if not _wants_university(answers):
        return default_handler(distribution, site, answers)
    default_handler(distribution, site, {**answers, "setup_content": False})
    site["portal_setup"].runAllImportStepsFromProfile(UNIVERSITY_PROFILE)
    return site


def _install_theme(site):
    """Install Clara without the starter pages it adds."""
    own = set(site.objectIds())
    site["portal_setup"].runAllImportStepsFromProfile(THEME_PROFILE)
    # Deleting a page that still waits for its indexing logs an error.
    processQueue()
    for name in set(site.objectIds()) - own:
        site.manage_delObjects(name)


def post_handler(distribution, site, answers):
    site.portal_types["Document"].global_allow = False
    _install_theme(site)
    if answers.get("setup_content") and not answers.get("site_logo"):
        krume = distribution.directory / "krume.png"
        logo = UNIVERSITY_LOGO if _wants_university(answers) else krume
        data = b64encode(logo.read_bytes()).decode("ascii")
        answers = {**answers, "site_logo": f"data:image/png;name={logo.name};base64,{data}"}
    return plone_post_handler(distribution, site, answers)
