# Remaining work per member (as of 7 Dec 2026)

Prepared by Member 6 (Sanuth) as integration and report lead. Each member's tests were checked on one database built from `database/full_install.sql`, and each module was opened through the combined app (`application/integrated`). Drafted with AI assistance (Claude, Anthropic); Member 6 reviewed the results.

**How the draft fixes work.** The files in [patches/](patches/) are suggestions. **Nothing in your folder has been changed.** If you agree with a patch, read it, apply it, test it, and commit it from your own GitHub account. That way the commit history shows your work.

```bash
git apply docs/member6/handover/patches/<file>.patch
```

Declare any AI help in your technical summary.

Deadline: **10 Dec 2026, 16:00 Sri Lanka time**. Please send Member 6 your final summary and screenshots by **8 Dec**.

## Everyone

- [ ] Run your own tests on the shared database (build it from `database/full_install.sql`), and take your screenshots from that database. Screenshots from a separate test database don't count as evidence.
- [ ] Commit your own files from your own GitHub account. Then take a screenshot of your commit history, filtered to your account.
- [ ] Tell Member 6 exactly which AI tools you used and for what. This goes into the Generative AI Declaration.
- [ ] Prepare your 2–2.5 minute part of the presentation. Your face must be visible.
- [ ] Check that your module opens from the combined app: `python application/integrated/run.py`, then http://127.0.0.1:5000

## Member 1: Freelancer Management

Shenal's SQL is in [`database/member1/`](../../../database/member1/), converted from SQL Server to MySQL by Member 6 and loaded first in `full_install.sql`. On 8 Dec the email format check from Shenal's own MySQL script (`chk_freelancer_email`) was added, with test M1-T6g. His PHP pages were ported to Flask in [`application/member1/`](../../../application/member1/) and open at `/freelancers/` in the combined app. `02_freelancer_tests.sql` passes on the shared database.

- [x] Technical summary: [`docs/member1/Member_1_Technical_Summary.md`](../../member1/Member_1_Technical_Summary.md), drafted by Member 6 from Shenal's files on 8 Dec. Shenal to read and correct it. His AI use (Claude) is recorded in section 15.
- [x] Screenshots from the shared database: [`screenshots/member1/`](../../../screenshots/member1/) (Fig01–Fig15), taken by Member 6 on 8 Dec.
- [ ] Still yours (see "Everyone"): your part of the presentation. You have no commits in the repository, so there is no commit-history screenshot for you.

## Member 2: Client Management

Your app works in the combined app at `/clients/`: sign-in, dashboard, profile, organisation, and "Post a new project", which now opens Member 4's page. On 8 Dec Member 6 made it read the `DB_*` settings and build its links with `url_for()`, and filled sections 10 to 14 of your technical summary from your files, your commits and the test results you sent. Read the summary and correct anything that is wrong.

- [ ] Still yours (see "Everyone"): your part of the presentation.

## Member 3: AI Skills and Services

All 12 of your constraint tests are rejected as expected on the combined database, and your report queries run without errors. Your pages work in the combined app at `/skills/`.

- [ ] Nothing broken was found. Remaining items are on the "Everyone" list.

## Member 4: Projects and Proposals

Your app works at `/projects/` (demo user switch, my projects, browse, my assignments). On the shared database, `06_tests.sql` and `07_assignment_guard_test.sql` both give the results you expect.

- [x] **`06_tests.sql`**: Member 6 applied the test fix on 7 Dec (note at the top of the file). It now suspends freelancer 6 inside a rolled-back transaction and looks the proposal ID up. Re-run on 8 Dec on a fresh install: every statement gives the result the file expects.
- [x] **Completed assignments for Member 5's reviews**: your own `07_review_test_data.sql` (assignments 1, 4 and 7) is now in `full_install.sql`, and Member 6's draft was removed. Reviews: 10.
- [ ] `06_tests.sql` keeps the test rows it creates. Run it on a copy, not on the shared database everyone uses.
- [x] Screenshots and commit history: in `screenshots/member4/`. On 8 Dec Member 6 renamed the second "Fig25" file, which was really the user-selector page, to `Application ss/MainDashboard.png`, as the README already listed it.
- [ ] Still yours (see "Everyone"): your part of the presentation.

## Member 5: Payments and Reviews

Your test file was run on the combined database, and every check passes. Review rows went from 4 to 10, because Member 4's `07_review_test_data.sql` adds 3 Completed assignments. Your pages work at `/payments/`.

- [x] Applied by Member 5 on 6 Dec; `run.py` no longer rewrites their links. [`patches/member5_links_and_review_message.patch`](patches/member5_links_and_review_message.patch). It does two things:
  1. It builds links, the fee lookup (`/api/fee`) and the role-switch redirect with `url_for()`, so they work under `/payments/`.
  2. In the review trigger, it gives a missing assignment the clear message "Review rejected: assignment not found".
- [ ] If you apply the SQL part, ask Member 6 to rebuild `full_install.sql` with `database/build_full_install.sh`.
- [x] File 03 was run on the shared database and the screenshots were retaken (6 Dec).
- [x] Sections 11–14 of the technical summary now describe the shared-database run.
- [x] Your GitHub commits are pushed from your own account (16 commits, 4 and 6 Dec).
- [ ] The 10% fee, the overpayment rule and running file 02 on a fresh install are agreed. Keep the "Demo role" label until the group has a real login.

## Member 6: Administration, reporting and the report

- [x] Fig19–21 taken on 6 Dec: `M6_Fig19_combined_ERD.png`, `M6_Fig20_database_diagram.png`, `M6_Fig21_GitHub_commit_history.png` (the commit page opened logged-out, so the repository is public).
- [ ] Merge `member6-sql-and-fixes` into `main` once the group has reviewed it.
- [ ] Compile the report: all six technical summaries, captions for every figure, the AI declaration, the presentation link, and the public repository link checked from a logged-out browser.
