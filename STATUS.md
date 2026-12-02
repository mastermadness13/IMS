# Phase 0 project status

Assessment date: 2026-11-30

The inventory below is the original Phase 0 snapshot. Phase 1 verification
and subsequent remaining-work status are recorded at the end of this file.

**Phase 0 baseline stabilization (2026-12-01, dirty worktree, read-only):** see [docs/PHASE0_BASELINE.md](docs/PHASE0_BASELINE.md). No code/DB/config changes; no commit.

## Copy selection

The working project is `C:\Users\MD.MASTER\OneDrive\Desktop\Point of Sale`.
It is the active `master` worktree at commit `d3bef60`, and the selected
direction from the conversation is to retain this restructured skeleton.

| Copy | Git state | What is present | Assessment |
|---|---|---|---|
| `Point of Sale` | `master`, `d3bef60`, 126 status entries (105 deleted, 7 modified, 14 untracked) | New Flask skeleton, Arabic HTML prototypes, replacement static assets, plans and acceptance tests | Active working copy, but incomplete and not equivalent to the baseline |
| `%TEMP%\pos-phase5-check` | Detached at `d3bef60`, clean, 118 tracked files | Previous full Flask application, migrations, docs, static/templates, and 7 tracked test modules | Reference baseline only; no changes were copied from it |

Both folders point to the same commit, but their working trees differ
substantially. In the active copy, the tracked backend, migration, documentation,
and test files have been removed or replaced. Its `tests` directory is empty;
the new acceptance files are under `plans/acceptance/tests`. The baseline has
the application tests under `tests/`. The possible Desktop copy
`مجلد جديد` was checked and is absent. No copies were merged.

## Verification

### Baseline worktree

- Installed the baseline `requirements.txt` in a temporary Python 3.12 virtual
  environment. The first package download timed out; retrying with a longer
  timeout completed successfully.
- In the regular installed environment:
  `python -m pytest -q` -> **124 passed, 1 skipped, 27 warnings in 276.62s**.
- In the fresh virtual environment:
  `python -m pytest -q` -> **7 failed, 117 passed, 1 skipped, 27 warnings in
  258.41s**.
- The seven failures are in `tests/test_smoke.py`: six cases of
  `test_bad_money_never_causes_server_error` and
  `test_bad_cart_shape_returns_client_error`. They raise
  `RuntimeError: Working outside of application context` while querying the
  database. No tests were changed in this Phase 0 assessment.
- The one skipped test is the three-station PostgreSQL test; it requires
  `POS_TEST_DATABASE_URL`.
- The warnings are SQLAlchemy `Query.get()` deprecation warnings.

### Active worktree

- `python -m pytest -q` fails during collection with **3 errors**:
  - `plans/acceptance/tests/test_access_pairing.py`: `Employee` cannot be
    imported from the active `app.models`.
  - `plans/acceptance/tests/test_bootstrap.py`: `tests.launcher_helpers` is
    missing.
  - `plans/acceptance/tests/test_goods_audit.py`: `Product` cannot be imported
    from the active `app.models`.
- The active `tests/` directory contains no files. The collection errors are
  not the seven app-context failures from the baseline suite.
- `create_app(TestConfig)` exposes only `/`, `/auth/login`, and Flask static
  routes; `/` returns 200 and `/admin` returns 404. Default `create_app()` is
  rejected because the active `.env` is empty and no `SECRET_KEY` is configured.
- The active `run.py`, `app/models/category.py`, `product.py`, `stock.py`,
  `supplier.py`, `app/templates/base.html`, `database/database.db`, and the
  three sample `.xlsx` files are zero bytes.
- No screenshots were captured: the active copy cannot start with its default
  configuration, and the POS/admin pages requested for screenshots are not
  registered routes in the test-configured app.

## Feature inventory

Status describes the active `Point of Sale` worktree unless the baseline is
explicitly named.

| Feature | Status | Evidence / notes |
|---|---|---|
| App startup and root page | Done and tested, with test config only | Root responds 200 under `TestConfig`; `run.py` is empty and default startup rejects the missing secret |
| Production configuration | Partial | Secret-key validation exists, but the active `.env` is empty; database setup and launcher are incomplete |
| Login and authentication | Missing | Current auth route only redirects; no server-side user flow is wired |
| First-run setup, users, and device pairing | Missing | No setup, users, or pairing routes/services found |
| Product/catalogue backend | Missing | Active product/category model files are empty and no catalogue service exists |
| Exact barcode/SKU lookup and separate search | Missing | No active lookup/search API found |
| Returns with good/damaged conditions | Missing | No active returns service or registered returns route |
| Serial-unit inventory and migration | Missing | No `serial_units` model or migration directory in the active copy |
| Receiving and partial purchase orders | Missing | No receiving service; purchase prototype is not wired to a backend |
| Weighted-average cost and supplier balances | Missing | No active purchasing/accounting services |
| Stocktake and approval | Missing | No stocktake service or active stocktake route |
| POS and administration screens | Prototype only; not integrated or acceptance-tested | Arabic templates and static forks exist, but required operational routes are absent |
| Reports and backup/restore | Missing in active copy | The reference baseline contains reports and backup code; those files are deleted from the active worktree |
| Installer / no-Python deployment | Missing in active copy | No installer/build project is present in the active top-level tree |
| Offline operation and Arabic UI quality | Not verified | Local assets and Arabic prototypes exist; end-to-end rendering and no-English acceptance have not been tested |
| Physical scanner, printers, and 2 GB laptop | Not tested | No hardware walkthrough was performed |
| “A week in the shop” final acceptance | Not run | Required purchase, receiving, sale, return, count, report, and restore scenario remains unverified |

The baseline worktree is substantially more complete than the active skeleton:
its tests verify the existing sales, reports, returns, print queue, and device
agent behavior. That does not make it the selected working copy or prove those
features are present in the active worktree.

## Owner decisions still open

1. Payment methods beyond cash/card, and whether customer credit is used.
2. Whether a cash drawer or customer display is present.
3. Printer, scanner, and laptop models; Windows versions; hardware-label photos.
4. Backup destination(s) and the person responsible for backups.
5. Number of simultaneous cashiers (affects SQLite/PostgreSQL deployment choice).
6. Shop name, phone, address, receipt footer, and logo.
7. Whether installments, quotations, or cash-shift closing are needed now or later.
8. Whether opening stock is entered manually or by a future import.
9. Warranty duration by product type.
10. Retail-only or retail and wholesale price lists.

## Phase 0 boundary (historical)

No application code, tests, database schema, or migration was changed. No
migration was run. The temporary baseline worktree was left clean. The
temporary virtual environment was outside the repository and was removed after
verification.

## Phase 1 — release gates complete

Verified 2026-12-01 on the active `Point of Sale` worktree. The project still
requires Phases 2–7 and final acceptance; this is not a production-ready
release.

| Requirement | Result |
|---|---|
| Secret/session configuration and PIN login throttling | Implemented and covered by the application tests |
| Inactive products rejected for sales, quotes, and lookup | Implemented and covered by regression tests |
| Production bootstrap separated from optional demo data | Implemented; demo seed is explicit |
| Sale API and receipt/A4 accounting values and payment labels | Implemented; browser check confirms stored discount, received amount, payment method, change, and debt |
| Payment overages, negative opening stock, invalid IDs, exact barcode/SKU lookup | Rejected and covered by regression tests |
| TLS key exposure | Replaced the server key, CA, and server certificate; verified the new chain and key pair; removed the exact reported Git ref |

### Phase 1 verification

- `python -m pytest -q`: **128 passed, 1 skipped, 29 warnings in 363.54s**.
  The skipped test requires a PostgreSQL test database; warnings are existing
  SQLAlchemy `Query.get()` deprecations.
- Receipt/invoice regression test: **1 passed**.
- `python -m compileall -q app migrations`, `node --check` for both document
  scripts, and `git diff --check`: passed.
- Browser preview used an isolated in-memory database and a discounted cash
  sale: subtotal 3.500, discount 0.500, total 3.000, received 4.000, change
  1.000, debt 0.000 (all amounts in LYD). Arabic receipt and A4 values and
  labels rendered correctly; no JavaScript page error remained.
- Receipt and invoice screenshots were captured at 1366×768 and 1024×600.
  The screens still clip their content at smaller viewports; responsive
  usability is Phase 4 work and is not accepted here.
- No migration was added. TLS files under `config/certs/` remain ignored and
  were not staged. The old exposed Git ref is absent.

### Remaining security actions and later phases

- Replace any old CA trust installed on shop devices with the new
  `config/certs/ca.crt`; remove the compromised CA from device trust stores.
  OneDrive version history may retain the prior key and must be reviewed in
  OneDrive. The active application currently serves HTTP and does not use
  `config/certs/`.
- Login throttling state is process-local and resets when the server restarts;
  persistent/shared throttling remains a hardening item.
- Phase 2 goods management, Phase 3 access/pairing, Phase 4 POS usability,
  Phase 5 reports/backups, Phase 6 installers, Phase 7 hardware checks, and
  the final “week in the shop” acceptance remain unverified and incomplete.
---

# Desktop delivery repair — 2026-12-01

This section supersedes the Phase 0 inventory above where they disagree; the
original text is kept unchanged for history. The measured, current status lives
in [docs/ROADMAP.md](docs/ROADMAP.md) and the root causes in
[docs/AUDIT_ROOT_CAUSE.md](docs/AUDIT_ROOT_CAUSE.md).

## Verified in this session

- **The working database holds no business records.** `instance/pos.db` is
  454,656 bytes with `alembic_version` at head and **0 rows in every business
  table**. A verified backup was taken before any change:
  `backups/phase0-pos-20261201T140424Z.db` (+ `.json`), `PRAGMA integrity_check`
  = `ok`, SHA-256 recorded.
- **The "served vs. reviewed" divergence is the cause of the failing POS test.**
  The tracked `static/js/pos.js` bound F6 for discount; the untracked
  `app/static/js/pos.js` actually served to browsers bound F2, while `README.md`
  and the test suite specify F6. There is now one asset tree,
  `app/templates/` + `app/static/`, and F6 is canonical with F2 as a silent
  alias.
- **The "login page I never set a password for" is reproducible and fixed.**
  `setup.completed` alone gated first run, so any database inherited from an
  earlier build (the desktop data directory survives reinstall) skipped setup
  and showed a PIN pad for an account that did not exist. Setup is now required
  whenever no active manager credential exists, and `/setup` reopens for
  recovery on the host machine only. Both paths were exercised: a fresh database
  redirects to `/setup`, and an inherited database with `setup.completed = true`
  and no manager also redirects to `/setup`.
- **The application no longer opens a browser.** The launcher starts Waitress
  in-process and shows the POS in its own WebView2 window.
- **The packaged application can serve the LAN.** It bound `127.0.0.1` only; it
  now binds `0.0.0.0:8080`.
- **Migrations no longer run on every start.** `app/bootstrap.py` compares the
  database's `alembic_version` with the migration head and skips the upgrade
  when they match.
- **Tests:** baseline `1 failed, 118 passed, 1 skipped, 12 errors` (errors were
  audit-sandbox temp-directory artifacts). After the repairs: `1 failed, 130
  passed, 1 skipped`; that remaining failure was a test hardcoding the removed
  `static/` path and now passes. A full re-run is pending.

## Still not verified

- The packaged `.exe` does not yet reach application code (Phase 11.7). A
  console diagnostic build is in progress to capture the hidden startup error.
- Windows 7 is **not supported**: Python 3.12 and current WebView2 do not target
  it. Windows 10/11 only.
- No clean machine, no printer/scanner, no second computer: installer
  acceptance, hardware acceptance and two-PC LAN testing remain BLOCKED.

## Static-analysis and client verification — 2026-12-01 (round 2)

### "More than 1,000 problems" is now measured, fixed and gated

The engine behind VS Code's Problems panel (Pyright) reported **729 errors and
27 warnings** on this tree. It now reports **0 errors, 0 warnings, 0
informations** across `app/`, `tests/`, `migrations/` and `tools/`.

Nothing was suppressed to get there: `typeCheckingMode` remains `basic` and every
rule stays at error severity. What actually changed:

- 570 errors were "No parameter named …" on SQLAlchemy models. The models now
  inherit a small typed declarative base that mirrors SQLAlchemy's real
  `**kwargs` constructor.
- `app/blueprints/` was dead scaffolding — never imported, no registered route.
  Deleted.
- The superseded Python/WebView2 launcher (`desktop_launcher.py`), its two build
  scripts and the `pywebview` dependency were removed. The product is
  `Pos.Desktop.exe` + `pos-server.exe`.
- Deprecated `Query.get()` calls in tests were replaced with typed
  `must_get` / `must_first` / `must_scalar` helpers, so a missing fixture row is
  a clear failure instead of an `AttributeError`.
- Unused imports, missing `None` guards, two migration no-ops and a deprecated
  Flask-SQLAlchemy `get_engine()` call were fixed.

### Tests

`131 passed, 1 skipped`. The suite also stopped emitting 36 warnings — 32
SQLAlchemy `Query.get()` deprecations and 4 Flask-SQLAlchemy deprecations are
gone.

### CLIENT mode and reconnection

Verified on a single machine using loopback (a real second PC was not available):

- Client built from `launcher.json` starts **no** local server.
- Its own process tree held established connections to the HOST on port 8080.
- With the HOST down at client start, the window stayed up with zero
  connections; after the HOST started, the client reconnected within the 4 s
  retry interval (4 live connections).

### Still unverified

- Executing the installer (the sandbox refuses to run it), clean-machine
  install, and a real second computer.
- Printer/scanner hardware.
- Windows 7 remains unsupported (Python 3.12, .NET 8 and WebView2 all exclude it).

## Installer-independent acceptance evidence — 2026-12-01 (round 3)

The Inno Setup installer still cannot be executed in this environment (no process
is created even for `/?`, no log, no files), so two of its promises were verified
without it:

**1. No Python is required on the target.** The shipped `pos-server.exe` was
started with `PATH` reduced to `C:\Windows\System32;C:\Windows` and with
`PYTHONHOME` / `PYTHONPATH` unset. It answered `/healthz` 200 in 1.6 s. The
bundle carries its own `python312.dll`; the desktop shell is a self-contained
.NET 8 publish.

**2. A desktop shortcut launches the application.** A real `.lnk` was created on
the Desktop with `WScript.Shell` (target `Pos.Desktop.exe`, working directory set,
application icon) and launched through the shell's `open` verb, which is what
double-clicking does. Result: window titled `نقطة البيع — Point of Sale`, `/healthz`
200 at 19.8 s on a cold data directory, and the server survived closing the
window. The shortcut and test data were removed afterwards.

What this does **not** prove: that Inno Setup creates those shortcuts during a
real installation, that the installer upgrades an existing installation, or that
uninstall preserves `%LOCALAPPDATA%\AlMubarak\POS`. Those still need an ordinary
Windows desktop.

Also still blocked: a real second computer for CLIENT acceptance, and printer /
scanner hardware.
