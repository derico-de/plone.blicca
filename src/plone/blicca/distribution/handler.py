from plone.distribution.handler import post_handler as plone_post_handler


def post_handler(distribution, site, answers):
    site.portal_types["Document"].global_allow = False
    return plone_post_handler(distribution, site, answers)
