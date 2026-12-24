-- Предметная область: компьютерные игры
-- Сущность: Игра
-- Подтипы: одиночная игра (Singleplayer) и многопользовательская игра (Multiplayer)



-- SINGLE TABLE INHERITANCE (STI)


CREATE TABLE games_sti (
    game_id SERIAL PRIMARY KEY,
    title VARCHAR(100),
    release_year INT,
    price DECIMAL(10, 2),
    genre VARCHAR(50),
    game_type VARCHAR(20),
    story_hours INT,
    max_players INT
);

INSERT INTO games_sti
    (title, release_year, price, genre, game_type, story_hours, max_players)
VALUES
    ('Cyberpunk 2077', 2020, 2999.00, 'RPG',
     'singleplayer', 30, NULL),

    ('The Witcher 3', 2015, 1999.00, 'RPG',
     'singleplayer', 50, NULL),

    ('Counter-Strike 2', 2023, 0.00, 'Shooter',
     'multiplayer', NULL, 10),

    ('League of Legends', 2009, 0.00, 'MOBA',
     'multiplayer', NULL, 10);




-- CLASS TABLE INHERITANCE (CTI)
-- Родительская таблица с общими атрибутами

CREATE TABLE games_cti (
    game_id SERIAL PRIMARY KEY,
    title VARCHAR(100),
    release_year INT,
    price DECIMAL(10, 2),
    genre VARCHAR(50),
    game_type VARCHAR(20)
);

-- Подтип: одиночные игры

CREATE TABLE singleplayer_games_cti (
    game_id INT PRIMARY KEY REFERENCES games_cti(game_id),
    story_hours INT
);

-- Подтип: многопользовательские игры

CREATE TABLE multiplayer_games_cti (
    game_id INT PRIMARY KEY REFERENCES games_cti(game_id),
    max_players INT
);


-- Заполнение родительской таблицы

INSERT INTO games_cti
    (title, release_year, price, genre, game_type)
VALUES
    ('Cyberpunk 2077', 2020, 2999.00, 'RPG', 'singleplayer'),
    ('The Witcher 3', 2015, 1999.00, 'RPG', 'singleplayer'),
    ('Counter-Strike 2', 2023, 0.00, 'Shooter', 'multiplayer'),
    ('League of Legends', 2009, 0.00, 'MOBA', 'multiplayer');


-- Заполнение таблицы одиночных игр

INSERT INTO singleplayer_games_cti
    (game_id, story_hours)
VALUES
    (1, 30),
    (2, 50);


-- Заполнение таблицы многопользовательских игр

INSERT INTO multiplayer_games_cti
    (game_id, max_players)
VALUES
    (3, 10),
    (4, 10);

-- CONCRETE TABLE INHERITANCE

-- Отдельная таблица для одиночных игр

CREATE TABLE singleplayer_games_concrete (
    game_id SERIAL PRIMARY KEY,
    title VARCHAR(100),
    release_year INT,
    price DECIMAL(10, 2),
    genre VARCHAR(50),
    story_hours INT
);


-- Отдельная таблица для многопользовательских игр

CREATE TABLE multiplayer_games_concrete (
    game_id SERIAL PRIMARY KEY,
    title VARCHAR(100),
    release_year INT,
    price DECIMAL(10, 2),
    genre VARCHAR(50),
    max_players INT
);


-- Заполнение одиночных игр

INSERT INTO singleplayer_games_concrete
    (title, release_year, price, genre, story_hours)
VALUES
    ('Cyberpunk 2077', 2020, 2999.00, 'RPG', 30),
    ('The Witcher 3', 2015, 1999.00, 'RPG', 50);


-- Заполнение многопользовательских игр

INSERT INTO multiplayer_games_concrete
    (title, release_year, price, genre, max_players)
VALUES
    ('Counter-Strike 2', 2023, 0.00, 'Shooter', 10),
    ('League of Legends', 2009, 0.00, 'MOBA', 10);


-- ENTITY-ATTRIBUTE-VALUE (EAV)

-- Основная таблица игр

CREATE TABLE games_eav (
    game_id SERIAL PRIMARY KEY,
    title VARCHAR(100),
    release_year INT,
    price DECIMAL(10, 2),
    genre VARCHAR(50),
    game_type VARCHAR(20)
);


-- Таблица дополнительных атрибутов

CREATE TABLE game_attributes (
    attribute_id SERIAL PRIMARY KEY,
    game_id INT REFERENCES games_eav(game_id),
    attribute_name VARCHAR(100),
    attribute_value VARCHAR(255)
);


-- Заполнение основной таблицы

INSERT INTO games_eav
    (title, release_year, price, genre, game_type)
VALUES
    ('Cyberpunk 2077', 2020, 2999.00, 'RPG', 'singleplayer'),
    ('The Witcher 3', 2015, 1999.00, 'RPG', 'singleplayer'),
    ('Counter-Strike 2', 2023, 0.00, 'Shooter', 'multiplayer'),
    ('League of Legends', 2009, 0.00, 'MOBA', 'multiplayer');


-- Заполнение дополнительных атрибутов

INSERT INTO game_attributes
    (game_id, attribute_name, attribute_value)
VALUES
    -- Cyberpunk 2077
    (1, 'story_hours', '30'),
    (1, 'open_world', 'yes'),
    (1, 'perspective', 'first_person'),

    -- The Witcher 3
    (2, 'story_hours', '50'),
    (2, 'open_world', 'yes'),
    (2, 'perspective', 'third_person'),

    -- Counter-Strike 2
    (3, 'max_players', '10'),
    (3, 'ranked_mode', 'yes'),
    (3, 'team_size', '5'),

    -- League of Legends
    (4, 'max_players', '10'),
    (4, 'ranked_mode', 'yes'),
    (4, 'team_size', '5');



-- ПРОВЕРКА СОЗДАННЫХ И ЗАПОЛНЕННЫХ ТАБЛИЦ

-- Single Table Inheritance (STI)
SELECT * FROM games_sti;

-- Class Table Inheritance (CTI)
SELECT * FROM games_cti;
SELECT * FROM singleplayer_games_cti;
SELECT * FROM multiplayer_games_cti;

-- Concrete Table Inheritance
SELECT * FROM singleplayer_games_concrete;
SELECT * FROM multiplayer_games_concrete;

-- Entity-Attribute-Value (EAV)
SELECT * FROM games_eav;
SELECT * FROM game_attributes;