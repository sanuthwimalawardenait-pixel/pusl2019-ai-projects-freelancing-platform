"""m5paths.py - where the Member 5 files are. The scripts work in two layouts:

  1. Submission package (zip):  Member_5_Submission/01_Database_SQL, 02_Flask_Application, 03_Documentation,
                                04_Screenshots, 05_Automation (this folder)
  2. Group repository:          database/member5/automation (this folder), database/member5/integration,
                                database/member5/test_only, application/member5, docs/member5, screenshots/member5
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

if (HERE.parent / "01_Database_SQL").is_dir():                      # submission package
    ROOT = HERE.parent
    INTEGRATION = ROOT / "01_Database_SQL" / "integration"
    TEST_ONLY = ROOT / "01_Database_SQL" / "test_only_mock"
    APP_DIR = ROOT / "02_Flask_Application" / "Payment_Review_Flask_Module"
    DOCS = ROOT / "03_Documentation"
    SHOTS = ROOT / "04_Screenshots"
    REPO_DATABASE = None
else:                                                               # group repository
    M5 = HERE.parent                                                # database/member5
    REPO = M5.parent.parent
    ROOT = REPO
    INTEGRATION = M5 / "integration"
    TEST_ONLY = M5 / "test_only"
    APP_DIR = REPO / "application" / "member5"
    DOCS = REPO / "docs" / "member5"
    SHOTS = REPO / "screenshots" / "member5"
    REPO_DATABASE = REPO / "database"

EVIDENCE_LOCAL = HERE / "evidence"
EVIDENCE_SHARED = HERE / "evidence_group_db"

# how file locations are written inside the Word reports
if REPO_DATABASE is None:
    LABEL_SHOTS, LABEL_AUTO, LABEL_DEMO, LABEL_SCRIPT = "04_Screenshots/", "05_Automation/", "01_Database_SQL/integration/04_Member_5_Presentation_Demo.sql", "06_Presentation"
else:
    LABEL_SHOTS, LABEL_AUTO, LABEL_DEMO, LABEL_SCRIPT = "screenshots/member5/", "database/member5/automation/", "database/member5/integration/04_Member_5_Presentation_Demo.sql", "docs/member5/presentation"
