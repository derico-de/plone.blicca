# Plone Blicca

`plone.blicca` is a [Plone](https://plone.org) distribution for Blicca
(formerly Classic UI). It adds **Plone Blicca with Blocks** to the site creation screen.
Choose it to create a site with the Aurora editor and nestable pages.
Installing the package does not change existing sites.

## What a new site includes

Choose **Add → Page** to create a `Page Node`. You can edit it with Aurora
blocks and add child pages directly inside it.

The distribution uses Plone’s standard layout and Barceloneta theme. It
applies `plone.blicca.auroraeditor:page_node`, which also installs the
editor’s default profile.

These add-ons are installed on every new Blicca site, with or without example content:

| Package | Adds |
| --- | --- |
| `collective.blicca.footerblocks` | An editable footer built with blocks |
| `collective.blicca.referencelist` | Lists of hand-picked content |
| `derico.blicca.actionsblock` | Action buttons and links |
| `derico.blicca.listingfilters` | Filters for listings |
| `derico.blicca.metadatablock` | Metadata and metadata section blocks |
| `derico.blicca.promoblock` | A promo block |
| `plone.app.caching` | Plone’s caching control panel |
| `collective.easyform` | A form builder |

## Install

Use Plone 6.2 and Python 3.11 or newer. Until `plone.blicca.auroraeditor`
is available on PyPI, install its `main` branch alongside this package.
The editor checkout must include the Page Node profile.

For a local instance, place the two repositories next to each other:

```sh
git clone https://github.com/derico-de/plone.blicca.auroraeditor.git
git clone https://github.com/derico-de/plone.blicca.git
cd plone.blicca
uv sync --locked --python 3.12
uv run addzopeuser -c var/instance/etc/zope.conf admin '<choose-a-password>'
uv run invoke start
```

Open the Zope root on port 8080, sign in and choose **Plone Blicca with Blocks**.
Alternatively, while the instance is stopped, run `uv run invoke create-site`
to create a site with ID `Plone`. The `plone.distribution` API name is
`blicca`. If you use `ALLOWED_DISTRIBUTIONS`, include `blicca` in the list.

## Try the bakery demo

Choose **Plone Blicca with Blocks**, set the language to **Deutsch** and
check **Create Example Content**. Leave it unchecked for an empty site.
The demo is written in German. It keeps the site title and any logo you
supply; otherwise it uses the Krume logo.

To create the same demo from the command line, stop the instance and use
an unused site ID:

```sh
uv run invoke create-site --site-id Krume --demo
uv run invoke start
```

Open `/Krume` to visit the fictional sourdough bakery. Its 17 published
pages use the same Aurora editor as new pages. Follow **Sauerteig →
Sauerteig pflegen → Auffrischen vor dem Backtag** for a three-level example.
On **Rezepte**, select **Kuchen** and type `Brombeeren` to find the tart.
To add a recipe, create and publish a child **Page** under **Rezepte** with
a lead image, a description and a tag such as `Brot`. The Listing block
reads the child pages and builds the filter options from their tags.

The [photo credits](src/plone/blicca/distribution/distributions/blicca/DEMO-CREDITS.md)
list the sources of the eight bundled photographs. The demo needs no external
image service.

## Development

Run `plonecli test` or `uv run invoke test` for the site creation tests.
Run `uv run invoke lint` to check the code.

The distribution lives in `plone.blicca.distribution` to keep the shared
`plone.blicca` namespace open for the editor. Its optional demo uses the
standard `plone.distribution` import from `distributions/blicca/content/`.

To refresh the demo, edit a dedicated demo site, stop the instance and run
`uv run export-distribution var/instance/etc/zope.conf Krume`. This writes
straight into the distribution. Review the export before committing: keep
the footer and default page, but omit site properties, accounts, local
roles and permissions, workflow history and source-specific URLs and dates.
Keep only the demo sections’ portlet overrides. Run the site creation tests
against the updated export.

## Author

Maik Derstappen, [derico.de](https://derico.de), <md@derico.de>

## License

[GNU General Public License, version 2 or later](LICENSE).
