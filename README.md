# PUSL2019 Freelancing Platform

Group coursework repository for the PUSL2019 AI Projects and Services Freelancing Platform: one shared MySQL database and one combined Flask application.

## Submission

- Report: [docs/report/PUSL2019_Group_Report.pdf](docs/report/PUSL2019_Group_Report.pdf)
- Group presentation video (14 min 58 s, OneDrive): [PUSL2019_Group_Video_FINAL.mp4](https://liveplymouthac-my.sharepoint.com/:f:/r/personal/27109087_students_plymouth_ac_uk/_layouts/15/onedrive.aspx?id=%2Fpersonal%2F27109087%5Fstudents%5Fplymouth%5Fac%5Fuk%2FDocuments%2FPUSL2019%5FGroup%5FVideo%5FFINAL&share=cgp1LoItjduQSY7zFgPMgH0eEgUBpFjGQUuUcWtI2XWFR56N5Q)

## Run it

1. Create the whole database in one step (MySQL 8.0):

   ```bash
   mysql -u root -p < database/full_install.sql
   ```

2. Start the combined application. The steps are in [application/integrated/README.md](application/integrated/README.md).
3. Open http://127.0.0.1:5000

## Where things are

| Folder | Contents |
|---|---|
| [database/](database/) | Each member's SQL, plus [full_install.sql](database/full_install.sql) (all of it in load order; rebuild it with [build_full_install.sh](database/build_full_install.sh)). Setup notes: [README_SHARED_SETUP.md](database/README_SHARED_SETUP.md). |
| [application/](application/) | Each member's Flask module in `memberN/`, and the combined app in [integrated/](application/integrated/). |
| [docs/](docs/) | Technical summaries and design documents, by member. |
| [screenshots/](screenshots/) | Evidence screenshots, by member (Member 2's are in `database/member2/evidence/`). |
| [docs/member6/handover/](docs/member6/handover/) | Remaining work per member, with optional draft fixes. |

| Member | Module | SQL | App path in the combined app |
|---|---|---|---|
| 1 | Freelancer Management | `database/member1/` | `/freelancers/` |
| 2 | Client Management | `database/member2/` | `/clients/` |
| 3 | AI Skills and Services | `database/member3/` | `/skills/` |
| 4 | Projects and Proposals | `database/member4/` | `/projects/` |
| 5 | Payments and Reviews | `database/member5/integration/` | `/payments/` |
| 6 | Administration and Reporting | `database/member6/` | `/admin/` |

## Notes

- Files under `test_only/` are for separate test databases only. Never run them on the shared database.
- Some member scripts delete or change sample data. Read each folder's README before running them on a database other people use.
- Each member's original work stays credited to its author. Integration files (`full_install.sql`, `integration_drafts/`, `application/integrated/`) are by Member 6 and say so in their headers.
- No passwords or keys are stored in the repository. Set the database password in the `DB_PASSWORD` environment variable.
