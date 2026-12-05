-- Test accounts for sample clients.
-- All 10 sample clients get the same TEST password: Test@1234
-- Only rows still holding a placeholder are changed; real registrations are untouched.
UPDATE client
SET password_hash = '$2b$12$5WI3j8gjgoVDgDiCJij5zO80s/r8QKg52FxVMZm7EoYFB4xUTocSK'
WHERE password_hash LIKE 'HASH_PLACEHOLDER_%';
