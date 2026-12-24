# Plone Blicca

`plone.blicca` is a [Plone](https://plone.org) distribution for Blicca
(formerly Classic UI). It adds **Plone Blicca with Blocks** to the site creation screen.
Choose it to create a site with the Aurora editor and nestable pages.
Installing the package does not change existing sites.

## What a new site includes

The distribution uses Plone’s standard content types, layout and Barceloneta
theme. It applies `plone.blicca.auroraeditor:page_node`, which also installs
the editor’s default profile. In the Add menu, **Page** creates a `Page Node`
with Aurora blocks and room for child pages. **Classic Page** (`Document`)
is not globally addable by default. Existing documents remain editable.
To offer Classic Page in the Add menu, enable **Globally addable** for it
under **Site Setup → Content Settings**.

These add-ons are installed on every new Blicca site, without example content:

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

## Development

Run `plonecli test` or `uv run invoke test` for the site creation tests.
Run `uv run invoke lint` to check the code.

The distribution lives in `plone.blicca.distribution` to keep the shared
`plone.blicca` namespace open for the editor.

## Author

Maik Derstappen, [derico.de](https://derico.de), <md@derico.de>

## License

[GNU General Public License, version 2 or later](LICENSE).
