<div align="center">

# 🔌 template-api

**An API that documents, measures and migrates itself.**
FastAPI · Halora · PostgreSQL · 59 MB of memory at rest

[![Ship](https://github.com/mateuseap/template-api/actions/workflows/ship.yml/badge.svg)](https://github.com/mateuseap/template-api/actions/workflows/ship.yml)
![license](https://badgen.net/badge/license/MIT/6b6657)

<img src="template/start.webp" width="760" alt="The first page of a new API, dark on a computer and light on a phone: its name, each route with what it does, and how to call it from a terminal" />

</div>

---

## Why a template?

The first day of a project goes to things that have nothing to do with it: a Dockerfile, a workflow, a certificate, a place for the password of the database. By the time there is an address, the idea is cold.

This is an API with that day already done. Fill one form in [Core](https://core.lab.mateuseap.com/new), press Create on GitHub, and the new repository names itself, builds, and opens at its own address with HTTPS, database, metrics and a copy every night.

## The first page

A browser that opens the address finds a page, not a line of JSON: what the API is, every route it answers, read from the code, and how to call it. Each route opens at its place in `/docs`, where it can be tried. Programs that open the same address still get JSON.

It is built on [Halora](https://designsystem.lab.mateuseap.com), the design system behind the other sites of the house, and its colour is a number, `hue` in `project.json`, born from the name of the project. Halora comes from its own address, in a fixed version and with a checksum: a file that changed would not be used. With it out of reach, the page still says everything, without the looks.

## What is guaranteed

- The image starts against a real PostgreSQL, with its migrations, before it is published.
- What is wrong is refused with a sentence and the field it is about.
- Metrics are counted by route, never by address.
- The container runs without root, without capabilities and with a read-only disk, in the tests and on the server.
- Every action of the build is pinned to a commit, and one pull request a month brings the updates.

## How a project is born from it

1. GitHub copies this repository, and the first push starts [Ship](.github/workflows/ship.yml).
2. The job `setup` runs [`template/setup.mjs`](template/setup.mjs): name, title, colour and README become the project's own, and the folder `template/` disappears.
3. The image is tested and published. The [app chart](https://github.com/mateuseap/homelab/tree/main/charts/app) in homelab does the rest.

Without Core it is still an ordinary template: press **Use this template** and the first three steps happen the same way.

## Quick start

```bash
uv sync
docker compose up -d && cp .env.example .env    # the database. Without it, everything stays in memory
uv run --env-file .env uvicorn app.main:app --reload --port 8080    # http://localhost:8080/docs
uv run pytest    # the API from outside
```

## Where things are

| File | What it is |
|--|--|
| `app/items.py` | An example of a resource. Copy it, then delete it |
| `app/migrations/` | One SQL file for each change. Each runs once, at the start |
| `app/main.py` | Routes, health and what happens when something is refused |
| `app/db.py` | The connections, and the one function that runs SQL |
| `app/page.html` | The first page. It lists the routes by itself |
| `app/brand.css` | Its colours, on top of Halora |
| `project.json` | Name, sentence and hue. The title, the icon and every colour come from here |

## Architecture

One container on port 8080, without root and with a read-only disk. Everything around it (address, certificate, database, backup) is declared in [homelab](https://github.com/mateuseap/homelab), not here.

```mermaid
flowchart LR
  client([Client]) -->|HTTPS| traefik[Traefik]
  traefik --> api[uvicorn, port 8080]
  api -->|SQL| db[(PostgreSQL)]
  prom[Prometheus] -->|/metrics| api
  db -->|every night| copy[(Backup)]
```

## Configuration

| Variable | What it is | Who sets it |
|--|--|--|
| `DATABASE_URL` | Where the database is. Empty means memory | The server at home, when the project has a database |
| `PUBLIC_URL` | The main address, with `https://` | The server at home |

## From a push to the address

1. A push to `main` starts [Ship](.github/workflows/ship.yml). The tests run inside the build, so an image that fails them never exists.
2. The image starts the way the server starts it (no root, read-only disk, a real database) and has to answer.
3. It goes to `ghcr.io`. The server at home notices the new image within minutes and changes it without a gap.

To go back, revert the commit and push.

When a package or the base has a known vulnerability, Core shows it and offers the repair: [Fix vulnerabilities](.github/workflows/fix.yml) updates what has a fix, tests it and builds the image again.

## Stack

|  |  |
|--|--|
| **API** | FastAPI on Python 3.14, documented at `/docs` |
| **First page** | [Halora](https://designsystem.lab.mateuseap.com) 0.4, from its own address, with a checksum |
| **Database** | PostgreSQL 16 through psycopg 3, with plain SQL and numbered migrations |
| **Metrics** | `prometheus-client`, on `/metrics` |
| **Tests** | pytest, in memory and against a real database |
| **Style** | Ruff |

## The other templates

[template-site](https://github.com/mateuseap/template-site) · [template-app](https://github.com/mateuseap/template-app)

## License

[MIT](LICENSE)
