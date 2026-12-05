# Member 2 - makes database/member2/03_test_accounts.sql
# Gives the 10 sample clients a REAL bcrypt hash of one shared TEST password,
# so the sample accounts can be used to test login.
# Generated with Claude (Anthropic) on 5 December 2026 and adapted by Pavindu.
#
# How to run (in a Command Prompt opened inside the folder holding this file):
#   python -m pip install bcrypt
#   python make_test_accounts.py

import os
import bcrypt

TEST_PASSWORD = "Test@1234"   # test-only password, documented in the README

# Hash the test password (bcrypt adds a random salt automatically)
hashed = bcrypt.hashpw(TEST_PASSWORD.encode(), bcrypt.gensalt()).decode()

# Safety check: make sure the hash really matches the password
assert bcrypt.checkpw(TEST_PASSWORD.encode(), hashed.encode())

sql = (
    "-- Test accounts for sample clients.\n"
    "-- All 10 sample clients get the same TEST password: " + TEST_PASSWORD + "\n"
    "-- Only rows still holding a placeholder are changed; real registrations are untouched.\n"
    "UPDATE client\n"
    "SET password_hash = '" + hashed + "'\n"
    "WHERE password_hash LIKE 'HASH_PLACEHOLDER_%';\n"
)

out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "03_test_accounts.sql")
with open(out_path, "w", encoding="utf-8") as f:
    f.write(sql)

print("Done. Created:", out_path)
