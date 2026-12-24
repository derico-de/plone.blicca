"""Invoke tasks for plone.blicca."""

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


@task
def create_site(c, site_id="Plone", instance="instance", demo=False):
    """Create a Plone Blicca site, optionally with the German bakery demo."""
    from shlex import quote
    from tempfile import NamedTemporaryFile

    answers = {
        "site_id": site_id,
        "title": "Bäckerei Krume" if demo else "Plone Blicca",
        "default_language": "de" if demo else "en",
        "portal_timezone": "Europe/Berlin" if demo else "UTC",
        "setup_content": demo,
    }
    with NamedTemporaryFile(mode="w", suffix=".py") as script:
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
