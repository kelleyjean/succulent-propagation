-- Insert reference data for leaf size categories
INSERT INTO leaf_size_categories (size_category, min_length_cm, max_length_cm, description) VALUES
('Small', 0.5, 2.0, 'Small leaves, minimal stored energy'),
('Medium', 2.1, 3.5, 'Standard size, good propagation potential'),
('Large', 3.6, 5.0, 'Large leaves, high stored energy'),
('Extra Large', 5.1, NULL, 'Very large leaves, maximum stored energy');