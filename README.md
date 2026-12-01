# Public pages for my games and apps

Privacy policies, terms of use and support pages, served with GitHub Pages at
**https://bayuajimp.github.io/public-temp/**. Only public text lives here: no game source code, no keys.

| App | Privacy | Terms | Support |
|---|---|---|---|
| Glass Courier | [/glass-courier/privacy/](https://bayuajimp.github.io/public-temp/glass-courier/privacy/) | [/glass-courier/terms/](https://bayuajimp.github.io/public-temp/glass-courier/terms/) | [/glass-courier/support/](https://bayuajimp.github.io/public-temp/glass-courier/support/) |

## Layout

```
site.env                 shared values: DEVELOPER_NAME, CONTACT_EMAIL, SITE_URL, GOVERNING_LAW_COUNTRY
_src/<app>/app.env       per-app values: APP_NAME, TAGLINE, PLATFORMS, EFFECTIVE_DATE
_src/<app>/*.md          privacy.md, terms.md, support.md (the text you edit)
_src/_template/          starting point for the next app
tools/build.py           turns _src/ into the HTML below (needs pandoc)
index.html               home page listing every app (generated)
<app>/                   generated pages: <app>/privacy/, <app>/terms/, <app>/support/
style.css                shared look, light and dark mode, no scripts or tracking
```

## Add the next app

1. `cp -r _src/_template _src/my-new-app` (lowercase, dashes; this becomes the URL).
2. Fill `_src/my-new-app/app.env` and edit the three `.md` files.
3. `python3 tools/build.py` (install pandoc first: `brew install pandoc`).
4. Commit and push. The pages appear at `https://bayuajimp.github.io/public-temp/my-new-app/privacy/` and so on
   within a minute or two.

## Change a policy

Edit the `.md` file under `_src/<app>/`, update `EFFECTIVE_DATE` in its `app.env`, run the build,
commit and push. The build lists any `{{PLACEHOLDER}}` still unfilled; fill those before
submitting a URL to a store.
