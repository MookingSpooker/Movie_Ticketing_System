-- Make sure you run this after sql/schema.sql with an empty demo database selected.
-- All accounts, addresses, card numbers, and movies are synthetic.

-- Catalog and accounts
INSERT INTO languages (language_id, name) VALUES
(1, 'English'),
(2, 'Russian'),
(3, 'Mandarin'),
(4, 'Portuguese');

INSERT INTO genres (genre_id, name) VALUES
(1, 'Comedy'),
(2, 'Drama'),
(3, 'Science Fiction'),
(4, 'Action'),
(5, 'Horror');

INSERT INTO movies (movie_id, title, release_date, duration_min, description) VALUES
(1, 'Query (but with funny business)', '2026-09-01', 100, 'A funny movie about creating an SQL project'),
(2, 'Revengers Mid-Game', '2022-05-20', 110, 'The group of heros came back one last time to save the world from doom'),
(3, 'Obsession', '2026-07-10', 95, 'Bear learns the hard way that you get what you wish for...'),
(4, 'Catch Me If You Want', '2021-06-18', 105, 'A dramatic movie about a fraud on the run.' ),
(5, 'Star Peace: The First Jedi', '2025-01-11', 104, 'A science fiction movie about a young Jedi who must make peace in the galaxy from an evil empire.'),
(6, 'Back To The Later', '2024-02-29', 98, 'A science fiction movie about a time traveler who must go back in time to save the later(future).'),
(7, 'That', '2026-10-02', 92, 'A horror movie about a killer clown called that, hidding in the sewers and obducting people.'),
(8, 'Intergalactic', '2020-03-06', 112, 'Human space fleat goes on a journy to find a new home, one members hybernation pod malfunctions and he wakes up early.');

INSERT INTO theaters (theater_id, capacity, supports_3d, enhanced_sound) VALUES
(1, 10, FALSE, FALSE),
(2, 24, TRUE, FALSE),
(3, 30, FALSE, TRUE),
(4, 40, TRUE, TRUE);

INSERT INTO users (user_id, name, address, email, password, role) VALUES
(1, 'Ruder Wu', '1 Test Street', 'r.wu@example.test', 'SystemAdminDemo!', 'administrator'),
(2, 'Macro Walliani', '2 Test Street', 'macro.walliani@example.test', 'SystemCustomerDemo!', 'customer'),
(3, 'Snackacomo Mozzarella', '3 Test Street', 's.mozzarella@example.test','SystemCustomerDemo!', 'customer'),
(4, 'Smellvin Myguya', '4 Test Street', 'e.myguya@example.test','SystemCustomerDemo!', 'customer'),
(5, 'Bob Smith', '5 Test Street', 'bob.smith@example.test','SystemCustomerDemo!', 'customer'),
(6, 'Ian Carter', '6 Test Street', 'ian.carter@example.test','SystemCustomerDemo!', 'customer'),
(7, 'Dill Doe', '7 Test Street', 'dill.doe@example.test','SystemCustomerDemo!', 'customer'),
(8, 'Alice Wonderland', '8 Test Street', 'alice.wonderland@example.test','SystemCustomerDemo!', 'customer'),
(9, 'John Pork', '9 Test Street', 'john.pork@example.test','SystemCustomerDemo!', 'customer');

-- Many-to-many relationships from the ER model.
INSERT INTO movie_genres (movie_id, genre_id) VALUES
(1, 1),
(2, 4),
(3, 5),
(4, 2), (4, 1),
(5, 3), (5, 4),
(6, 3),
(7, 5), (7, 4),
(8, 3), (8, 5);

INSERT INTO movie_languages (movie_id, language_id, is_original) VALUES
(1, 1, TRUE), (1, 2, FALSE), (1, 3, FALSE),
(2, 1, TRUE), (2, 2, FALSE),
(3, 1, TRUE), (3, 4, FALSE),
(4, 2, TRUE), (4, 1, FALSE),
(5, 3, TRUE), (5, 1, FALSE),
(6, 4, TRUE), (6, 1, FALSE),
(7, 3, TRUE), (7, 1, FALSE),
(8, 1, TRUE), (8, 2, FALSE);


-- All screening times are local to Europe
-- 1-8 cover pricing, 9-12 cover discount boundaries,
-- 13-14 are empty, and 15 is the last-ticket fixture
INSERT INTO screenings (screening_id, movie_id, theater_id, language_id, starts_at, tickets_sold) VALUES
(1, 1, 1, 1, '2027-01-11 10:00:00', 10),
(2, 2, 1, 2, '2027-01-11 11:40:00', 2),
(3, 3, 2, 1, '2027-01-11 10:00:00', 3),
(4, 4, 2, 2, '2027-01-11 12:00:00', 2),
(5, 7, 3, 3, '2027-01-11 10:00:00', 4),
(6, 8, 3, 1, '2027-01-11 12:00:00', 2),
(7, 1, 4, 2, '2027-01-11 10:00:00', 3),
(8, 2, 4, 1, '2027-01-11 12:00:00', 5),
(9, 5, 1, 3, '2027-01-11 15:00:00', 1),
(10, 5, 1, 3, '2027-01-12 15:00:00', 2),
(11, 6, 1, 4, '2026-02-28 15:00:00', 1),
(12, 6, 1, 4, '2026-03-01 15:00:00', 2),
(13, 1, 1, 1, '2027-01-13 10:00:00', 0),
(14, 1, 1, 3, '2027-01-13 22:19:00', 0),
(15, 1, 1, 1, '2027-01-15 18:00:00', 9);

-- Method 5 was deactivated after the historical purchase that used it.
INSERT INTO payment_methods (payment_method_id, user_id, payment_type, card_number, billing_address, is_active) VALUES
(1, 2, 'credit_card', '0000000000000001', '2 Test Street', TRUE),
(2, 2, 'debit_card',  '0000000000000002', '2 Test Street', TRUE),
(3, 3, 'debit_card',  '0000000000000003', '3 Test Street', TRUE),
(4, 4, 'credit_card', '0000000000000004', '4 Test Street', TRUE),
(5, 5, 'debit_card',  '0000000000000005', '5 Test Street', FALSE),
(6, 6, 'credit_card', '0000000000000006', '6 Test Street', TRUE),
(7, 7, 'debit_card',  '0000000000000007', '7 Test Street', TRUE),
(8, 8, 'credit_card', '0000000000000008', '8 Test Street', TRUE);

-- The quantities add up to each screening's stored tickets_sold.
-- All prices are in EUR.
INSERT INTO purchases (purchase_id, user_id, screening_id, payment_method_id, ticket_quantity, unit_price, total_amount) VALUES
(1, 2, 1, 1, 6, 15.00, 90.00),
(2, 2, 1, 2, 4, 15.00, 60.00),
(3, 3, 2, 3, 2, 12.00, 24.00),
(4, 4, 3, 4, 3, 20.00, 60.00),
(5, 2, 4, 2, 2, 16.00, 32.00),
(6, 3, 5, 3, 4, 18.00, 72.00),
(7, 6, 6, 6, 2, 14.40, 28.80),
(8, 7, 7, 7, 3, 23.00, 69.00),
(9, 4, 8, 4, 5, 18.40, 92.00),
(10, 6, 9, 6, 1, 15.00, 15.00),
(11, 7, 10, 7, 2, 12.00, 24.00),
(12, 5, 11, 5, 1, 15.00, 15.00),
(13, 7, 12, 7, 2, 12.00, 24.00),
(14, 4, 15, 4, 4, 15.00, 60.00),
(15, 6, 15, 6, 5, 15.00, 75.00);
