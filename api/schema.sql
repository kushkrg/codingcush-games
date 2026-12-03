-- CodingCush Games: tables for accounts, cloud saves and leaderboards (MySQL / MariaDB).
-- Run once in phpMyAdmin. Every table starts with games_ so nothing clashes with other tables.
CREATE TABLE IF NOT EXISTS games_users (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(190) NOT NULL UNIQUE,
  pass_hash VARCHAR(255) NOT NULL,
  name VARCHAR(12) NOT NULL DEFAULT 'PILOT',
  created_at INT UNSIGNED NOT NULL,
  username VARCHAR(16) NULL UNIQUE,
  photo TEXT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS games_sessions (
  token_hash CHAR(64) NOT NULL PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  expires_at INT UNSIGNED NOT NULL,
  KEY games_sessions_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS games_saves (
  user_id INT UNSIGNED NOT NULL,
  game VARCHAR(32) NOT NULL,
  data MEDIUMTEXT NOT NULL,
  updated_at INT UNSIGNED NOT NULL,
  PRIMARY KEY (user_id, game)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS games_scores (
  user_id INT UNSIGNED NOT NULL,
  game VARCHAR(32) NOT NULL,
  level TINYINT UNSIGNED NOT NULL,
  name VARCHAR(12) NOT NULL,
  ship VARCHAR(16) NOT NULL DEFAULT '',
  score INT UNSIGNED NOT NULL,
  updated_at INT UNSIGNED NOT NULL,
  PRIMARY KEY (user_id, game, level),
  KEY games_scores_board (game, level, score)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS games_attempts (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  address VARCHAR(45) NOT NULL,
  made_at INT UNSIGNED NOT NULL,
  KEY games_attempts_address (address)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- CodingCush Type Master (api/typemaster.php). The API makes these itself on first use;
-- they are listed here for a database set up by hand.
CREATE TABLE IF NOT EXISTS tm_players (
  user_id INT UNSIGNED NOT NULL PRIMARY KEY,
  rev INT UNSIGNED NOT NULL DEFAULT 0,
  tier TINYINT UNSIGNED NOT NULL DEFAULT 1,
  avatar VARCHAR(80) NOT NULL DEFAULT '',
  display VARCHAR(24) NOT NULL DEFAULT '',
  last_week INT UNSIGNED NOT NULL DEFAULT 0,
  settled_week INT UNSIGNED NOT NULL DEFAULT 0,
  result VARCHAR(8) NOT NULL DEFAULT '',
  result_rank INT UNSIGNED NOT NULL DEFAULT 0,
  result_tier TINYINT UNSIGNED NOT NULL DEFAULT 0,
  xp_at INT UNSIGNED NOT NULL DEFAULT 0,
  xp_day INT UNSIGNED NOT NULL DEFAULT 0,
  xp_day_total INT UNSIGNED NOT NULL DEFAULT 0,
  total_xp INT UNSIGNED NOT NULL DEFAULT 0,
  updated_at INT UNSIGNED NOT NULL DEFAULT 0
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tm_league (
  week INT UNSIGNED NOT NULL,
  user_id INT UNSIGNED NOT NULL,
  tier TINYINT UNSIGNED NOT NULL,
  grp INT UNSIGNED NOT NULL,
  xp INT UNSIGNED NOT NULL DEFAULT 0,
  updated_at INT UNSIGNED NOT NULL,
  PRIMARY KEY (week, user_id),
  KEY tm_league_group (week, tier, grp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
