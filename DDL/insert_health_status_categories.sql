-- Insert reference data for health status categories
INSERT INTO health_status_categories (health_score, status_name, description) VALUES
(5, 'Excellent', 'Plump, firm, perfect color, no damage, full of stored water'),
(4, 'Good', 'Plump, mostly firm, good color, minimal imperfections'),
(3, 'Fair', 'Slightly soft or pale, minor stress signs, still viable for propagation'),
(2, 'Poor', 'Noticeably stressed, soft spots, color changes, questionable viability'),
(1, 'Critical', 'Severely damaged, very soft, major discoloration, unlikely to succeed');