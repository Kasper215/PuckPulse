USE puckpulse;

CREATE TABLE IF NOT EXISTS player_profiles (
    player_id VARCHAR(64) PRIMARY KEY,
    biography VARCHAR(500) NOT NULL DEFAULT '',
    FOREIGN KEY (player_id) REFERENCES players(player_id) ON DELETE CASCADE
);

CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_match_results AS
SELECT m.match_id, m.date, h.name AS home_team, a.name AS away_team,
       m.home_score, m.away_score, COUNT(mp.player_id) AS participants
FROM matches AS m
JOIN teams AS h ON h.team_id = m.home_team_id
JOIN teams AS a ON a.team_id = m.away_team_id
LEFT JOIN match_participants AS mp ON mp.match_id = m.match_id
GROUP BY m.match_id, m.date, h.name, a.name, m.home_score, m.away_score;

CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_open_equipment_issues AS
SELECT e.issue_id, e.item_id, e.player_id, w.name AS equipment,
       p.full_name AS player_name, e.issue_date
FROM equipment_issues AS e
JOIN warehouse_items AS w ON w.item_id = e.item_id
JOIN players AS p ON p.player_id = e.player_id
WHERE e.returned_at IS NULL;

CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_expiring_contracts AS
SELECT c.contract_id, c.player_id, p.full_name, c.ends_on
FROM contracts AS c
JOIN players AS p ON p.player_id = c.player_id
WHERE c.ends_on BETWEEN CURRENT_DATE AND CURRENT_DATE + INTERVAL 180 DAY;

DROP PROCEDURE IF EXISTS issue_equipment;
DROP PROCEDURE IF EXISTS return_equipment;

DELIMITER $$
CREATE PROCEDURE issue_equipment(
    IN p_item_id INT, IN p_player_id VARCHAR(64), IN p_actor VARCHAR(80)
)
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN
    DECLARE v_quantity INT DEFAULT NULL;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_quantity = NULL;
    -- The caller owns the transaction.
    SELECT quantity INTO v_quantity FROM warehouse_items
    WHERE item_id = p_item_id FOR UPDATE;
    IF v_quantity IS NULL OR v_quantity <= 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'OUT_OF_STOCK';
    END IF;
    INSERT INTO equipment_issues (item_id, player_id, issue_date)
    VALUES (p_item_id, p_player_id, NOW());
    UPDATE warehouse_items SET quantity = quantity - 1
    WHERE item_id = p_item_id;
    INSERT INTO audit_log (actor, action, entity, created_at)
    VALUES (p_actor, 'issue', 'equipment_issues', NOW());
END$$

CREATE PROCEDURE return_equipment(IN p_issue_id INT, IN p_actor VARCHAR(80))
SQL SECURITY INVOKER
MODIFIES SQL DATA
BEGIN
    DECLARE v_item_id INT DEFAULT NULL;
    DECLARE v_returned DATETIME DEFAULT NULL;
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_item_id = NULL;
    SELECT item_id, returned_at INTO v_item_id, v_returned
    FROM equipment_issues WHERE issue_id = p_issue_id FOR UPDATE;
    IF v_item_id IS NULL OR v_returned IS NOT NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'ISSUE_NOT_OPEN';
    END IF;
    UPDATE equipment_issues SET returned_at = NOW()
    WHERE issue_id = p_issue_id;
    UPDATE warehouse_items SET quantity = quantity + 1
    WHERE item_id = v_item_id;
    INSERT INTO audit_log (actor, action, entity, created_at)
    VALUES (p_actor, 'return', 'equipment_issues', NOW());
END$$
DELIMITER ;
