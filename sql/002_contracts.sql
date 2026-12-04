USE puckpulse;

CREATE TABLE IF NOT EXISTS contracts (
    contract_id INT AUTO_INCREMENT PRIMARY KEY,
    player_id VARCHAR(64) NOT NULL,
    starts_on DATE NOT NULL,
    ends_on DATE NOT NULL,
    FOREIGN KEY (player_id) REFERENCES players(player_id),
    UNIQUE (player_id, starts_on, ends_on),
    CHECK (starts_on <= ends_on)
);
