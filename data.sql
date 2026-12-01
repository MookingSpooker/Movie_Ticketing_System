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

INSERT INTO users (user_id, name, address, email, password_hash, role) VALUES
(1, 'Ruder Wu', '1 Test Street', 'r.wu@example.test', 
'pbkdf2_sha256$600000$ab7a5b034baf714f28ece440bf2c134d$1f695211aecbf001e68d41a4d53463dadd88c6a370315b5c04d714abbc19c176', 'administrator'),
(2, 'Macro Walliani', '2 Test Street', 'macro.walliani@example.test', 
'pbkdf2_sha256$600000$fb129617269e495ffd88b2e3e616b50f$aba0e6b9f0f38a63c5f4b98b25342e35c199476bd7d5916de42c6383758c32fb', 'customer'),
(3, 'Snackacomo Mozzarella', '3 Test Street', 's.mozzarella@example.test',
'pbkdf2_sha256$600000$d9fed2dd76d400a70221c4dcedaae6b3$5815dbb4af586f9baa20b44de196216bc09bf95c54d96efe5594ad392323f5e5', 'customer'),
(4, 'Smellvin Myguya', '4 Test Street', 'e.myguya@example.test',
'pbkdf2_sha256$600000$e25d62ff83150fa16ab14da71b1e8bb1$0b6930667fa073077a649cf008dbf3e656a4041136078168026111597b1cb935', 'customer'),
(5, 'Bob Smith', '5 Test Street', 'bob.smith@example.test',
'pbkdf2_sha256$600000$1d96cb7840785c8f3192e7342dfd198b$90059eb45f4db3a12f2803b7263267dcc9be1fe280dcda0b8f3291eaf645989d', 'customer'),
(6, 'Ian Carter', '6 Test Street', 'ian.carter@example.test',
'pbkdf2_sha256$600000$d68c67ab9ab5915919036434dccfe526$a338bcde7f6665480017f918e2dd5a6e8f3b4865c74b81c972b8ae7f644086fc', 'customer'),
(7, 'Dill Doe', '7 Test Street', 'dill.doe@example.test',
'pbkdf2_sha256$600000$d44b52be9ba5103cec774057f7ab8978$28e68df886117bda7beae08dbe871a685e26a25b6d719e52331370e545d9e3cc', 'customer'),
(8, 'Alice Wonderland', '8 Test Street', 'alice.wonderland@example.test',
'pbkdf2_sha256$600000$ec58c6c1735b420570578c34e10bf00d$039dfe9e59496ee80f57314c6c5701c05355772cc086e85bf6365be5af368de0', 'customer'),
(9, 'John Pork', '9 Test Street', 'john.pork@example.test',
'pbkdf2_sha256$600000$385befb4fa2657e7a9d87dee8a744fae$53a67125f9ff0f5c2ce9745804c3a4d672d993f9c96c97c6b48c2c593f28234c', 'customer');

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

