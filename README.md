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
python -m gitplay.login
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

```
src/gitplay/
├── api/           # GitHub client, auth, models
│   ├── auth.py      device flow, token refresh, cancellation
│   ├── client.py    GitPlay client: profile, repos, create
│   ├── entities.py  RepoFilter, UserProfile, RepoSummary
│   ├── errors.py    GitPlayError hierarchy
│   ├── models.py    StoredToken, DeviceCode
│   ├── settings.py  endpoints, client id
│   ├── storage.py   keyring persistence
│   └── main.py      argparse CLI
├── login.py       # sign-in screen and device-code dialog
└── dashboard.py   # post-login UI
```

## Tests

```bash
uv run pytest
```
