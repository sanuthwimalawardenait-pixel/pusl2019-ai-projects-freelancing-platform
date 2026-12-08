# Member 5 Screenshots

Every picture here is a **genuine browser screenshot taken on the shared database** (6 Dec 2026). The database was built from `database/full_install.sql`, then `database/member4/07_review_test_data.sql`, then Member 5's files 01 and 02. The screenshots were taken by `database/member5/automation/take_flask_screenshots.py` and `take_phpmyadmin_screenshots.py`. Nothing is drawn on top of them.

## Flask app (the "Demo role" switch is visible in every picture)

| File | What it shows |
| --- | --- |
| 01_Flask_Dashboard.png | Home page |
| 02_Record_Payment.png | Payment form; the fee for 1,000 (100.00) comes from `fn_calculate_platform_fee` |
| 03_Payment_History.png | Payment history with the Platform fee column |
| 04_Submit_Review.png | Review form |
| 05_Review_List.png | Review list (10 reviews) |
| 06_Rating_Summary.png | Rating page, from `fn_freelancer_average_rating` |

## Database (phpMyAdmin, the same SQL as `03_Member_5_Tests.sql`)

| File | Test |
| --- | --- |
| 07_Payment_Table_Structure.png | Payment table structure |
| 08_Review_Table_Structure.png | Review table structure |
| 09_Foreign_Keys.png | B4: `fk_payment_assignment` and `fk_review_assignment` |
| 10_Payment_Status.png | B1: Completed shows Paid, Active shows Partially Paid, Cancelled shows Unpaid |
| 11_Triggers.png | The 6 Payment/Review triggers |
| 12_Platform_Fee_UDF.png | B2: a fee of 100.00 on 1,000.00 |
| 13_Freelancer_Rating_UDF.png | B3: the function result equals the plain average |
| 13b_Freelancer_Rating_UDF_Unknown.png | B3b: an unknown freelancer gives 0.00 |
| 14_Data_Checks_Zero_Rows.png | A1: no overpaid assignment |
| 14b_Data_Checks_Zero_Rows_Reviews.png | A2: no review on an assignment that is not Completed |
| 15_Sample_Data_Check.png | Final check of file 02: OK, OK, OK |
| 16_Overpayment_Rejected.png | C1 |
| 17_Review_Active_Rejected.png | C2 |
| 17b_Review_Cancelled_Rejected.png | C3 |
| 17c_Review_Unknown_Assignment.png | C4: "Review rejected: assignment not found" |
| 18_Invalid_Rating.png | C6: rating 6 rejected |
| 19_Invalid_Payment_Amount.png | C7: negative amount rejected |
| 20_Row_Counts.png | B5: 26 payments, 10 reviews, 1 refund |
| 21_Payment_Delete_Status_Recalculation.png | D1b: Paid changes to Partially Paid after a delete, then ROLLBACK |
| 23_Presentation_Demo.png | File 04: a partial payment, then the final payment (Paid); both functions; the rating goes from 4.00 to 4.50 after a 5-star review; ROLLBACK |
| 22_Auth_Integration_Note.txt | The role switch is a demo, not a login |

Tests C1–C7 are wrapped in `START TRANSACTION ... ROLLBACK`, and D1b and the demo end with `ROLLBACK`, so nothing is saved. The red mark next to `SET @a = (SELECT ...)` in the editor comes from phpMyAdmin's syntax checker only; the query runs.

`24_GitHub_Commit_History.png`: Chamath's 16 commits on `main` (`git log --author`, filtered to his account), added by Member 6 on 8 Dec because GitHub's page was rate-limited when the screenshot was taken.
