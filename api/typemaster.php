<?php
/**
 * CodingCush Type Master: cloud progress and the weekly league. Included by index.php.
 *
 *   tm_sync    POST {rev, save?, xp?, avatar?, name?}  (needs token)
 *              -> {rev, saved, save?, wallet: {coins, diamonds}, xp_taken, week_xp}
 *   tm_league  GET                                     (needs token)
 *              -> {week, ends_at, tier, joined, rank, rows: [...], last: {...}|null}
 *
 * Progress: the learner's save is one JSON object in games_saves (game "typemaster"), with a
 * revision number in tm_players. A device sends its save with the revision it last saw; if
 * another device saved in between, nothing is written and the newer save comes back, the app
 * joins the two (progress only ever grows) and sends the result. The app also asks every few
 * seconds while it is open, so a lesson finished on a phone shows up on a laptop by itself.
 *
 * League: a week runs Monday to Sunday (India time). The first XP of a week puts the learner
 * in a group of up to TM_GROUP learners of the same tier. When the week is over the top
 * TM_PROMOTE of the group move up a tier and the last TM_DEMOTE move down. Groups with empty
 * places are filled with practice partners ("Pengu's crew"), marked as such in the answer:
 * their XP is a fixed function of the week, the group and the clock, so every device sees
 * the same board and it cannot be changed from outside.
 *
 * XP is counted on the learner's device, so the server only takes it as fast as an honest
 * learner can earn it (TM_XP_*), exactly like the wallet does for coins.
 */
declare(strict_types=1);

const TM_GAME = 'typemaster';
const TM_TIERS = ['Bronze', 'Silver', 'Gold', 'Sapphire', 'Ruby', 'Diamond'];
const TM_GROUP = 20;             // learners (and practice partners) in one league group
const TM_PROMOTE = 5;            // top places that move up
const TM_DEMOTE = 4;             // last places that move down
const TM_WEEK = 604800;
const TM_ZONE = 19800;           // India time: the week turns over at Monday 00:00 IST
const TM_XP_PER_SECOND = 1.5;    // the fastest a learner earns XP for long (combo bonuses included)
const TM_XP_BURST = 60;
const TM_XP_CALL = 600;          // most XP one call may bring
const TM_XP_DAY = 4000;
const TM_CREW = ['Pip', 'Momo', 'Bubbles', 'Nori', 'Frost', 'Pebble', 'Waddles', 'Icy', 'Snowy', 'Flip', 'Kiki', 'Tobi',
    'Mochi', 'Zuzu', 'Coco', 'Biscuit', 'Puddle', 'Skipper', 'Sprout', 'Dotty', 'Miso', 'Bobo', 'Lulu', 'Tiki'];

function tm_tables(PDO $db): void
{
    static $done = false;
    if ($done) {
        return;
    }
    $done = true;
    $db->exec("CREATE TABLE IF NOT EXISTS tm_players (user_id INTEGER NOT NULL PRIMARY KEY, rev INTEGER NOT NULL DEFAULT 0, tier INTEGER NOT NULL DEFAULT 1, avatar VARCHAR(80) NOT NULL DEFAULT '', display VARCHAR(24) NOT NULL DEFAULT '', last_week INTEGER NOT NULL DEFAULT 0, settled_week INTEGER NOT NULL DEFAULT 0, result VARCHAR(8) NOT NULL DEFAULT '', result_rank INTEGER NOT NULL DEFAULT 0, result_tier INTEGER NOT NULL DEFAULT 0, xp_at INTEGER NOT NULL DEFAULT 0, xp_day INTEGER NOT NULL DEFAULT 0, xp_day_total INTEGER NOT NULL DEFAULT 0, total_xp INTEGER NOT NULL DEFAULT 0, updated_at INTEGER NOT NULL DEFAULT 0)");
    $db->exec('CREATE TABLE IF NOT EXISTS tm_league (week INTEGER NOT NULL, user_id INTEGER NOT NULL, tier INTEGER NOT NULL, grp INTEGER NOT NULL, xp INTEGER NOT NULL DEFAULT 0, updated_at INTEGER NOT NULL, PRIMARY KEY (week, user_id))');
    try {
        $db->exec('CREATE INDEX tm_league_group ON tm_league (week, tier, grp)');
    } catch (PDOException $exists) {
        // made on an earlier request
    }
}

/** The number of the league week that holds this moment, and when that week ends. */
function tm_week(?int $at = null): int
{
    return intdiv(($at ?? now()) + TM_ZONE - 345600, TM_WEEK);   // 1970-01-05 was a Monday
}

function tm_week_end(int $week): int
{
    return ($week + 1) * TM_WEEK + 345600 - TM_ZONE;
}

function tm_player(PDO $db, int $userId): array
{
    $query = $db->prepare('SELECT * FROM tm_players WHERE user_id = ?');
    $query->execute([$userId]);
    $row = $query->fetch();
    if ($row) {
        return $row;
    }
    try {
        $db->prepare('INSERT INTO tm_players (user_id, updated_at) VALUES (?, ?)')->execute([$userId, now()]);
    } catch (PDOException $race) {
        // made by a request running at the same moment
    }
    $query->execute([$userId]);
    return $query->fetch();
}

/** The avatar the app sent ("penguin|2|none|cap|1"), or '' when it is not one. */
function tm_avatar(mixed $value): string
{
    return is_string($value) && preg_match('/^[a-zA-Z]{1,16}\|\d{1,2}\|[a-zA-Z]{1,16}\|[a-zA-Z]{1,16}\|\d{1,2}$/', $value) ? $value : '';
}

/** A name for the board: letters, numbers and spaces, at most 20 characters. */
function tm_display(mixed $value): string
{
    $name = trim(preg_replace('/\s+/u', ' ', preg_replace('/[^\p{L}\p{N} ._\-]/u', '', is_string($value) ? $value : '') ?? '') ?? '');
    return function_exists('mb_substr') ? mb_substr($name, 0, 20) : substr($name, 0, 20);
}

/** A practice partner's XP at a moment of its week: it rises in steps, twice a day. */
function tm_crew_xp(int $week, int $tier, int $group, int $index, int $at): int
{
    $seed = crc32("tm:$week:$tier:$group:$index");
    $target = 30 + $seed % (160 + $tier * 110);
    $start = tm_week_end($week) - TM_WEEK;
    $steps = 14;
    $step = max(0, min($steps, intdiv(max(0, $at - $start) * $steps, TM_WEEK)));
    // each partner is a little early or late, so the order shifts through the week
    $lean = (($seed >> 8) % 5) - 2;
    $done = max(0, min($steps, $step + ($step > 0 && $step < $steps ? $lean : 0)));
    return intdiv($target * $done, $steps);
}

/**
 * One group's board at a moment: learners first by XP (earlier reach wins a tie), with
 * practice partners filling the places left. Each row: name, xp, bot, user_id (0 for a partner).
 */
function tm_board(PDO $db, int $week, int $tier, int $group, int $at): array
{
    $query = $db->prepare('SELECT l.user_id, l.xp, l.updated_at, p.display, p.avatar, u.username FROM tm_league l LEFT JOIN tm_players p ON p.user_id = l.user_id LEFT JOIN games_users u ON u.id = l.user_id WHERE l.week = ? AND l.tier = ? AND l.grp = ?');
    $query->execute([$week, $tier, $group]);
    $rows = [];
    foreach ($query->fetchAll() as $row) {
        $rows[] = ['user_id' => (int) $row['user_id'], 'name' => (string) ($row['display'] ?? '') !== '' ? (string) $row['display'] : (string) ($row['username'] ?? 'learner'),
            'username' => (string) ($row['username'] ?? ''), 'avatar' => (string) ($row['avatar'] ?? ''), 'xp' => (int) $row['xp'], 'bot' => false, 'at' => (int) $row['updated_at']];
    }
    $crew = max(0, TM_GROUP - count($rows));
    $first = crc32("tm:$week:$tier:$group") % count(TM_CREW);
    for ($i = 0; $i < $crew; $i++) {
        $seed = crc32("tm:$week:$tier:$group:$i");
        // 7 and the list's length share no factor, so a group never has two partners of one name
        $rows[] = ['user_id' => 0, 'name' => TM_CREW[($first + $i * 7) % count(TM_CREW)], 'username' => '', 'avatar' => 'crew|' . ($seed % 12),
            'xp' => tm_crew_xp($week, $tier, $group, $i, $at), 'bot' => true, 'at' => PHP_INT_MAX - $i];
    }
    usort($rows, fn(array $a, array $b): int => [$b['xp'], $a['at']] <=> [$a['xp'], $b['at']]);
    return $rows;
}

/** Closes the learner's last league week, once: moves them up, down or leaves them. */
function tm_settle(PDO $db, array $player, int $week): array
{
    $last = (int) $player['last_week'];
    if ($last === 0 || $last >= $week || (int) $player['settled_week'] >= $last) {
        return $player;
    }
    $userId = (int) $player['user_id'];
    $query = $db->prepare('SELECT tier, grp, xp FROM tm_league WHERE week = ? AND user_id = ?');
    $query->execute([$last, $userId]);
    $mine = $query->fetch();
    $tier = (int) $player['tier'];
    $result = 'stay';
    $rank = 0;
    if ($mine) {
        $board = tm_board($db, $last, (int) $mine['tier'], (int) $mine['grp'], tm_week_end($last));
        foreach ($board as $i => $row) {
            if ($row['user_id'] === $userId) {
                $rank = $i + 1;
            }
        }
        $top = count(TM_TIERS);
        if ($rank > 0 && $rank <= TM_PROMOTE && (int) $mine['xp'] > 0 && $tier < $top) {
            $result = 'up';
            $tier++;
        } elseif ($rank > count($board) - TM_DEMOTE && $tier > 1) {
            $result = 'down';
            $tier--;
        }
    }
    // weeks skipped altogether cost a tier each after the first (a learner who left for a
    // month does not come back at the top), never below Bronze
    $missed = max(0, $week - $last - 2);
    $tier = max(1, $tier - $missed);
    $db->prepare('UPDATE tm_players SET tier = ?, settled_week = ?, result = ?, result_rank = ?, result_tier = ? WHERE user_id = ? AND settled_week < ?')
        ->execute([$tier, $last, $result, $rank, $tier, $userId, $last]);
    return tm_player($db, $userId);
}

/** Adds XP to this week's league row, putting the learner in a group on the first XP. */
function tm_add_xp(PDO $db, array $player, int $week, int $xp): int
{
    $userId = (int) $player['user_id'];
    $now = now();
    $query = $db->prepare('SELECT xp FROM tm_league WHERE week = ? AND user_id = ?');
    $query->execute([$week, $userId]);
    $mine = $query->fetch();
    if (!$mine) {
        $tier = (int) $player['tier'];
        // the newest group of this tier with a free place, else a new one
        $groups = $db->prepare('SELECT grp, COUNT(*) AS n FROM tm_league WHERE week = ? AND tier = ? GROUP BY grp ORDER BY grp DESC LIMIT 1');
        $groups->execute([$week, $tier]);
        $newest = $groups->fetch();
        $group = !$newest ? 1 : ((int) $newest['n'] < TM_GROUP ? (int) $newest['grp'] : (int) $newest['grp'] + 1);
        try {
            $db->prepare('INSERT INTO tm_league (week, user_id, tier, grp, xp, updated_at) VALUES (?, ?, ?, ?, 0, ?)')->execute([$week, $userId, $tier, $group, $now]);
        } catch (PDOException $race) {
            // joined by a request running at the same moment
        }
        $db->prepare('UPDATE tm_players SET last_week = ? WHERE user_id = ?')->execute([$week, $userId]);
    }
    $db->prepare('UPDATE tm_league SET xp = xp + ?, updated_at = ? WHERE week = ? AND user_id = ?')->execute([$xp, $now, $week, $userId]);
    $query->execute([$week, $userId]);
    return (int) $query->fetchColumn();
}

/** How much of the XP a device reports may count now (see TM_XP_*). */
function tm_xp_allowed(array $player, int $asked): int
{
    $now = now();
    $day = intdiv($now + TM_ZONE, 86400);
    $today = (int) $player['xp_day'] === $day ? (int) $player['xp_day_total'] : 0;
    $since = (int) $player['xp_at'] === 0 ? 3600 : max(0, $now - (int) $player['xp_at']);
    $most = (int) min(TM_XP_CALL, TM_XP_BURST + $since * TM_XP_PER_SECOND, TM_XP_DAY - $today);
    return max(0, min($asked, $most));
}

function tm_sync(PDO $db, int $userId, array $in): array
{
    tm_tables($db);
    $week = tm_week();
    $player = tm_settle($db, tm_player($db, $userId), $week);
    $rev = (int) $player['rev'];
    $known = is_int($in['rev'] ?? null) ? $in['rev'] : -1;
    $out = ['saved' => false];

    // --- progress
    if (is_array($in['save'] ?? null)) {
        $data = json_encode($in['save'], JSON_UNESCAPED_UNICODE);
        if ($data === false || strlen($data) > MAX_SAVE_BYTES) {
            fail(413, 'The save is too large.');
        }
        if ($known === $rev) {
            $now = now();
            // the revision moves only if nobody saved in between (two devices at the same moment)
            $step = $db->prepare('UPDATE tm_players SET rev = rev + 1, updated_at = ? WHERE user_id = ? AND rev = ?');
            $step->execute([$now, $userId, $rev]);
            if ($step->rowCount() === 1) {
                $has = $db->prepare('SELECT user_id FROM games_saves WHERE user_id = ? AND game = ?');
                $has->execute([$userId, TM_GAME]);
                if ($has->fetch()) {
                    $db->prepare('UPDATE games_saves SET data = ?, updated_at = ? WHERE user_id = ? AND game = ?')->execute([$data, $now, $userId, TM_GAME]);
                } else {
                    $db->prepare('INSERT INTO games_saves (user_id, game, data, updated_at) VALUES (?, ?, ?, ?)')->execute([$userId, TM_GAME, $data, $now]);
                }
                $rev++;
                $known = $rev;
                $out['saved'] = true;
            } else {
                $rev = (int) tm_player($db, $userId)['rev'];
            }
        }
    }
    if ($known !== $rev) {
        $query = $db->prepare('SELECT data FROM games_saves WHERE user_id = ? AND game = ?');
        $query->execute([$userId, TM_GAME]);
        $row = $query->fetch();
        $out['save'] = $row ? json_decode((string) $row['data'], true) : null;
    }
    $out['rev'] = $rev;

    // --- how the learner looks on the board
    $avatar = tm_avatar($in['avatar'] ?? null);
    $display = tm_display($in['name'] ?? null);
    if (($avatar !== '' && $avatar !== (string) $player['avatar']) || ($display !== '' && $display !== (string) $player['display'])) {
        $db->prepare('UPDATE tm_players SET avatar = ?, display = ? WHERE user_id = ?')
            ->execute([$avatar !== '' ? $avatar : (string) $player['avatar'], $display !== '' ? $display : (string) $player['display'], $userId]);
    }

    // --- league XP
    $asked = is_int($in['xp'] ?? null) ? max(0, min(100000, $in['xp'])) : 0;
    $taken = 0;
    $weekXp = 0;
    if ($asked > 0 && !is_banned($db, $userId)) {
        $taken = tm_xp_allowed($player, $asked);
        if ($taken > 0) {
            $now = now();
            $day = intdiv($now + TM_ZONE, 86400);
            $today = ((int) $player['xp_day'] === $day ? (int) $player['xp_day_total'] : 0) + $taken;
            $db->prepare('UPDATE tm_players SET xp_at = ?, xp_day = ?, xp_day_total = ?, total_xp = total_xp + ? WHERE user_id = ?')->execute([$now, $day, $today, $taken, $userId]);
            $weekXp = tm_add_xp($db, $player, $week, $taken);
        }
    }
    if ($taken === 0) {
        $query = $db->prepare('SELECT xp FROM tm_league WHERE week = ? AND user_id = ?');
        $query->execute([$week, $userId]);
        $weekXp = (int) $query->fetchColumn();
    }
    $out['xp_taken'] = $taken;
    $out['week_xp'] = $weekXp;
    $out['wallet'] = wallet_row($db, $userId);
    return $out;
}

function tm_league(PDO $db, int $userId): array
{
    tm_tables($db);
    $week = tm_week();
    $player = tm_settle($db, tm_player($db, $userId), $week);
    $tier = (int) $player['tier'];
    $query = $db->prepare('SELECT tier, grp, xp FROM tm_league WHERE week = ? AND user_id = ?');
    $query->execute([$week, $userId]);
    $mine = $query->fetch();
    $out = [
        'week' => $week,
        'ends_at' => tm_week_end($week),
        'now' => now(),
        'tier' => $tier,
        'tier_name' => TM_TIERS[$tier - 1],
        'tiers' => TM_TIERS,
        'promote' => TM_PROMOTE,
        'demote' => TM_DEMOTE,
        'joined' => (bool) $mine,
        'rank' => 0,
        'xp' => $mine ? (int) $mine['xp'] : 0,
        'rows' => [],
        'last' => (int) $player['settled_week'] > 0 ? ['week' => (int) $player['settled_week'], 'result' => (string) $player['result'],
            'rank' => (int) $player['result_rank'], 'tier' => (int) $player['result_tier'], 'tier_name' => TM_TIERS[max(1, (int) $player['result_tier']) - 1]] : null,
    ];
    if ($mine) {
        foreach (tm_board($db, $week, (int) $mine['tier'], (int) $mine['grp'], now()) as $i => $row) {
            $me = $row['user_id'] === $userId;
            if ($me) {
                $out['rank'] = $i + 1;
            }
            $out['rows'][] = ['name' => $row['name'], 'username' => $row['username'], 'avatar' => $row['avatar'], 'xp' => $row['xp'], 'bot' => $row['bot'], 'me' => $me];
        }
    }
    return $out;
}
