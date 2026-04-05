"""Hardcoded dataset of GitHub-style bug reports with ground truth labels."""

from __future__ import annotations


def _issue(
    issue_id: str,
    title: str,
    body: str,
    severity: str,
    component: str,
    is_reproducible: bool,
    is_duplicate: bool,
    duplicate_of: str | None = None,
) -> dict:
    return {
        "id": issue_id,
        "title": title,
        "body": body,
        "labels": {
            "severity": severity,
            "component": component,
            "is_reproducible": is_reproducible,
            "is_duplicate": is_duplicate,
            "duplicate_of": duplicate_of,
        },
    }


ISSUES: list[dict] = [
    _issue(
        "issue_001",
        "Login button throws 500 on every click (Chrome 124, Firefox 125)",
        "After the 2.3.0 deploy, clicking Log In always returns 500.\n"
        "Steps: open /login, enter valid credentials, click Log In.\n"
        "Expected: redirect to dashboard. Actual: JSON error {\"detail\":\"Internal Server Error\"}.\n"
        "Reproducible on macOS 14.4 and Windows 11, 100%.",
        "critical",
        "auth",
        True,
        False,
    ),
    _issue(
        "issue_002",
        "Session expires immediately after OAuth callback",
        "Users can sign in with Google, but the app logs them out on the next request.\n"
        "Network tab shows Set-Cookie missing SameSite attribute after callback.\n"
        "Observed in production and staging since commit a81fd1.",
        "high",
        "auth",
        True,
        False,
    ),
    _issue(
        "issue_003",
        "SAML SSO fails for users with plus sign in email",
        "Email addresses like alex+ops@company.com fail at assertion mapping.\n"
        "Server log: ValueError: principal not found for NameID.\n"
        "Users without '+' work fine.",
        "high",
        "auth",
        True,
        False,
    ),
    _issue(
        "issue_004",
        "Remember me checkbox ignored on login form",
        "Checking 'Remember me' does not extend session length.\n"
        "Cookie still expires in 30 minutes instead of 14 days.\n"
        "Happens on Safari 17 and Edge 123.",
        "medium",
        "auth",
        True,
        False,
    ),
    _issue(
        "issue_005",
        "Getting an auth error when I try to do the thing",
        "Not sure how to explain it, but I get kicked out sometimes.\n"
        "I think it started after updating the app last week.\n"
        "No reliable steps yet; seems random.",
        "medium",
        "auth",
        False,
        False,
    ),
    _issue(
        "issue_006",
        "Login page footer says 'All right reserved'",
        "Minor copy issue on /login footer text.\n"
        "Should read 'All rights reserved'.\n"
        "No functional impact.",
        "low",
        "auth",
        True,
        False,
    ),
    _issue(
        "issue_007",
        "Password reset flow broken - confirmation link redirects to 404",
        "Reset email arrives, but clicking the link opens /reset/confirm/<token> and returns 404.\n"
        "Sentry trace: KeyError: 'reset_token' in auth/views.py line 211.\n"
        "This blocks all users who forgot passwords.",
        "critical",
        "auth",
        True,
        False,
    ),
    _issue(
        "issue_008",
        "2FA backup code accepted once, then account hard-locks",
        "After using one backup code, next login attempt says 'invalid MFA state'.\n"
        "User cannot proceed even with authenticator app code.\n"
        "Only workaround is admin reset.",
        "high",
        "auth",
        True,
        False,
    ),
    _issue(
        "issue_009",
        "Can't log in after password reset",
        "I reset my password and now any login attempt sends me to a missing page.\n"
        "Looks identical to other reports after clicking reset email link.\n"
        "Browser: Chrome 123 on Ubuntu 22.04.",
        "medium",
        "auth",
        True,
        True,
        "issue_007",
    ),
    _issue(
        "issue_010",
        "Sometimes auth just spins forever",
        "The spinner on sign in keeps spinning and never finishes.\n"
        "Could not capture console logs yet.\n"
        "Might be related to corporate VPN.",
        "medium",
        "auth",
        False,
        False,
    ),
    _issue(
        "issue_011",
        "Sidebar overlaps issue list on iPhone SE",
        "On iPhone SE (iOS 17.3), opening the sidebar covers the first 2 issue cards.\n"
        "CSS appears to ignore safe-area inset.\n"
        "Desktop view is fine.",
        "medium",
        "ui",
        True,
        False,
    ),
    _issue(
        "issue_012",
        "Dark mode toggle flashes white screen for ~2 seconds",
        "When toggling theme in settings, full page flashes white before dark theme applies.\n"
        "Happens on Chrome and Brave.\n"
        "This is painful in low-light use.",
        "high",
        "ui",
        True,
        False,
    ),
    _issue(
        "issue_013",
        "Things look broken after latest update",
        "Some buttons moved and spacing feels off after 2.2.9 update.\n"
        "No screenshots yet and can't isolate which page causes it.\n"
        "Might be cache issue.",
        "medium",
        "ui",
        False,
        False,
    ),
    _issue(
        "issue_014",
        "Admin panel stuck in full-screen modal, cannot close",
        "Opening user permissions modal traps focus and hides close button.\n"
        "Keyboard ESC does nothing and app cannot be used without hard refresh.\n"
        "Affects all admins on 2.3.0.",
        "critical",
        "ui",
        True,
        False,
    ),
    _issue(
        "issue_015",
        "Save button disabled permanently after validation error",
        "Edit Profile: if you submit with invalid phone number, Save stays disabled even after correction.\n"
        "Console: TypeError in formState.ts at line 88.\n"
        "Workaround: reload page and re-enter data.",
        "high",
        "ui",
        True,
        False,
    ),
    _issue(
        "issue_016",
        "Toast notifications stack off-screen on 1366x768",
        "After triggering 4+ notifications quickly, top toasts render outside viewport.\n"
        "Users miss important confirmations.\n"
        "Happens consistently in Firefox 125.",
        "medium",
        "ui",
        True,
        False,
    ),
    _issue(
        "issue_017",
        "Font feels too small maybe?",
        "App text seems tiny on one laptop but normal on another.\n"
        "Could be browser zoom; not sure.\n"
        "No exact page identified.",
        "low",
        "ui",
        False,
        False,
    ),
    _issue(
        "issue_018",
        "Theme switch causes white flash before dark mode",
        "Same behavior as issue where dark mode toggle flashes a bright screen.\n"
        "Noticed after upgrading to 2.3.1.\n"
        "This duplicates earlier visual regression.",
        "high",
        "ui",
        True,
        True,
        "issue_012",
    ),
    _issue(
        "issue_019",
        "App is slow sometimes when opening dashboard",
        "Dashboard occasionally takes 5-10 seconds, but not always.\n"
        "No clear pattern and no network capture yet.\n"
        "Could be front-end rendering.",
        "medium",
        "ui",
        False,
        False,
    ),
    _issue(
        "issue_020",
        "Button color changed? maybe bug",
        "Primary button seems less blue than before on one monitor.\n"
        "Not sure if intended brand change.\n"
        "No functional issue found.",
        "low",
        "ui",
        False,
        False,
    ),
    _issue(
        "issue_021",
        "POST /v1/issues returns 422 when title contains emoji",
        "Creating an issue with title 'Crash 😵 on startup' returns 422.\n"
        "Response: {'detail':'invalid title charset'}.\n"
        "Expected UTF-8 support in API contract.",
        "medium",
        "api",
        True,
        False,
    ),
    _issue(
        "issue_022",
        "Webhook retries ignored; events dropped during outage",
        "During 15-minute downstream outage, outgoing webhook events were not retried.\n"
        "Only first attempt logged, then event marked delivered incorrectly.\n"
        "Data sync is now incomplete for multiple customers.",
        "high",
        "api",
        True,
        False,
    ),
    _issue(
        "issue_023",
        "API error when doing bulk import",
        "Bulk import endpoint fails for me but not for teammate.\n"
        "I do not have exact payload yet.\n"
        "Could be related to file encoding.",
        "medium",
        "api",
        False,
        False,
    ),
    _issue(
        "issue_024",
        "Event delivery says success but receiver never gets payload",
        "Looks like webhook delivery is marked 200 in our logs, but partner endpoint sees nothing.\n"
        "Started around the same outage window discussed in other ticket.\n"
        "Likely duplicate of dropped-retry bug.",
        "high",
        "api",
        True,
        True,
        "issue_022",
    ),
    _issue(
        "issue_025",
        "Public API exposes reset token in response body",
        "GET /v1/auth/reset-status returns raw reset_token for active requests.\n"
        "This is a security issue that could allow account takeover.\n"
        "Confirmed with curl in production.",
        "critical",
        "api",
        True,
        False,
    ),
    _issue(
        "issue_026",
        "Pagination links missing on filtered search endpoint",
        "GET /v1/issues?status=open&assignee=me returns first page but no next cursor.\n"
        "X-Next-Cursor header absent though total_count > page size.\n"
        "Users cannot navigate beyond 50 results.",
        "medium",
        "api",
        True,
        False,
    ),
    _issue(
        "issue_027",
        "Rate limiter blocks internal health checks",
        "After enabling v2 limiter, /health from internal monitor gets 429 after 30 requests.\n"
        "This triggers false outage alerts.\n"
        "Need exemption for trusted internal network.",
        "high",
        "api",
        True,
        False,
    ),
    _issue(
        "issue_028",
        "Sometimes API returns weird status",
        "Client occasionally reports non-JSON response from API.\n"
        "Could not capture the exact status code.\n"
        "Happens infrequently.",
        "medium",
        "api",
        False,
        False,
    ),
    _issue(
        "issue_029",
        "Reset token is visible in reset-status endpoint",
        "I can still see reset tokens in API output for active reset sessions.\n"
        "This appears to be same security gap reported earlier.\n"
        "Endpoint: /v1/auth/reset-status.",
        "medium",
        "api",
        True,
        True,
        "issue_025",
    ),
    _issue(
        "issue_030",
        "API docs mention endpoint that might not exist",
        "Tried calling /v1/legacy/sync from docs and got 404.\n"
        "Not sure if endpoint removed or typo in docs.\n"
        "No impact beyond confusion.",
        "low",
        "api",
        False,
        False,
    ),
    _issue(
        "issue_031",
        "Database connection drops after 10 minutes of inactivity",
        "Idle connections are closed by server, but pool does not recover gracefully.\n"
        "Error: psycopg.OperationalError: server closed the connection unexpectedly.\n"
        "First query after idle window fails.",
        "medium",
        "database",
        True,
        False,
    ),
    _issue(
        "issue_032",
        "Migration 2026_04_01 locks users table for 6+ minutes",
        "Applying migration in production blocks writes and causes signup failures.\n"
        "ALTER TABLE users ADD COLUMN ... runs without concurrent strategy.\n"
        "Needs safer migration plan.",
        "high",
        "database",
        True,
        False,
    ),
    _issue(
        "issue_033",
        "Background cleanup job deleted active projects",
        "Nightly retention job removed rows with updated_at in current week.\n"
        "At least 47 active projects disappeared from dashboard.\n"
        "Potential data loss incident.",
        "critical",
        "database",
        True,
        False,
    ),
    _issue(
        "issue_034",
        "Schema migration freezes signups for several minutes",
        "This looks like the same users-table lock during migration rollout.\n"
        "Signups failed with timeout while migration was running.\n"
        "Likely duplicate of existing migration lock issue.",
        "medium",
        "database",
        True,
        True,
        "issue_032",
    ),
    _issue(
        "issue_035",
        "Read replicas lag by 20+ minutes under normal load",
        "Analytics page shows stale data because replica lag spikes every afternoon.\n"
        "pg_stat_replication reports replay lag above 1200s.\n"
        "This breaks near-real-time reporting expectations.",
        "high",
        "database",
        True,
        False,
    ),
    _issue(
        "issue_036",
        "Query feels slower recently",
        "Some queries seem slower this week, but we don't have exact SQL IDs yet.\n"
        "Could be noisy neighbors in shared infra.\n"
        "Need guidance on what metrics to capture.",
        "low",
        "database",
        False,
        False,
    ),
    _issue(
        "issue_037",
        "Unique constraint error when creating first project",
        "Brand new account fails to create first project with duplicate key on slug ''.\n"
        "Trace: IntegrityError on projects_slug_key.\n"
        "Expected slug generator to fill default value.",
        "medium",
        "database",
        True,
        False,
    ),
    _issue(
        "issue_038",
        "Reporting data stale; replica appears far behind",
        "Metrics dashboard shows old numbers and replication lag around 18 minutes.\n"
        "This matches existing read-replica lag incident.\n"
        "Appears duplicate.",
        "medium",
        "database",
        True,
        True,
        "issue_035",
    ),
    _issue(
        "issue_039",
        "Database maybe unstable after patch",
        "Saw one timeout in logs after patching DB image, then it recovered.\n"
        "Cannot reproduce now.\n"
        "Not sure this is a real issue.",
        "low",
        "database",
        False,
        False,
    ),
    _issue(
        "issue_040",
        "Seed script comments use outdated table name",
        "In db/seed comments, table `user_profile_old` is referenced but renamed months ago.\n"
        "Code works; only comment/docs in SQL file are outdated.\n"
        "No runtime impact.",
        "low",
        "database",
        True,
        False,
    ),
    _issue(
        "issue_041",
        "README installation step 3 says 'instal' instead of 'install'",
        "Typo in root README under Quickstart.\n"
        "Current text: 'pip instal -r requirements.txt'.\n"
        "New users copy/paste this and fail.",
        "high",
        "docs",
        True,
        False,
    ),
    _issue(
        "issue_042",
        "Things don't work after following docs",
        "I followed documentation and something failed near the end.\n"
        "I cannot tell which command caused it now.\n"
        "Will retry later and update.",
        "medium",
        "docs",
        False,
        False,
    ),
    _issue(
        "issue_043",
        "Can't log in after password reset",
        "After reset email flow, login sends me to broken page.\n"
        "Looks same as earlier 404 reset confirmation issue.\n"
        "Reporting in case it helps.",
        "high",
        "docs",
        True,
        True,
        "issue_007",
    ),
    _issue(
        "issue_044",
        "CLI guide references command '--sync-alll'",
        "In docs/cli.md, command flag has extra 'l': --sync-alll.\n"
        "Actual binary returns 'unknown option'.\n"
        "This appears to be a docs typo.",
        "low",
        "docs",
        False,
        False,
    ),
    _issue(
        "issue_045",
        "API reference says rate limit is 600/min, server enforces 60/min",
        "Mismatch between documentation and real behavior.\n"
        "Reproduced with test script: 61st request gets 429.\n"
        "Docs need correction or backend config needs update.",
        "low",
        "docs",
        True,
        False,
    ),
    _issue(
        "issue_046",
        "Getting started guide omits required `APP_ENV` variable",
        "Fresh setup fails with KeyError: APP_ENV in config loader.\n"
        "Guide lists DB_URL and API_KEY but misses APP_ENV.\n"
        "Onboarding blocked for new contributors.",
        "high",
        "docs",
        True,
        False,
    ),
    _issue(
        "issue_047",
        "README typo in install command",
        "Quickstart still shows `pip instal` instead of `pip install`.\n"
        "Looks duplicate of existing typo report.\n"
        "Seen on main branch docs.",
        "medium",
        "docs",
        True,
        True,
        "issue_041",
    ),
    _issue(
        "issue_048",
        "Docs mention legacy config file maybe still needed?",
        "Reference to config.legacy.yaml appears in one paragraph.\n"
        "Not sure if this is stale or optional.\n"
        "Could confuse users but not verified.",
        "low",
        "docs",
        False,
        False,
    ),
    _issue(
        "issue_049",
        "Onboarding fails due to missing APP_ENV variable in setup docs",
        "New engineer followed setup docs and hit KeyError: APP_ENV on app start.\n"
        "Seems same missing-env-var problem already filed.\n"
        "Probably duplicate.",
        "high",
        "docs",
        True,
        True,
        "issue_046",
    ),
    _issue(
        "issue_050",
        "Rate-limit docs still unclear",
        "Not sure whether limit is 60 or 600 per minute; docs pages disagree.\n"
        "I might be reading older version.\n"
        "Flagging for cleanup.",
        "medium",
        "docs",
        False,
        True,
        "issue_045",
    ),
]
