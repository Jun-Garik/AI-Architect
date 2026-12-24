-- СХЕМА ЗВЕЗДА

CREATE TABLE dim_date (
    date_key        INT PRIMARY KEY,
    full_date       DATE NOT NULL,
    day             INT NOT NULL,
    month           INT NOT NULL,
    month_name      VARCHAR(20),
    quarter         INT NOT NULL,
    year            INT NOT NULL,
    day_of_week     VARCHAR(20)
);

CREATE TABLE dim_game (
    game_key            INT PRIMARY KEY,
    game_name           VARCHAR(150) NOT NULL,
    genre_name          VARCHAR(100),
    developer_name      VARCHAR(150),
    publisher_name      VARCHAR(150),
    release_year        INT,
    age_rating          VARCHAR(20)
);

CREATE TABLE dim_customer (
    customer_key        INT PRIMARY KEY,
    username            VARCHAR(100) NOT NULL,
    age                 INT,
    gender              VARCHAR(20),
    city                VARCHAR(100),
    country             VARCHAR(100),
    registration_date   DATE
);

CREATE TABLE dim_store (
    store_key       INT PRIMARY KEY,
    store_name      VARCHAR(100) NOT NULL,
    store_type      VARCHAR(50),
    company_name    VARCHAR(150),
    country         VARCHAR(100)
);

CREATE TABLE fact_game_sales (
    sale_key            BIGINT PRIMARY KEY,
    date_key            INT NOT NULL REFERENCES dim_date(date_key),
    game_key            INT NOT NULL REFERENCES dim_game(game_key),
    customer_key        INT NOT NULL REFERENCES dim_customer(customer_key),
    store_key           INT NOT NULL REFERENCES dim_store(store_key),

    quantity            INT NOT NULL,
    unit_price          DECIMAL(10, 2) NOT NULL,
    discount_amount     DECIMAL(10, 2) DEFAULT 0,
    total_amount        DECIMAL(12, 2) NOT NULL
);


-- СХЕМА СНЕЖИНКА

-- Нижестоящие измерения

CREATE TABLE sf_genre (
    genre_id        INT PRIMARY KEY,
    genre_name      VARCHAR(100) NOT NULL
);

CREATE TABLE sf_developer (
    developer_id        INT PRIMARY KEY,
    developer_name      VARCHAR(150) NOT NULL,
    country             VARCHAR(100)
);

CREATE TABLE sf_publisher (
    publisher_id        INT PRIMARY KEY,
    publisher_name      VARCHAR(150) NOT NULL,
    country             VARCHAR(100)
);

CREATE TABLE sf_country (
    country_id      INT PRIMARY KEY,
    country_name    VARCHAR(100) NOT NULL
);

CREATE TABLE sf_city (
    city_id         INT PRIMARY KEY,
    city_name       VARCHAR(100) NOT NULL,
    country_id      INT NOT NULL REFERENCES sf_country(country_id)
);

CREATE TABLE sf_company (
    company_id      INT PRIMARY KEY,
    company_name    VARCHAR(150) NOT NULL,
    country         VARCHAR(100)
);


-- Основные измерения

CREATE TABLE sf_date (
    date_id         INT PRIMARY KEY,
    full_date       DATE NOT NULL,
    day             INT NOT NULL,
    month           INT NOT NULL,
    month_name      VARCHAR(20),
    quarter         INT NOT NULL,
    year            INT NOT NULL,
    day_of_week     VARCHAR(20)
);

CREATE TABLE sf_game (
    game_id         INT PRIMARY KEY,
    game_name       VARCHAR(150) NOT NULL,

    genre_id        INT NOT NULL REFERENCES sf_genre(genre_id),
    developer_id    INT NOT NULL REFERENCES sf_developer(developer_id),
    publisher_id    INT NOT NULL REFERENCES sf_publisher(publisher_id),

    release_year    INT,
    age_rating      VARCHAR(20)
);

CREATE TABLE sf_customer (
    customer_id         INT PRIMARY KEY,
    username            VARCHAR(100) NOT NULL,
    age                 INT,
    gender              VARCHAR(20),
    city_id             INT NOT NULL REFERENCES sf_city(city_id),
    registration_date   DATE
);

CREATE TABLE sf_store (
    store_id        INT PRIMARY KEY,
    store_name      VARCHAR(100) NOT NULL,
    store_type      VARCHAR(50),
    company_id      INT NOT NULL REFERENCES sf_company(company_id)
);


-- Таблица фактов

CREATE TABLE sf_fact_game_sales (
    sale_id             BIGINT PRIMARY KEY,

    date_id             INT NOT NULL REFERENCES sf_date(date_id),
    game_id             INT NOT NULL REFERENCES sf_game(game_id),
    customer_id         INT NOT NULL REFERENCES sf_customer(customer_id),
    store_id            INT NOT NULL REFERENCES sf_store(store_id),

    quantity            INT NOT NULL,
    unit_price          DECIMAL(10, 2) NOT NULL,
    discount_amount     DECIMAL(10, 2) DEFAULT 0,
    total_amount        DECIMAL(12, 2) NOT NULL
);