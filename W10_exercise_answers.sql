SELECT * FROM games WHERE genre = 'Puzzle';

SELECT title, rating FROM games WHERE year > 2015 ORDER BY rating DESC;

SELECT genre, COUNT(*) FROM games GROUP BY genre;

SELECT AVG(rating) FROM games WHERE genre = 'Platformer';

UPDATE games SET rating = 9.0 WHERE title = 'Minecraft';

SELECT * FROM games WHERE rating < 8.8;   -- check first
DELETE FROM games WHERE rating < 8.8;
