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

The repository has **no Member 1 files**: no SQL, no app, no technical summary and no screenshots. The freelancer tables used now come from Member 6's MySQL port of the SQL Server schema Member 1 sent: [`database/integration_drafts/01_member1_mysql_schema_review.sql`](../../../database/integration_drafts/01_member1_mysql_schema_review.sql). Member 1's PHP app uses SQL Server and isn't in the repository.

- [ ] Review the test draft [`database/integration_drafts/04_member1_freelancer_tests.sql`](../../../database/integration_drafts/04_member1_freelancer_tests.sql) (Member 6, 7 Dec, AI-assisted testing support). It covers M1-T1 to M1-T8 on the database side; all 14 checks pass on `full_install.sql` and it rolls everything back. Run it yourself and take your own screenshots. The schema has no email format CHECK (your guide asks for one "where supported"); decide whether to add one.
- [ ] Review that draft. Either approve it, or send your own SQL to replace it in `database/member1/`. Freelancers 11 and 12 were added so Member 3's data loads; keep them or tell Member 6.
- [ ] Add your app to `application/member1/` and point it at the shared MySQL database `ai_freelance_platform` instead of SQL Server. Your pages should cover registration, sign-in, profile, and the average rating from Member 5's `fn_freelancer_average_rating`.
- [ ] The combined app is Flask, so it can't load a PHP app. Either run the PHP app next to it and link to it from the home page, or rebuild the pages in Flask. Agree which with Member 6.
- [ ] Technical summary (15 headings), screenshots and a file list.

## Member 2: Client Management

Your app works in the combined app at `/clients/`. Client sign-in, dashboard, profile and organisation pages all open.

- [ ] Apply [`patches/member2_db_settings_and_links.patch`](patches/member2_db_settings_and_links.patch). It does three things:
  1. It reads `DB_HOST`, `DB_PORT`, `DB_USER` and `DB_NAME` like the other modules. Right now `localhost`, `root` and the database name are fixed in the code.
  2. It builds menu links with `url_for()`, so they work under `/clients/`.
  3. It sends "Post a project" to Member 4's page at `/projects/projects/new` instead of the placeholder `/member4-post-project-page`.
- [ ] After applying it, tell Member 6, so `run.py` can stop rewriting your links.
- [ ] Your screenshots are in `database/member2/evidence/`, while everyone else uses `screenshots/memberN/`. Move them only if the group agrees; otherwise just say where they are.
- [ ] `docs/member2/Member_2_Design_Notes_Review_Draft.md` still says "Review Draft". Finalise it or delete it.

## Member 3: AI Skills and Services

All 12 of your constraint tests are rejected as expected on the combined database, and your report queries run without errors. Your pages work in the combined app at `/skills/`.

- [ ] Nothing broken was found. Remaining items are on the "Everyone" list.

## Member 4: Projects and Proposals

Your app works at `/projects/` (demo user switch, my projects, browse, my assignments). On the shared database, `06_tests.sql` and `07_assignment_guard_test.sql` both give the results you expect.

- [ ] **`06_tests.sql`**: Member 6 applied the test fix on 7 Dec (note at the top of the file). It now suspends freelancer 6 inside a rolled-back transaction and looks the proposal ID up. Please review it.
- [x] **Completed assignments for Member 5's reviews**: your own `07_review_test_data.sql` (assignments 1, 4 and 7) is now in `full_install.sql`, and Member 6's draft was removed. Reviews: 10.
- [ ] Your README's step 3 now describes `07_assignment_guard_test.sql` as "integration data for Member 5's review tests"; that description belongs to `07_review_test_data.sql`. Please fix the wording.
- [ ] `06_tests.sql` keeps the test rows it creates. Run it on a copy, not on the shared database everyone uses.
- [ ] Still yours (see "Everyone"): screenshots from the shared database, your commits, and your part of the presentation.

## Member 5: Payments and Reviews

Your test file was run on the combined database, and every check passes. Review rows went from 4 to 10, because Member 4's `07_review_test_data.sql` adds 3 Completed assignments. Your pages work at `/payments/`.

- [x] Applied by Member 5 on 6 Dec; `run.py` no longer rewrites their links. [`patches/member5_links_and_review_message.patch`](patches/member5_links_and_review_message.patch). It does two things:
  1. It builds links, the fee lookup (`/api/fee`) and the role-switch redirect with `url_for()`, so they work under `/payments/`.
  2. In the review trigger, it gives a missing assignment the clear message "Review rejected: assignment not found".
- [ ] If you apply the SQL part, ask Member 6 to rebuild `full_install.sql` with `database/build_full_install.sh`.
- [ ] Run file 03 on the shared database yourself and take the screenshots again. Your current ones come from your separate test database, which uses a mock copy of Member 4's table.
- [ ] Update sections 11–14 of your technical summary. They still say "local test DB" and "group DB: not run yet".
- [ ] Your GitHub commits. On the Member 5 folders, 21 commits are under Member 6's name and 11 under yours.
- [ ] The 10% fee, the overpayment rule and running file 02 on a fresh install are agreed. Keep the "Demo role" label until the group has a real login.

## Member 6: Administration, reporting and the report

- [x] Fig19–21 taken on 6 Dec: `M6_Fig19_combined_ERD.png`, `M6_Fig20_database_diagram.png`, `M6_Fig21_GitHub_commit_history.png` (the commit page opened logged-out, so the repository is public).
- [ ] Merge `member6-sql-and-fixes` into `main` once the group has reviewed it.
- [ ] Compile the report: all six technical summaries, captions for every figure, the AI declaration, the presentation link, and the public repository link checked from a logged-out browser.
