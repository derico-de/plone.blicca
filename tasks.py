"""Invoke tasks for plone.blicca."""

from invoke import Exit
from invoke import task


@task
def install(c):
    """Install project dependencies."""
    c.run("uv sync")


@task
def start(c, instance="instance"):
    """Start a Plone instance."""
    c.run(f"uv run runwsgi var/{instance}/etc/zope.ini")


@task
def debug(c, instance="instance"):
    """Start a Plone instance in debug mode."""
    c.run(f"uv run runwsgi -d var/{instance}/etc/zope.ini")


@task
def shell(c, instance="instance"):
    """Open a Zope debug shell."""
    c.run(f"uv run zconsole debug var/{instance}/etc/zope.conf")


@task
def test(c, verbose=False):
    """Run tests."""
    cmd = "uv run --extra test pytest"
    if verbose:
        cmd += " -v"
    c.run(cmd)


@task
def create_instance(c, name="instance", port=8080):
    """Create a new Zope instance using the zope_instance template."""
    cmd = f"copier copy --trust --defaults --data instance_name={name} --data port={port} "
    cmd += "~/.copier-templates/plone-copier-templates/zope_instance ."
    c.run(cmd)


DEMO_TITLES = {"bakery": "Bäckerei Krume", "university": "Universität Auenstadt"}


@task(
    optional=["demo"],
    help={"demo": "Example content: bakery, which is also used without a value, or university."},
)
def create_site(c, site_id="Plone", instance="instance", demo=None):
    """Create a Plone Blicca site, optionally with a German demo."""
    from shlex import quote
    from tempfile import NamedTemporaryFile

    demo = "bakery" if demo is True else demo
    if demo and demo not in DEMO_TITLES:
        raise Exit(f"Unknown demo {demo!r}, choose one of: {', '.join(DEMO_TITLES)}")
    answers = {
        "site_id": site_id,
        "title": DEMO_TITLES[demo] if demo else "Plone Blicca",
        "default_language": "de" if demo else "en",
        "portal_timezone": "Europe/Berlin" if demo else "UTC",
        "setup_content": bool(demo),
    }
    if demo:
        answers["example_content"] = demo
    with NamedTemporaryFile(mode="w", suffix=".py") as script:
        script.write("import logging\n")
        script.write("logging.basicConfig()\n")
        script.write("logging.getLogger('plone.blicca').setLevel(logging.INFO)\n")
        script.write("from plone.distribution.api import site\n")
        script.write(f"site.create(app, 'blicca', {answers!r})\n")
        script.flush()
        config = quote(f"var/{instance}/etc/zope.conf")
        c.run(f"uv run zconsole run {config} {quote(script.name)}")
    print(f"Created site: {site_id}")


@task
def format(c):
    """Format code with ruff."""
    c.run("uv run ruff format .")
    c.run("uv run ruff check --fix .")


@task
def lint(c):
    """Run linting checks."""
    c.run("uv run ruff check .")
