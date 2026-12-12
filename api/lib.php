<?php
/**
 * Shared pieces of the CodingCush Games API: configuration, the database,
 * sign-in sessions and small helpers. Included by index.php and oauth.php.
 */
declare(strict_types=1);

const SESSION_DAYS = 90;
const MAX_SAVE_BYTES = 60000;
const MAX_ATTEMPTS = 8;          // failed sign-ins allowed per address per 15 minutes
const GAMES = [
    // game id => highest level, the largest score each level can plausibly give (about
    // four times what a clean run earns), and the shortest time a scoring run can take.
    'vyomastra' => [
        'levels' => 19,
        'max_scores' => [1 => 40000, 2 => 50000, 3 => 100000, 4 => 90000, 5 => 130000, 6 => 110000, 7 => 150000, 8 => 200000,
                         9 => 220000, 10 => 230000, 11 => 230000, 12 => 260000, 13 => 260000, 14 => 300000,
                         15 => 300000, 16 => 300000, 17 => 300000, 18 => 300000, 19 => 320000],
        'min_seconds' => 30,
    ],
    // Devbhoomi Drive keeps a travel log in games_saves (time driven, places reached). It has
    // no score board yet; the one "level" is the whole climb, should one be added: the score
    // would be 36000 minus the seconds taken, and 34 km cannot be driven in under 10 minutes.
    'devbhoomi' => [
        'levels' => 1,
        'max_scores' => [1 => 35400],
        'min_seconds' => 600,
    ],
    // CodingCush Type Master keeps its progress in games_saves and its weekly league in the
    // tm_ tables (api/typemaster.php). It posts no scores to games_scores.
    'typemaster' => [
        'levels' => 1,
        'max_scores' => [1 => 0],
        'min_seconds' => 30,
    ],
];
const RUN_HOURS = 6;             // a run token is good for this long
const FACEBOOK_PUBLIC = false;  // switch on once Meta has published the Facebook app (see README)
const BACKUP_KEEP = 14;          // daily database copies kept
// Counters kept per day. 'login' is counted by the server itself (detail: google, facebook,
// email, plus _new for a new account); the rest are sent by the game and the website.
const EVENT_NAMES = ['session', 'signin', 'login', 'level_start', 'level_complete', 'level_fail', 'continue_used', 'install', 'page_view', 'play_click', 'download'];
const EVENT_GAMES = ['hub'];     // besides the games in GAMES: counters for the website itself
const MAX_EVENT_ROWS_PER_DAY = 2000;
const MAX_ERROR_ROWS_PER_DAY = 200;

/** Optional settings from config.php (see config.sample.php); empty when the file is absent. */
function site_config(): array
{
    static $config = null;
    if ($config === null) {
        $file = __DIR__ . '/config.php';
        $config = is_file($file) ? (array) require $file : [];
    }
    return $config;
}

/** Private folder for the SQLite file: outside the web folder when the server allows it. */
function data_folder(): string
{
    // The real site (in .../public_html/games) keeps its data in games-data. Any other copy,
    // such as the staging site in games-staging, gets a folder of its own (games-staging-data),
    // so testing can never touch real players' accounts.
    $site = basename(dirname(__DIR__));
    $folder = dirname(__DIR__, 3) . '/' . ($site === 'games' ? 'games' : $site) . '-data';
    if (!is_dir($folder) && !@mkdir($folder, 0700, true)) {
        $folder = __DIR__ . '/data';
        if (!is_dir($folder)) {
            mkdir($folder, 0700, true);
        }
        if (!is_file($folder . '/.htaccess')) {
            file_put_contents($folder . '/.htaccess', "Require all denied\n");
        }
    }
    // Belt and braces: wherever the folder ended up, the web server must never hand it out.
    if (!is_file($folder . '/.htaccess')) {
        @file_put_contents($folder . '/.htaccess', "Require all denied\n");
    }
    return $folder;
}

// Sign in with Apple (the iPhone and iPad apps). The app's identity token is checked against
// Apple's public keys: no secret is needed for that. Audiences are the apps' bundle ids.
const APPLE_ISSUER = 'https://appleid.apple.com';
const APPLE_AUDIENCES = ['com.codingcush.vyomastra'];
const APPLE_KEYS_URL = 'https://appleid.apple.com/auth/keys';

/** Base64url to bytes ('' for bad input). */
function b64url_decode(string $text): string
{
    $bytes = base64_decode(strtr($text, '-_', '+/') . str_repeat('=', (4 - strlen($text) % 4) % 4), true);
    return $bytes === false ? '' : $bytes;
}

/** A PEM public key from an RSA JWK's modulus and exponent (both base64url). */
function rsa_jwk_to_pem(string $n, string $e): string
{
    $mod = b64url_decode($n);
    $exp = b64url_decode($e);
    if ($mod === '' || $exp === '') {
        return '';
    }
    $len = static function (int $size): string {
        if ($size < 0x80) {
            return chr($size);
        }
        $bytes = ltrim(pack('N', $size), "\0");
        return chr(0x80 | strlen($bytes)) . $bytes;
    };
    $int = static function (string $raw) use ($len): string {
        if (ord($raw[0]) > 0x7f) {
            $raw = "\0" . $raw;   // keep the number positive
        }
        return "\x02" . $len(strlen($raw)) . $raw;
    };
    $rsa = $int($mod) . $int($exp);
    $rsa = "\x30" . $len(strlen($rsa)) . $rsa;
    $bits = "\x03" . $len(strlen($rsa) + 1) . "\0" . $rsa;
    $algo = "\x30\x0d\x06\x09\x2a\x86\x48\x86\xf7\x0d\x01\x01\x01\x05\x00";   // rsaEncryption, NULL
    $der = "\x30" . $len(strlen($algo . $bits)) . $algo . $bits;
    return "-----BEGIN PUBLIC KEY-----\n" . chunk_split(base64_encode($der), 64, "\n") . "-----END PUBLIC KEY-----\n";
}

/** Apple's signing keys (kid => PEM), kept for a day; fetched again at once for an unknown kid. */
function apple_keys(bool $fresh = false): array
{
    $cache = data_folder() . '/apple_keys.json';
    $url = (string) (site_config()['apple']['keys_url'] ?? APPLE_KEYS_URL);
    if (!$fresh && is_file($cache) && filemtime($cache) > now() - 86400) {
        $keys = json_decode((string) file_get_contents($cache), true);
        if (is_array($keys) && $keys !== []) {
            return $keys;
        }
    }
    $curl = curl_init($url);
    curl_setopt_array($curl, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 12, CURLOPT_FOLLOWLOCATION => false]);
    $raw = curl_exec($curl);
    curl_close($curl);
    $set = is_string($raw) ? json_decode($raw, true) : null;
    $keys = [];
    foreach ((array) ($set['keys'] ?? []) as $key) {
        if (is_array($key) && ($key['kty'] ?? '') === 'RSA' && isset($key['kid'], $key['n'], $key['e'])) {
            $pem = rsa_jwk_to_pem((string) $key['n'], (string) $key['e']);
            if ($pem !== '') {
                $keys[(string) $key['kid']] = $pem;
            }
        }
    }
    if ($keys !== []) {
        @file_put_contents($cache, json_encode($keys));
    }
    return $keys;
}

/**
 * The claims of an Apple identity token, or null when it is not a real, current token made by
 * Apple for one of our apps (signature RS256 with Apple's key, issuer, audience, expiry).
 */
function apple_token_claims(string $token): ?array
{
    $parts = explode('.', $token);
    if (count($parts) !== 3 || strlen($token) > 4096) {
        return null;
    }
    $head = json_decode(b64url_decode($parts[0]), true);
    $claims = json_decode(b64url_decode($parts[1]), true);
    $signature = b64url_decode($parts[2]);
    if (!is_array($head) || !is_array($claims) || $signature === '' || ($head['alg'] ?? '') !== 'RS256') {
        return null;
    }
    $kid = (string) ($head['kid'] ?? '');
    $keys = apple_keys();
    if (!isset($keys[$kid])) {
        $keys = apple_keys(true);
    }
    if (!isset($keys[$kid]) || openssl_verify($parts[0] . '.' . $parts[1], $signature, $keys[$kid], OPENSSL_ALGO_SHA256) !== 1) {
        return null;
    }
    $audiences = (array) (site_config()['apple']['audiences'] ?? APPLE_AUDIENCES);
    if (($claims['iss'] ?? '') !== APPLE_ISSUER || !in_array((string) ($claims['aud'] ?? ''), $audiences, true)
        || (int) ($claims['exp'] ?? 0) <= now()) {
        return null;
    }
    return $claims;
}

/** Sign-in providers that have keys in config.php: ['google' => ['id' => ..., 'secret' => ...], ...]. */
function social_providers(): array
{
    $found = [];
    foreach (['google', 'facebook'] as $name) {
        $keys = site_config()[$name] ?? null;
        if (is_array($keys) && !empty($keys['id']) && !empty($keys['secret'])) {
            $found[$name] = $keys;
        }
    }
    return $found;
}

/**
 * Opens the database. With no config.php the API keeps everything in one SQLite file
 * that needs no password: outside the web folder when the server allows it, otherwise
 * in api/data/, which is closed to the web. A config.php (see config.sample.php)
 * switches to MySQL.
 */
function open_database(): PDO
{
    $options = [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
        PDO::ATTR_EMULATE_PREPARES => false,
    ];
    $config = site_config();
    if (isset($config['dsn'])) {
        $db = new PDO($config['dsn'], $config['user'] ?? null, $config['password'] ?? null, $options);
        add_usernames($db);
        add_photos($db);
        add_later_tables($db);
        settings($db, true);
        return $db;
    }
    $folder = data_folder();
    $db = new PDO('sqlite:' . $folder . '/games.sqlite', null, null, $options);
    $db->exec('PRAGMA journal_mode = WAL');
    $db->exec('PRAGMA busy_timeout = 4000');
    $db->exec('CREATE TABLE IF NOT EXISTS games_users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE, pass_hash TEXT NOT NULL, name TEXT NOT NULL DEFAULT \'PILOT\', created_at INTEGER NOT NULL)');
    $db->exec('CREATE TABLE IF NOT EXISTS games_sessions (token_hash TEXT NOT NULL PRIMARY KEY, user_id INTEGER NOT NULL, expires_at INTEGER NOT NULL)');
    $db->exec('CREATE TABLE IF NOT EXISTS games_saves (user_id INTEGER NOT NULL, game TEXT NOT NULL, data TEXT NOT NULL, updated_at INTEGER NOT NULL, PRIMARY KEY (user_id, game))');
    $db->exec('CREATE TABLE IF NOT EXISTS games_scores (user_id INTEGER NOT NULL, game TEXT NOT NULL, level INTEGER NOT NULL, name TEXT NOT NULL, ship TEXT NOT NULL DEFAULT \'\', score INTEGER NOT NULL, updated_at INTEGER NOT NULL, PRIMARY KEY (user_id, game, level))');
    $db->exec('CREATE INDEX IF NOT EXISTS games_scores_board ON games_scores (game, level, score)');
    $db->exec('CREATE TABLE IF NOT EXISTS games_attempts (id INTEGER PRIMARY KEY AUTOINCREMENT, address TEXT NOT NULL, made_at INTEGER NOT NULL)');
    add_usernames($db);
    add_photos($db);
    add_later_tables($db);
    settings($db, true);
    maybe_backup($db, $folder);
    return $db;
}

/**
 * Tables and columns added after launch. Written so the same statements work on
 * SQLite and MySQL, and so running them again does nothing.
 */
function add_later_tables(PDO $db): void
{
    $db->exec('CREATE TABLE IF NOT EXISTS games_runs (token_hash CHAR(64) NOT NULL PRIMARY KEY, user_id INTEGER NOT NULL, game VARCHAR(32) NOT NULL, level INTEGER NOT NULL, started_at INTEGER NOT NULL)');
    $db->exec('CREATE TABLE IF NOT EXISTS games_events (day CHAR(10) NOT NULL, game VARCHAR(32) NOT NULL, name VARCHAR(32) NOT NULL, level INTEGER NOT NULL, detail VARCHAR(16) NOT NULL, total INTEGER NOT NULL, PRIMARY KEY (day, game, name, level, detail))');
    $db->exec('CREATE TABLE IF NOT EXISTS games_errors (day CHAR(10) NOT NULL, hash CHAR(40) NOT NULL, message TEXT NOT NULL, place VARCHAR(160) NOT NULL, version VARCHAR(16) NOT NULL, total INTEGER NOT NULL, last_at INTEGER NOT NULL, PRIMARY KEY (day, hash))');
    $db->exec('CREATE TABLE IF NOT EXISTS games_settings (name VARCHAR(64) NOT NULL PRIMARY KEY, value TEXT NOT NULL, updated_at INTEGER NOT NULL)');
    // One wallet per player for every CodingCush game (coins and diamonds), and every change to it.
    wallet_tables($db);
    // Sign-ins that finish in a browser for the Android, Windows and Mac apps: the app polls for its token.
    $db->exec('CREATE TABLE IF NOT EXISTS games_pairs (pair_hash CHAR(64) NOT NULL PRIMARY KEY, token CHAR(64) NOT NULL, email VARCHAR(190) NOT NULL, expires_at INTEGER NOT NULL)');
    foreach (['banned INTEGER NOT NULL DEFAULT 0', "signup_via VARCHAR(16) NOT NULL DEFAULT ''", 'last_seen INTEGER NOT NULL DEFAULT 0', "social_name VARCHAR(80) NOT NULL DEFAULT ''", 'social_photo TEXT'] as $column) {
        $name = strtok($column, ' ');
        try {
            $db->query("SELECT $name FROM games_users LIMIT 1");
        } catch (PDOException $missing) {
            $db->exec("ALTER TABLE games_users ADD COLUMN $column");
        }
    }
}

/**
 * Settings changed from the CodingCush admin panel (Admin > Games), stored as JSON by name.
 * Read once per request. Missing or unreadable values fall back to the defaults below.
 */
const SETTING_DEFAULTS = [
    'site' => ['notice' => '', 'notice_link' => '', 'notice_tone' => 'info', 'maintenance' => false, 'maintenance_message' => '', 'signups_open' => true, 'extra_admins' => []],
    'game.vyomastra' => ['status' => 'live', 'notice' => '', 'coin_boost' => 1.0, 'boost_until' => 0, 'continue_cost' => 2, 'continue_lives' => 3, 'scores_open' => true],
];

function settings(?PDO $db = null, bool $fresh = false): array
{
    static $cache = null;
    if ($cache !== null && !$fresh) {
        return $cache;
    }
    $cache = SETTING_DEFAULTS;
    if ($db === null) {
        return $cache;
    }
    try {
        foreach ($db->query('SELECT name, value FROM games_settings')->fetchAll() as $row) {
            $value = json_decode((string) $row['value'], true);
            if (is_array($value) && isset(SETTING_DEFAULTS[$row['name']])) {
                $cache[$row['name']] = array_merge(SETTING_DEFAULTS[$row['name']], $value);
            }
        }
    } catch (PDOException $missing) {
        // Table not there yet: defaults.
    }
    return $cache;
}

/** One game's live settings, with an expired coin boost switched back to 1. */
function game_settings(string $game): array
{
    $all = settings();
    $mine = $all['game.' . $game] ?? SETTING_DEFAULTS['game.vyomastra'];
    if ((int) $mine['boost_until'] > 0 && (int) $mine['boost_until'] < now()) {
        $mine['coin_boost'] = 1.0;
    }
    return $mine;
}

/** Marks a player as seen now; at most one write an hour per player. */
function note_seen(PDO $db, int $userId): void
{
    $db->prepare('UPDATE games_users SET last_seen = ? WHERE id = ? AND last_seen < ?')->execute([now(), $userId, now() - 3600]);
}

/**
 * Once a day, the first request copies the whole database into backups/ next to it
 * and throws away copies older than BACKUP_KEEP days. SQLite only: a MySQL database
 * is backed up by the host.
 */
function maybe_backup(PDO $db, string $folder): void
{
    $backups = $folder . '/backups';
    $marker = $backups . '/last-backup.txt';
    if (is_file($marker) && now() - (int) filemtime($marker) < 86400) {
        return;
    }
    if (!is_dir($backups) && !@mkdir($backups, 0700, true)) {
        return;
    }
    if (!is_file($backups . '/.htaccess')) {
        @file_put_contents($backups . '/.htaccess', "Require all denied\n");
    }
    @touch($marker);   // first, so two requests at the same moment do not both copy
    $target = $backups . '/games-' . gmdate('Y-m-d') . '.sqlite';
    if (!is_file($target)) {
        try {
            $db->exec('VACUUM INTO ' . $db->quote($target));   // a clean, consistent copy
        } catch (PDOException $old) {
            @copy($folder . '/games.sqlite', $target);          // very old SQLite: plain copy
        }
    }
    $copies = glob($backups . '/games-*.sqlite') ?: [];
    sort($copies);
    foreach (array_slice($copies, 0, max(count($copies) - BACKUP_KEEP, 0)) as $stale) {
        @unlink($stale);
    }
}

const BOARD_CACHE_SECONDS = 30;

/** Where finished leaderboard answers are kept for a few seconds, so a busy board is not rebuilt for every visitor. */
function board_cache_file(string $game, int $level, int $limit, bool $photos): string
{
    $folder = data_folder() . '/cache';
    if (!is_dir($folder)) {
        @mkdir($folder, 0700, true);
        @file_put_contents($folder . '/.htaccess', "Require all denied\n");
    }
    return sprintf('%s/board-%s-%d-%d-%d.json', $folder, $game, $level, $limit, $photos ? 1 : 0);
}

/** Throws away kept leaderboard answers for a game (one level, or every level with 0) after a score changes. */
function forget_board_cache(string $game, int $level = 0): void
{
    $pattern = sprintf('%s/cache/board-%s-%s-*.json', data_folder(), $game, $level > 0 ? (string) $level : '*');
    foreach (glob($pattern) ?: [] as $file) {
        @unlink($file);
    }
}

/** Adds one to a named counter for today. Unknown names and odd details are dropped. */
function count_event(PDO $db, string $game, string $name, int $level, string $detail): void
{
    if (!in_array($name, EVENT_NAMES, true) || !preg_match('/^[a-z0-9_]{0,16}$/', $detail) || $level < 0 || $level > 99
        || !(isset(GAMES[$game]) || in_array($game, EVENT_GAMES, true))) {
        return;
    }
    $day = gmdate('Y-m-d');
    $key = [$day, $game, $name, $level, $detail];
    $bump = $db->prepare('UPDATE games_events SET total = total + 1 WHERE day = ? AND game = ? AND name = ? AND level = ? AND detail = ?');
    $bump->execute($key);
    if ($bump->rowCount() > 0) {
        return;
    }
    $rows = $db->prepare('SELECT COUNT(*) FROM games_events WHERE day = ?');
    $rows->execute([$day]);
    if ((int) $rows->fetchColumn() >= MAX_EVENT_ROWS_PER_DAY) {
        return;
    }
    try {
        $db->prepare('INSERT INTO games_events (day, game, name, level, detail, total) VALUES (?, ?, ?, ?, ?, 1)')->execute($key);
    } catch (PDOException $race) {
        $bump->execute($key);   // someone else added the row in between
    }
}

/** Records an error reported by a player's browser; the same error on the same day is counted, not repeated. */
function count_error(PDO $db, string $message, string $place, string $version): void
{
    $message = substr(trim($message), 0, 400);
    $place = substr(trim($place), 0, 160);
    $version = substr(preg_replace('/[^0-9A-Za-z.\-]/', '', $version) ?? '', 0, 16);
    if ($message === '') {
        return;
    }
    $day = gmdate('Y-m-d');
    $hash = sha1($message . '|' . $place);
    $bump = $db->prepare('UPDATE games_errors SET total = total + 1, last_at = ? WHERE day = ? AND hash = ?');
    $bump->execute([now(), $day, $hash]);
    if ($bump->rowCount() > 0) {
        return;
    }
    $rows = $db->prepare('SELECT COUNT(*) FROM games_errors WHERE day = ?');
    $rows->execute([$day]);
    if ((int) $rows->fetchColumn() >= MAX_ERROR_ROWS_PER_DAY) {
        return;
    }
    try {
        $db->prepare('INSERT INTO games_errors (day, hash, message, place, version, total, last_at) VALUES (?, ?, ?, ?, ?, 1, ?)')
            ->execute([$day, $hash, $message, $place, $version, now()]);
    } catch (PDOException $race) {
        $bump->execute([now(), $day, $hash]);
    }
}

/**
 * Usernames were added after launch: on a database made before that, add the column
 * and give every existing player one. Does nothing once the column exists.
 */
/** Profile photos shown on the leaderboard live in their own column; add it to an older database. */
function add_photos(PDO $db): void
{
    try {
        $db->query('SELECT photo FROM games_users LIMIT 1');
        return;
    } catch (PDOException $missing) {
        $db->exec('ALTER TABLE games_users ADD COLUMN photo TEXT');
    }
    // Photos already saved inside cloud saves before this column existed.
    foreach ($db->query('SELECT user_id, data FROM games_saves')->fetchAll() as $row) {
        $save = json_decode($row['data'], true);
        store_photo($db, (int) $row['user_id'], is_array($save) ? ($save['photo'] ?? '') : '');
    }
}

/** Keeps a player's photo (a small base64 JPEG) for the leaderboard, or clears it. Anything else is ignored. */
function store_photo(PDO $db, int $userId, mixed $photo): void
{
    $clean = null;
    if (is_string($photo) && $photo !== '' && strlen($photo) <= 40000) {
        $bytes = base64_decode($photo, true);
        if ($bytes !== false && str_starts_with($bytes, "\xFF\xD8\xFF")) {
            $clean = $photo;
        }
    }
    $db->prepare('UPDATE games_users SET photo = ? WHERE id = ?')->execute([$clean, $userId]);
}

// ---- the shared wallet ------------------------------------------------------------------
// Coins and diamonds belong to the player, not to a game: earned in Vyomastra, spent in
// Devbhoomi Drive, and so on. The games are played on the player's own device, so the
// server cannot see a coin being picked up: it trusts nothing a game says beyond what that
// game could really pay in the time it was really played. Every change is an "op" with an
// id the game makes up (applied once, so a retry never pays twice) and:
//   - a SPEND (amounts <= 0) needs only the balance to cover it;
//   - an EARNING must say where it came from, and is checked against that game's rules in
//     WALLET_RULES:
//       earn  the token of a play session the server opened (run_start / play_start): the
//             session pays at most `rate` coins a second since it opened (x the admin's coin
//             boost and the game's own multiplier) plus `burst`, at most `level_coins` for a
//             mission, and diamonds only after `diamond_after` seconds, up to `run_diamonds`;
//             all sessions of a player together are held to the same rate over 10 minutes;
//       key   a one-time reward ("medal:hunter", "clear:3", "place:Bhowali", "daily:20543"),
//             paid once per account at most the amount the rules give that kind;
//       guest a guest's savings joining the account, once, up to `guest`;
//       none  played with no connection: up to `offline_day` a day;
//     and every earning together is held to `day` a day per game.
// A game with no row in WALLET_RULES can spend but never earn: a new game must add its row.
// Nothing here is bought with money; the limits keep a modified game from printing coins.
const WALLET_RULES = [
    'vyomastra' => [
        // Coins each mission drops at Normal (tests/soak.gd in the game prints them), rounded up.
        'level_coins' => [1 => 950, 2 => 1050, 3 => 1800, 4 => 1700, 5 => 2600, 6 => 2450, 7 => 2600, 8 => 2450, 9 => 3000,
                          10 => 3100, 11 => 3000, 12 => 3900, 13 => 3600, 14 => 3700,
                          15 => 4200, 16 => 3900, 17 => 4000, 18 => 3900, 19 => 3500],
        'rate' => 30.0, 'burst' => 400, 'multiplier' => 1.5, 'boost' => true,   // Hard pays 1.5 x
        'run_diamonds' => 14, 'diamond_after' => 40,
        // The later bosses drop more diamonds than a run's usual 14 (the mission 14 boss alone drops 20).
        'level_diamonds' => [10 => 18, 11 => 19, 12 => 19, 13 => 20, 14 => 24, 15 => 24, 16 => 25, 17 => 26, 18 => 27, 19 => 34],
        'once' => [
            'clear' => ['diamonds' => 5, 'ids' => [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19]],
            'medal' => ['diamonds' => [
                'first_blood' => 2, 'hunter' => 5, 'ace' => 10, 'cadet' => 2, 'veteran' => 5, 'boss_breaker' => 3,
                'storm_rider' => 6, 'war_ender' => 15, 'rescuer' => 4, 'star_pilot' => 4, 'constellation' => 8,
                'high_roller' => 5, 'fleet_owner' => 3, 'show_off' => 5,
                'eclipse' => 12, 'tuned' => 5, 'collector' => 10,
                'illusion_breaker' => 12, 'timekeeper' => 12, 'dragon_tamer' => 14, 'city_breaker' => 14, 'brahmand' => 25,
                // 1.20: missions 15-19 and the escort ship
                'wing_clipper' => 15, 'forge_breaker' => 15, 'gale_rider' => 16, 'web_cutter' => 16, 'void_walker' => 30, 'escorted' => 6,
            ]],
            // The daily wheel: three spins a day, key "wheel:<day>.<spin>", each at most the
            // wheel's biggest prize. Spins 2 and 3 follow a rewarded ad in the app; the server
            // cannot see the ad, so the most a modified game gains is three spins a day.
            'wheel' => ['coins' => 500, 'diamonds' => 5, 'day' => true, 'slots' => 3],
        ],
        'offline_day' => ['coins' => 1500, 'diamonds' => 0],
        'guest' => ['coins' => 6000, 'diamonds' => 25],
        'day' => ['coins' => 120000, 'diamonds' => 250],
    ],
    'devbhoomi' => [
        // Taxi fares (about 260 at most, a ride of minutes), 300 for a climb of 10 minutes or more.
        'level_coins' => null,
        'rate' => 3.0, 'burst' => 500, 'multiplier' => 1.0, 'boost' => false,
        'run_diamonds' => 0, 'diamond_after' => 0,
        'once' => [
            'place' => ['coins' => 50, 'max_keys' => 80],   // first visit to a named place
            'daily' => ['coins' => 150, 'day' => true],     // the daily bonus, its day number
        ],
        'offline_day' => ['coins' => 500, 'diamonds' => 0],
        'guest' => ['coins' => 2000, 'diamonds' => 0],
        'day' => ['coins' => 25000, 'diamonds' => 0],
    ],
    'typemaster' => [
        // A lesson of three to five minutes pays 5 to 15 coins; quests, chests and the daily
        // check-in pay 5 to 30 at once; games pay up to 12 a round, eight rounds a day. A
        // trophy pays 2 diamonds, a streak milestone up to 10, the daily chest 1.
        'level_coins' => null,
        'rate' => 0.6, 'burst' => 120, 'multiplier' => 1.0, 'boost' => false,
        'run_diamonds' => 14, 'diamond_after' => 20,
        'once' => [
            // The starting balance of a new learner, once per account (not once per device).
            'welcome' => ['coins' => 120, 'diamonds' => 8, 'ids' => [1]],
        ],
        'offline_day' => ['coins' => 150, 'diamonds' => 0],
        'guest' => ['coins' => 600, 'diamonds' => 30],
        'day' => ['coins' => 2500, 'diamonds' => 40],
    ],
];
const WALLET_OP_MAX = ['coins' => 20000, 'diamonds' => 200];   // any one op, either way
const WALLET_SESSION_HOURS = 12;
const WALLET_CALLS_PER_MINUTE = 40;
// The wallet is made from what an account's saves held before it existed. Saves written
// after this moment (2026-12-01 13:00 UTC) are not counted: from then on a save is only a
// save, and money comes in through ops alone (else a made-up save would print coins).
const WALLET_SEED_BEFORE = 1796130000;
const WALLET_SEED_MAX = ['vyomastra' => ['coins' => 300000, 'diamonds' => 3000], 'devbhoomi' => ['coins' => 200000, 'diamonds' => 0]];

/** The time; the PHP built-in server (tests only, never the live site) may move it forward. */
function now(): int
{
    $shift = PHP_SAPI === 'cli-server' ? (int) (getenv('GAMES_TEST_CLOCK_SHIFT') ?: 0) : 0;
    if (PHP_SAPI === 'cli-server' && is_file(__DIR__ . '/../.test-clock')) {
        $shift = (int) file_get_contents(__DIR__ . '/../.test-clock');
    }
    return time() + $shift;
}

function wallet_tables(PDO $db): void
{
    $db->exec('CREATE TABLE IF NOT EXISTS games_wallets (user_id INTEGER NOT NULL PRIMARY KEY, coins INTEGER NOT NULL DEFAULT 0, diamonds INTEGER NOT NULL DEFAULT 0, updated_at INTEGER NOT NULL)');
    $db->exec('CREATE TABLE IF NOT EXISTS games_wallet_ops (user_id INTEGER NOT NULL, op_id CHAR(32) NOT NULL, game VARCHAR(32) NOT NULL, coins INTEGER NOT NULL, diamonds INTEGER NOT NULL, reason VARCHAR(24) NOT NULL, made_at INTEGER NOT NULL, applied INTEGER NOT NULL DEFAULT 1, PRIMARY KEY (user_id, op_id))');
    $db->exec('CREATE TABLE IF NOT EXISTS games_wallet_once (user_id INTEGER NOT NULL, game VARCHAR(32) NOT NULL, once_key VARCHAR(80) NOT NULL, made_at INTEGER NOT NULL, PRIMARY KEY (user_id, game, once_key))');
    $db->exec('CREATE TABLE IF NOT EXISTS games_earn (token_hash CHAR(64) NOT NULL PRIMARY KEY, user_id INTEGER NOT NULL, game VARCHAR(32) NOT NULL, level INTEGER NOT NULL, started_at INTEGER NOT NULL, coins INTEGER NOT NULL DEFAULT 0, diamonds INTEGER NOT NULL DEFAULT 0)');
    $db->exec('CREATE TABLE IF NOT EXISTS games_rate (user_id INTEGER NOT NULL, slot INTEGER NOT NULL, total INTEGER NOT NULL, PRIMARY KEY (user_id, slot))');
    try {
        $db->query('SELECT kind FROM games_wallet_ops LIMIT 1');
    } catch (PDOException $missing) {
        // what an op was: spend, earn, key, guest, offline or seed (the limits sum by it)
        $db->exec("ALTER TABLE games_wallet_ops ADD COLUMN kind VARCHAR(8) NOT NULL DEFAULT ''");
    }
}

/** Opens a play session that may pay coins (run_start, play_start). Returns its token. */
function earn_session(PDO $db, int $userId, string $game, int $level): string
{
    $db->prepare('DELETE FROM games_earn WHERE started_at < ?')->execute([now() - WALLET_SESSION_HOURS * 3600]);
    // a player has at most a few sessions open per game; the oldest go
    $old = $db->prepare('SELECT token_hash FROM games_earn WHERE user_id = ? AND game = ? ORDER BY started_at DESC');
    $old->execute([$userId, $game]);
    foreach (array_slice($old->fetchAll(PDO::FETCH_COLUMN), 3) as $hash) {
        $db->prepare('DELETE FROM games_earn WHERE token_hash = ?')->execute([$hash]);
    }
    $token = bin2hex(random_bytes(32));
    $db->prepare('INSERT INTO games_earn (token_hash, user_id, game, level, started_at) VALUES (?, ?, ?, ?, ?)')
        ->execute([hash('sha256', $token), $userId, $game, $level, now()]);
    return $token;
}

/** False when this player has already made `limit` wallet calls this minute. */
function wallet_rate_ok(PDO $db, int $userId): bool
{
    $slot = intdiv(now(), 60);
    $db->prepare('DELETE FROM games_rate WHERE slot < ?')->execute([$slot - 5]);
    $query = $db->prepare('SELECT total FROM games_rate WHERE user_id = ? AND slot = ?');
    $query->execute([$userId, $slot]);
    $total = $query->fetchColumn();
    if ($total === false) {
        try {
            $db->prepare('INSERT INTO games_rate (user_id, slot, total) VALUES (?, ?, 1)')->execute([$userId, $slot]);
        } catch (PDOException $race) {
            $db->prepare('UPDATE games_rate SET total = total + 1 WHERE user_id = ? AND slot = ?')->execute([$userId, $slot]);
        }
        return true;
    }
    if ((int) $total >= WALLET_CALLS_PER_MINUTE) {
        return false;
    }
    $db->prepare('UPDATE games_rate SET total = total + 1 WHERE user_id = ? AND slot = ?')->execute([$userId, $slot]);
    return true;
}

/** The player's wallet, made on first use from what their games had saved before it existed. */
function wallet_row(PDO $db, int $userId): array
{
    $query = $db->prepare('SELECT coins, diamonds FROM games_wallets WHERE user_id = ?');
    $query->execute([$userId]);
    $row = $query->fetch();
    if ($row) {
        return ['coins' => (int) $row['coins'], 'diamonds' => (int) $row['diamonds']];
    }
    $coins = 0;
    $diamonds = 0;
    $saves = $db->prepare('SELECT game, data FROM games_saves WHERE user_id = ? AND updated_at < ?');
    $saves->execute([$userId, WALLET_SEED_BEFORE]);
    foreach ($saves->fetchAll() as $save) {
        $data = json_decode((string) $save['data'], true);
        if (!is_array($data)) {
            continue;
        }
        $game = (string) $save['game'];
        $c = 0;
        $d = 0;
        if ($game === 'vyomastra') {
            $c = is_int($data['coins'] ?? null) ? $data['coins'] : 0;
            $d = is_int($data['diamonds'] ?? null) ? $data['diamonds'] : 0;
        } elseif ($game === 'devbhoomi' && is_array($data['journey']['wallet'] ?? null)) {
            // Devbhoomi Drive's travel log: coins earned minus what its shop items and fees took
            $w = $data['journey']['wallet'];
            $owned = 0;
            foreach (is_array($w['owned'] ?? null) ? $w['owned'] : [] as $price) {
                $owned += is_int($price) ? max(0, $price) : 0;
            }
            $earned = is_int($w['earned'] ?? null) ? $w['earned'] : 0;
            $spent = is_int($w['spent'] ?? null) ? $w['spent'] : 0;
            $c = $earned - $owned - max(0, $spent);
        }
        $cap = WALLET_SEED_MAX[$game] ?? ['coins' => 0, 'diamonds' => 0];
        $coins += max(0, min($c, $cap['coins']));
        $diamonds += max(0, min($d, $cap['diamonds']));
    }
    try {
        $db->prepare('INSERT INTO games_wallets (user_id, coins, diamonds, updated_at) VALUES (?, ?, ?, ?)')->execute([$userId, $coins, $diamonds, now()]);
        $db->prepare('INSERT INTO games_wallet_ops (op_id, user_id, game, coins, diamonds, reason, made_at, applied, kind) VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?)')
            ->execute([substr(hash('sha256', 'seed' . $userId), 0, 32), $userId, 'site', $coins, $diamonds, 'seed', now(), 'seed']);
    } catch (PDOException $race) {
        // made by a request running at the same moment: read that one
        $query->execute([$userId]);
        $row = $query->fetch();
        return ['coins' => (int) $row['coins'], 'diamonds' => (int) $row['diamonds']];
    }
    return ['coins' => $coins, 'diamonds' => $diamonds];
}

/** The admin's coin boost for a game now (1 when none or the game has no boost). */
function wallet_boost(string $game): float
{
    $rules = WALLET_RULES[$game] ?? null;
    if (!$rules || !$rules['boost']) {
        return 1.0;
    }
    $live = settings()['game.' . $game] ?? [];
    $until = (int) ($live['boost_until'] ?? 0);
    if ($until > 0 && $until < now()) {
        return 1.0;
    }
    return max(1.0, min(5.0, (float) ($live['coin_boost'] ?? 1.0)));
}

/** Sum of applied earnings of one kind since a moment (coins, diamonds). */
function wallet_earned(PDO $db, int $userId, string $game, array $kinds, int $since): array
{
    $marks = implode(',', array_fill(0, count($kinds), '?'));
    $query = $db->prepare("SELECT COALESCE(SUM(CASE WHEN coins > 0 THEN coins ELSE 0 END), 0) AS c, COALESCE(SUM(CASE WHEN diamonds > 0 THEN diamonds ELSE 0 END), 0) AS d FROM games_wallet_ops WHERE user_id = ? AND game = ? AND applied = 1 AND made_at >= ? AND kind IN ($marks)");
    $query->execute(array_merge([$userId, $game, $since], $kinds));
    $row = $query->fetch();
    return ['coins' => (int) $row['c'], 'diamonds' => (int) $row['d']];
}

/**
 * Checks one earning op against the game's rules. Returns [kind, ''] when it may be paid,
 * or ['', why] when not. Ops earlier in the same call are already in games_wallet_ops (the
 * same transaction), so the sums below count them too.
 */
function wallet_check_earning(PDO $db, int $userId, string $game, array $op, array $change): array
{
    $rules = WALLET_RULES[$game] ?? null;
    if ($rules === null) {
        return ['', 'this game cannot pay'];
    }
    $now = now();
    $mult = $rules['multiplier'] * wallet_boost($game);
    $kind = '';
    $then = null;   // what to write once every check has passed
    if (($op['reason'] ?? '') === 'guest') {
        $kind = 'guest';
        $had = wallet_earned($db, $userId, $game, ['guest'], 0);
        foreach (['coins', 'diamonds'] as $k) {
            if ($had[$k] + $change[$k] > $rules['guest'][$k]) {
                return ['', 'over the guest allowance'];
            }
        }
    } elseif (isset($op['key'])) {
        $kind = 'key';
        $key = $op['key'];
        if (!is_string($key) || !preg_match('/^([a-z]+):([\p{L}\p{N} ._()\'-]{1,60})$/u', $key, $part)) {
            return ['', 'bad key'];
        }
        $rule = $rules['once'][$part[1]] ?? null;
        if ($rule === null) {
            return ['', 'unknown reward'];
        }
        $id = $part[2];
        if (isset($rule['ids']) && !in_array((int) $id, $rule['ids'], true)) {
            return ['', 'unknown reward'];
        }
        $day = $id;
        if (isset($rule['slots'])) {
            // "<day>.<n>": the n-th of `slots` rewards that day.
            if (!preg_match('/^(\d{1,7})\.(\d{1,2})$/', $id, $slot) || (int) $slot[2] < 1 || (int) $slot[2] > $rule['slots']) {
                return ['', 'unknown reward'];
            }
            $day = $slot[1];
        }
        if (isset($rule['day']) && (!ctype_digit($day) || abs((int) $day - intdiv($now, 86400)) > 1)) {
            return ['', 'not today'];
        }
        $most = ['coins' => (int) ($rule['coins'] ?? 0), 'diamonds' => 0];
        if (isset($rule['diamonds'])) {
            $most['diamonds'] = is_array($rule['diamonds']) ? (int) ($rule['diamonds'][$id] ?? -1) : (int) $rule['diamonds'];
            if ($most['diamonds'] < 0) {
                return ['', 'unknown reward'];
            }
        }
        if ($change['coins'] > $most['coins'] || $change['diamonds'] > $most['diamonds']) {
            return ['', 'more than the reward'];
        }
        if (isset($rule['max_keys'])) {
            $count = $db->prepare('SELECT COUNT(*) FROM games_wallet_once WHERE user_id = ? AND game = ? AND once_key LIKE ?');
            $count->execute([$userId, $game, $part[1] . ':%']);
            if ((int) $count->fetchColumn() >= $rule['max_keys']) {
                return ['', 'too many rewards of this kind'];
            }
        }
        $taken = $db->prepare('SELECT 1 FROM games_wallet_once WHERE user_id = ? AND game = ? AND once_key = ?');
        $taken->execute([$userId, $game, $key]);
        if ($taken->fetchColumn()) {
            return ['', 'already paid'];
        }
        $then = function () use ($db, $userId, $game, $key, $now): void {
            $db->prepare('INSERT INTO games_wallet_once (user_id, game, once_key, made_at) VALUES (?, ?, ?, ?)')->execute([$userId, $game, $key, $now]);
        };
    } elseif (isset($op['earn'])) {
        $kind = 'earn';
        $token = $op['earn'];
        if (!is_string($token) || !preg_match('/^[a-f0-9]{64}$/', $token)) {
            return ['', 'bad session'];
        }
        $query = $db->prepare('SELECT token_hash, level, started_at, coins, diamonds FROM games_earn WHERE token_hash = ? AND user_id = ? AND game = ?');
        $query->execute([hash('sha256', $token), $userId, $game]);
        $session = $query->fetch();
        if (!$session || (int) $session['started_at'] < $now - WALLET_SESSION_HOURS * 3600) {
            return ['', 'no such session'];
        }
        $seconds = max(0, $now - (int) $session['started_at']);
        $coins = (int) $session['coins'] + $change['coins'];
        $diamonds = (int) $session['diamonds'] + $change['diamonds'];
        $most = $rules['rate'] * $mult * $seconds + $rules['burst'];
        $level = (int) $session['level'];
        if ($rules['level_coins'] !== null) {
            $most = min($most, ($rules['level_coins'][$level] ?? 0) * $mult * 1.8);   // a slow run meets more enemies
        }
        if ($coins > $most) {
            return ['', 'faster than the game pays'];
        }
        $diamondCap = (int) (($rules['level_diamonds'] ?? [])[$level] ?? $rules['run_diamonds']);
        if ($change['diamonds'] > 0 && ($seconds < $rules['diamond_after'] || $diamonds > $diamondCap)) {
            return ['', 'more diamonds than a run gives'];
        }
        // all of this player's sessions together, over the last ten minutes
        $recent = wallet_earned($db, $userId, $game, ['earn'], $now - 600);
        if ($recent['coins'] + $change['coins'] > $rules['rate'] * $mult * 600 + $rules['burst'] * 2) {
            return ['', 'faster than the game pays'];
        }
        $then = function () use ($db, $coins, $diamonds, $session): void {
            $db->prepare('UPDATE games_earn SET coins = ?, diamonds = ? WHERE token_hash = ?')->execute([$coins, $diamonds, $session['token_hash']]);
        };
    } else {
        $kind = 'offline';
        $today = wallet_earned($db, $userId, $game, ['offline'], $now - 86400);
        foreach (['coins', 'diamonds'] as $k) {
            if ($today[$k] + $change[$k] > $rules['offline_day'][$k]) {
                return ['', 'over the offline allowance'];
            }
        }
    }
    $day = wallet_earned($db, $userId, $game, ['earn', 'key', 'offline'], $now - 86400);
    foreach (['coins', 'diamonds'] as $k) {
        if ($kind !== 'guest' && $day[$k] + $change[$k] > $rules['day'][$k]) {
            return ['', 'over the daily limit'];
        }
    }
    if ($then !== null) {
        $then();
    }
    return [$kind, ''];
}

/**
 * Applies a game's ops in order, all in one transaction with the wallet row locked, so two
 * calls at once cannot both spend the same coins. Returns the balance, the op ids applied
 * and refused, and why each was refused.
 */
function wallet_apply(PDO $db, int $userId, string $game, array $ops): array
{
    wallet_row($db, $userId);   // made first, outside the lock
    $sqlite = $db->getAttribute(PDO::ATTR_DRIVER_NAME) === 'sqlite';
    if ($sqlite) {
        $db->exec('BEGIN IMMEDIATE');   // takes the write lock now, not at the first write
    } else {
        $db->beginTransaction();
    }
    try {
        $lock = $db->prepare('SELECT coins, diamonds FROM games_wallets WHERE user_id = ?' . ($sqlite ? '' : ' FOR UPDATE'));
        $lock->execute([$userId]);
        $row = $lock->fetch();
        $balance = ['coins' => (int) $row['coins'], 'diamonds' => (int) $row['diamonds']];
        $seen = $db->prepare('SELECT applied FROM games_wallet_ops WHERE op_id = ? AND user_id = ?');
        $record = $db->prepare('INSERT INTO games_wallet_ops (op_id, user_id, game, coins, diamonds, reason, made_at, applied, kind) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)');
        $applied = [];
        $refused = [];
        $why = [];
        foreach (array_slice($ops, 0, 100) as $op) {
            if (!is_array($op)) {
                continue;
            }
            $id = $op['id'] ?? null;
            if (!is_string($id) || !preg_match('/^[a-f0-9]{16,32}$/', $id)) {
                continue;   // not an op: nothing to answer for it
            }
            $seen->execute([$id, $userId]);
            $before = $seen->fetch();
            if ($before) {
                if ((int) $before['applied'] === 1) {
                    $applied[] = $id;
                } else {
                    $refused[] = $id;
                }
                continue;
            }
            $change = ['coins' => $op['coins'] ?? 0, 'diamonds' => $op['diamonds'] ?? 0];
            $reason = is_string($op['reason'] ?? null) ? substr(preg_replace('/[^a-z0-9_]/', '', strtolower($op['reason'])) ?? '', 0, 24) : '';
            $op['reason'] = $reason;
            $problem = '';
            $kind = '';
            if (!is_int($change['coins']) || !is_int($change['diamonds'])) {
                $problem = 'amounts must be whole numbers';
            } elseif (abs($change['coins']) > WALLET_OP_MAX['coins'] || abs($change['diamonds']) > WALLET_OP_MAX['diamonds']) {
                $problem = 'too large';
            } elseif ($change['coins'] === 0 && $change['diamonds'] === 0) {
                $problem = 'empty';
            } elseif ($change['coins'] > 0 || $change['diamonds'] > 0) {
                if ($change['coins'] < 0 || $change['diamonds'] < 0) {
                    $problem = 'an op either earns or spends';
                } else {
                    [$kind, $problem] = wallet_check_earning($db, $userId, $game, $op, $change);
                }
            } else {
                $kind = 'spend';
                if ($balance['coins'] + $change['coins'] < 0 || $balance['diamonds'] + $change['diamonds'] < 0) {
                    $problem = 'not enough';
                }
            }
            $ok = $problem === '';
            $record->execute([$id, $userId, $game, is_int($change['coins']) ? $change['coins'] : 0, is_int($change['diamonds']) ? $change['diamonds'] : 0, $reason, now(), $ok ? 1 : 0, $ok ? $kind : 'refused']);
            if (!$ok) {
                $refused[] = $id;
                $why[$id] = $problem;
                continue;
            }
            foreach (['coins', 'diamonds'] as $k) {
                $balance[$k] += $change[$k];
            }
            $applied[] = $id;
        }
        $db->prepare('UPDATE games_wallets SET coins = ?, diamonds = ?, updated_at = ? WHERE user_id = ?')->execute([$balance['coins'], $balance['diamonds'], now(), $userId]);
        if ($sqlite) {
            $db->exec('COMMIT');
        } else {
            $db->commit();
        }
    } catch (Throwable $error) {
        if ($sqlite) {
            $db->exec('ROLLBACK');
        } elseif ($db->inTransaction()) {
            $db->rollBack();
        }
        throw $error;
    }
    return ['coins' => $balance['coins'], 'diamonds' => $balance['diamonds'], 'applied' => $applied, 'refused' => $refused, 'why' => (object) $why];
}

/**
 * The small square profile photo (base64 JPEG, 128 x 128) made from a Google or Facebook
 * picture address, or '' when it cannot be fetched or the server has no image library.
 */
function photo_from_url(string $url): string
{
    if (!preg_match('#^https://#', $url) || !function_exists('imagecreatefromstring')) {
        return '';
    }
    $curl = curl_init($url);
    curl_setopt_array($curl, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_FOLLOWLOCATION => true, CURLOPT_MAXREDIRS => 3]);
    $raw = curl_exec($curl);
    curl_close($curl);
    if (!is_string($raw) || $raw === '' || strlen($raw) > 3_000_000) {
        return '';
    }
    $source = @imagecreatefromstring($raw);
    if ($source === false) {
        return '';
    }
    $side = min(imagesx($source), imagesy($source));
    $square = imagecreatetruecolor(128, 128);
    imagecopyresampled($square, $source, 0, 0, (int) ((imagesx($source) - $side) / 2), (int) ((imagesy($source) - $side) / 2), 128, 128, $side, $side);
    ob_start();
    imagejpeg($square, null, 84);
    $jpeg = (string) ob_get_clean();
    $encoded = base64_encode($jpeg);
    return strlen($encoded) <= 40000 ? $encoded : '';
}

/** A first name the game can show (letters only, at most 12): "Lavkush Kumar" gives "LAVKUSH". */
function short_name(string $full): string
{
    $full = trim($full);
    $clean = clean_name($full);
    if (strlen(preg_replace('/[^A-Za-z]/', '', $full) ?? '') === 0) {
        return 'PILOT';
    }
    if (strlen(strtoupper(trim($full))) > 12) {
        $clean = clean_name(strtok($full, ' ') ?: $full);
    }
    return $clean;
}

function add_usernames(PDO $db): void
{
    try {
        $db->query('SELECT username FROM games_users LIMIT 1');
        return;
    } catch (PDOException $missing) {
        $db->exec('ALTER TABLE games_users ADD COLUMN username VARCHAR(16)');
        $db->exec('CREATE UNIQUE INDEX games_users_username ON games_users (username)');
    }
    foreach ($db->query('SELECT id, name, email FROM games_users WHERE username IS NULL')->fetchAll() as $row) {
        $db->prepare('UPDATE games_users SET username = ? WHERE id = ?')
            ->execute([free_username($db, $row['name'] === 'PILOT' ? strstr($row['email'], '@', true) : $row['name']), $row['id']]);
    }
}

/** Players with these usernames are admins: every mission is open to them. More can be added in config.php under 'admins'. */
const ADMIN_USERNAMES = ['kushkrg'];

function is_admin(string $username): bool
{
    $extra = site_config()['admins'] ?? [];
    $fromPanel = settings()['site']['extra_admins'] ?? [];
    $all = array_merge(ADMIN_USERNAMES, is_array($extra) ? $extra : [], is_array($fromPanel) ? $fromPanel : []);
    return $username !== '' && in_array($username, $all, true);
}

const USERNAME_PATTERN = '/^[a-z][a-z0-9_]{2,15}$/';
const RESERVED_USERNAMES = ['admin', 'administrator', 'moderator', 'support', 'codingcush', 'vyomastra', 'system', 'official', 'guest', 'pilot', 'null'];

/** Why a username cannot be used, or '' when it is fine. Does not check whether it is taken. */
function username_problem(string $username): string
{
    if (!preg_match(USERNAME_PATTERN, $username)) {
        return 'Use 3 to 16 characters: small letters, numbers and _ only, starting with a letter.';
    }
    if (in_array($username, RESERVED_USERNAMES, true)) {
        return 'That username is not available.';
    }
    return '';
}

function username_taken(PDO $db, string $username): bool
{
    $query = $db->prepare('SELECT id FROM games_users WHERE username = ?');
    $query->execute([$username]);
    return (bool) $query->fetch();
}

/** A username nobody has yet, based on a name or the first part of an email address. */
function free_username(PDO $db, string $hint): string
{
    $base = substr(preg_replace('/[^a-z0-9_]/', '', strtolower($hint)) ?? '', 0, 11);
    $base = ltrim($base, '0123456789_');
    if (strlen($base) < 3) {
        $base = 'pilot';
    }
    if (username_problem($base) === '' && !is_admin($base) && !username_taken($db, $base)) {
        return $base;
    }
    do {
        $candidate = $base . '_' . random_int(100, 9999);
    } while (username_taken($db, $candidate));
    return $candidate;
}

/** Adds a player and returns their id. */
function create_user(PDO $db, string $email, string $passHash, string $name, string $via = 'email'): int
{
    $hint = clean_name($name) === 'PILOT' ? (string) strstr($email, '@', true) : $name;
    $db->prepare('INSERT INTO games_users (email, pass_hash, name, created_at, username, signup_via, last_seen) VALUES (?, ?, ?, ?, ?, ?, ?)')
        ->execute([$email, $passHash, clean_name($name), now(), free_username($db, $hint), $via, now()]);
    return (int) $db->lastInsertId();
}

function clean_name(mixed $value): string
{
    $name = strtoupper(trim(preg_replace('/[^A-Za-z0-9 _\-]/', '', (string) $value) ?? ''));
    $name = substr($name, 0, 12);
    return $name === '' ? 'PILOT' : $name;
}

function client_address(): string
{
    return substr((string) ($_SERVER['REMOTE_ADDR'] ?? 'unknown'), 0, 45);
}

function start_session(PDO $db, int $userId): string
{
    $token = bin2hex(random_bytes(32));
    $db->prepare('DELETE FROM games_sessions WHERE expires_at < ?')->execute([now()]);
    $db->prepare('INSERT INTO games_sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)')
        ->execute([hash('sha256', $token), $userId, now() + SESSION_DAYS * 86400]);
    return $token;
}

function too_many_attempts(PDO $db): bool
{
    $db->prepare('DELETE FROM games_attempts WHERE made_at < ?')->execute([now() - 900]);
    $query = $db->prepare('SELECT COUNT(*) AS total FROM games_attempts WHERE address = ?');
    $query->execute([client_address()]);
    return (int) $query->fetch()['total'] >= MAX_ATTEMPTS;
}

function note_attempt(PDO $db): void
{
    $db->prepare('INSERT INTO games_attempts (address, made_at) VALUES (?, ?)')->execute([client_address(), now()]);
}
