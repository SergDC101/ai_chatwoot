
CREATE DATABASE IF NOT EXISTS ai_chatwoot_db;
USE ai_chatwoot_db;


CREATE TABLE IF NOT EXISTS chatwoot (
    id INT PRIMARY KEY AUTO_INCREMENT,
    token VARCHAR(255) NOT NULL UNIQUE,
    `name` VARCHAR(100) NOT NULL,
    inbox_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS workstation (
    id INT PRIMARY KEY AUTO_INCREMENT,
    uuid CHAR(36) NOT NULL UNIQUE ,
    ch_name VARCHAR(100) NOT NULL UNIQUE,
    bearer VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS token_relation (
    id INT PRIMARY KEY AUTO_INCREMENT,
    chatwoot_id INT NOT NULL,
    workstation_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (chatwoot_id) REFERENCES chatwoot(id) ON DELETE CASCADE,
    FOREIGN KEY (workstation_id) REFERENCES workstation(id) ON DELETE CASCADE,

    UNIQUE KEY unique_token_source (chatwoot_id, workstation_id)
);

-- Создание таблицы users
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username)
);


INSERT INTO users (username, hashed_password)
VALUES ('admin', '$argon2id$v=19$m=65536,t=3,p=4$ZKz13ntPKeU8B+D8fw8hJA$vaEKOSUcdHJ/Oc7owO9G3oOkMf57jyUYY/1zhiJ5+oo');

