from base64 import b64encode

from plone.distribution.handler import post_handler as plone_post_handler


def post_handler(distribution, site, answers):
    site.portal_types["Document"].global_allow = False
    if answers.get("setup_content") and not answers.get("site_logo"):
        logo = b64encode((distribution.directory / "krume.png").read_bytes()).decode("ascii")
        answers = {**answers, "site_logo": f"data:image/png;name=krume.png;base64,{logo}"}
    return plone_post_handler(distribution, site, answers)
