USE puckpulse;

CREATE TABLE IF NOT EXISTS audit_log (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    actor VARCHAR(80) NOT NULL,
    action VARCHAR(20) NOT NULL,
    entity VARCHAR(64) NOT NULL,
    created_at DATETIME NOT NULL
);
