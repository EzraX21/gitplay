# gitplay

A Flet desktop app for browsing GitHub, authenticated with GitHub's device flow.

## Requirements

- Python 3.13+
- A GitHub App with **Device Flow** enabled

## Setup

```bash
uv sync
export GITPLAY_GITHUB_CLIENT_ID=Iv23li...
```

The client id can also be set in `src/gitplay/api/settings.py`.

## Run

```bash
python -m gitplay.main
```

## CLI

```bash
gitplay whoami
gitplay repos --visibility private --limit 10
gitplay repo owner/name
gitplay create my-repo --private
gitplay logout
```

## Layout

`src/gitplay/main.py` is the only module at the top of the package; it builds
the page and hands off to the app shell. Everything else lives in a subpackage.

```
src/gitplay/
├── main.py          # entry point: python -m gitplay.main
├── api/             # GitHub client, auth, models
│   ├── auth.py        device flow, token refresh, cancellation
│   ├── cli.py         argparse CLI (the `gitplay` command)
│   ├── client.py      GitPlay client: profile, repos, create
│   ├── entities.py    RepoFilter, UserProfile, RepoSummary
│   ├── errors.py      GitPlayError hierarchy
│   ├── models.py      StoredToken, DeviceCode
│   ├── settings.py    endpoints, client id
│   └── storage.py     keyring persistence
├── app/             # routing and page state
│   └── state.py       AppState, signed-in/signed-out switch
├── pages/           # screens
│   ├── login.py       sign-in button and device-code dialog
│   ├── dashboard.py   profile, stats, recent activity, languages
│   ├── repositories.py  filterable repository list
│   └── repository.py    one repository in detail
└── ui/              # shared presentation
    ├── components.py  cards, pills, rows, language colours
    ├── layout.py      top bar and page shell
    └── theme.py       GitHub Primer palette, light and dark
```

## Tests

```bash
uv run pytest
```

Tests never touch the system keyring: `tests/conftest.py` swaps it for an
in-memory one, so the suite runs the same on a headless CI runner as on a
desktop.

## Lint

```bash
uv run ruff check .
uv run ruff format --check .
```

`pre-commit install` wires the same checks into every commit.
