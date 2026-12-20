UPDATE users SET role='student' WHERE role='pending';
UPDATE users SET role='suspended' WHERE role='rejected';
