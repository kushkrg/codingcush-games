<?php
/**
 * Sign in with Google or Facebook.
 *
 *   /api/oauth.php?provider=google&back=/vyomastra/play/   starts: sends the browser to the provider
 *   /api/oauth.php?provider=google&pair=<hex>               the same from the Android, Windows or Mac app:
 *                                                          the browser ends on a "signed in" page and the
 *                                                          app collects the session with action=pair_take
 *   ...&pair=<hex>&app=vyomastra                           the same from the iPhone app's sign-in sheet: the end
 *                                                          is a redirect to vyomastra://signed-in, which closes it
 *   /api/oauth.php?code=...&state=...                      the provider sends the browser back here
 *
 * On return the server swaps the code for the player's email, finds or creates
 * the account, opens a session and sends the browser back to the game with the
 * session in the page address after the "#" (that part never reaches a server
 * or a log). The game picks it up and wipes it from the address.
 *
 * Keys live in config.php (see config.sample.php). The address to register with
 * each provider as the "redirect URI" is  https://<this site>/api/oauth.php
 */
declare(strict_types=1);

require __DIR__ . '/lib.php';

const COOKIE = 'vy_oauth';
const DEFAULT_BACK = '/vyomastra/play/';
const ENDPOINTS = [
    'google' => [
        'auth' => 'https://accounts.google.com/o/oauth2/v2/auth',
        'token' => 'https://oauth2.googleapis.com/token',
        'user' => 'https://openidconnect.googleapis.com/v1/userinfo',
        'scope' => 'openid email profile',
    ],
    'facebook' => [
        'auth' => 'https://www.facebook.com/dialog/oauth',
        'token' => 'https://graph.facebook.com/oauth/access_token',
        'user' => 'https://graph.facebook.com/me?fields=id,name,email,picture.width(256).height(256)',
        'scope' => 'email,public_profile',
    ],
];

header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');

// PAIR: the code of a sign-in started from the app ('' for the browser game).
$memo = json_decode((string) ($_COOKIE[COOKIE] ?? ''), true);
$pairWanted = isset($_GET['provider']) ? (string) ($_GET['pair'] ?? '') : (is_array($memo) ? (string) ($memo['q'] ?? '') : '');
define('PAIR', preg_match('/^[a-f0-9]{32,64}$/', $pairWanted) ? $pairWanted : '');
// APP_RETURN: an iPhone app that opened the sign-in in its own sign-in sheet (ASWebAuthenticationSession)
// is sent back to its address scheme at the end, which closes the sheet. Only known schemes.
const APP_SCHEMES = ['vyomastra'];
$appWanted = isset($_GET['provider']) ? (string) ($_GET['app'] ?? '') : (is_array($memo) ? (string) ($memo['a'] ?? '') : '');
define('APP_RETURN', PAIR !== '' && in_array($appWanted, APP_SCHEMES, true) ? $appWanted : '');

function safe_back(mixed $value): string
{
    $path = (string) $value;
    return preg_match('#^/[A-Za-z0-9/_\-]{0,80}$#', $path) ? $path : DEFAULT_BACK;
}

/** Sends the browser back to the game with either a session or a message. */
function finish(string $back, array $fields): never
{
    setcookie(COOKIE, '', ['expires' => 1, 'path' => '/api/', 'httponly' => true, 'samesite' => 'Lax']);
    header('Location: ' . $back . '#' . http_build_query($fields, '', '&', PHP_QUERY_RFC3986), true, 302);
    exit;
}

function give_up(string $back, string $message): never
{
    if (PAIR !== '') {
        app_page('Sign-in did not finish', $message . ' Go back to the game and try again.');
    }
    finish($back, ['vy_error' => $message]);
}

/** The page the browser shows when the sign-in was started from the app. */
function app_page(string $title, string $text, bool $ok = false): never
{
    setcookie(COOKIE, '', ['expires' => 1, 'path' => '/api/', 'httponly' => true, 'samesite' => 'Lax']);
    if (APP_RETURN !== '') {
        // The app's sign-in sheet closes on this address; the app then collects the session with pair_take.
        header('Location: ' . APP_RETURN . '://signed-in?' . http_build_query(['ok' => $ok ? '1' : '0', 'message' => $ok ? '' : $text]), true, 302);
        exit;
    }
    header('Content-Type: text/html; charset=utf-8');
    $t = htmlspecialchars($title, ENT_QUOTES);
    $x = htmlspecialchars($text, ENT_QUOTES);
    echo <<<HTML
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>$t · CodingCush Games</title><style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#07101f;color:#e8f2ff;font:17px/1.5 system-ui,sans-serif;text-align:center}
main{max-width:420px;padding:32px}h1{font-size:26px;margin:0 0 10px;color:#73d9ff}p{color:#b8c7de;margin:0}</style></head>
<body><main><h1>$t</h1><p>$x</p></main></body></html>
HTML;
    exit;
}

/** Small HTTPS client: GET, or POST when $post is given. Returns the decoded JSON or null. */
function fetch_json(string $url, ?array $post = null, ?string $bearer = null): ?array
{
    $curl = curl_init($url);
    $headers = ['Accept: application/json'];
    if ($bearer !== null) {
        $headers[] = 'Authorization: Bearer ' . $bearer;
    }
    curl_setopt_array($curl, [
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 12,
        CURLOPT_HTTPHEADER => $headers,
        CURLOPT_FOLLOWLOCATION => false,
    ]);
    if ($post !== null) {
        curl_setopt($curl, CURLOPT_POST, true);
        curl_setopt($curl, CURLOPT_POSTFIELDS, http_build_query($post));
    }
    $raw = curl_exec($curl);
    curl_close($curl);
    $data = is_string($raw) ? json_decode($raw, true) : null;
    return is_array($data) ? $data : null;
}

set_exception_handler(function (Throwable $error): void {
    error_log('games oauth: ' . $error->getMessage());
    give_up(DEFAULT_BACK, 'Sign-in failed. Please try again.');
});

$secure = ($_SERVER['HTTPS'] ?? '') === 'on' || ($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https';
$self = ($secure ? 'https' : 'http') . '://' . ($_SERVER['HTTP_HOST'] ?? 'localhost') . strtok((string) ($_SERVER['REQUEST_URI'] ?? '/api/oauth.php'), '?');
$providers = social_providers();

// ---- step 1: leave for the provider
if (isset($_GET['provider'])) {
    $name = (string) $_GET['provider'];
    $back = safe_back($_GET['back'] ?? DEFAULT_BACK);
    if (!isset($providers[$name])) {
        give_up($back, 'That sign-in is not switched on yet.');
    }
    $state = bin2hex(random_bytes(16));
    setcookie(COOKIE, json_encode(['p' => $name, 's' => $state, 'b' => $back, 'q' => PAIR, 'a' => APP_RETURN]), [
        'expires' => now() + 600, 'path' => '/api/', 'secure' => $secure, 'httponly' => true, 'samesite' => 'Lax',
    ]);
    $ends = array_merge(ENDPOINTS[$name], $providers[$name]['endpoints'] ?? []);
    $query = http_build_query([
        'client_id' => $providers[$name]['id'],
        'redirect_uri' => $self,
        'response_type' => 'code',
        'scope' => $ends['scope'],
        'state' => $state,
    ]);
    header('Location: ' . $ends['auth'] . (str_contains($ends['auth'], '?') ? '&' : '?') . $query, true, 302);
    exit;
}

// ---- step 2: back from the provider
$back = safe_back(is_array($memo) ? ($memo['b'] ?? '') : '');
$name = is_array($memo) ? (string) ($memo['p'] ?? '') : '';
if (!is_array($memo) || !isset($providers[$name]) || !hash_equals((string) ($memo['s'] ?? ''), (string) ($_GET['state'] ?? ''))) {
    give_up($back, 'Sign-in could not be checked. Please try again.');
}
if (!isset($_GET['code'])) {
    give_up($back, 'Sign-in was cancelled.');
}
$ends = array_merge(ENDPOINTS[$name], $providers[$name]['endpoints'] ?? []);
$token = fetch_json($ends['token'], [
    'client_id' => $providers[$name]['id'],
    'client_secret' => $providers[$name]['secret'],
    'code' => (string) $_GET['code'],
    'redirect_uri' => $self,
    'grant_type' => 'authorization_code',
]);
if (empty($token['access_token'])) {
    give_up($back, 'Sign-in failed. Please try again.');
}
$person = fetch_json($ends['user'], null, (string) $token['access_token']);
$email = strtolower(trim((string) ($person['email'] ?? '')));
if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($email) > 190) {
    give_up($back, 'No email address was shared, so an account could not be made. Use email sign-in instead.');
}
if ($name === 'google' && ($person['email_verified'] ?? false) !== true && ($person['email_verified'] ?? '') !== 'true') {
    give_up($back, 'That Google email address is not verified.');
}

// The name and picture the provider shares fill in an empty game profile (see action=me).
$socialName = substr(trim((string) ($person['name'] ?? '')), 0, 80);
$pictureUrl = '';
if ($name === 'google' && is_string($person['picture'] ?? null)) {
    $pictureUrl = preg_replace('/=s\d+(-c)?$/', '=s256-c', (string) $person['picture']) ?? '';
} elseif ($name === 'facebook' && is_array($person['picture']['data'] ?? null) && empty($person['picture']['data']['is_silhouette'])) {
    $pictureUrl = (string) ($person['picture']['data']['url'] ?? '');
}

$db = open_database();
$query = $db->prepare('SELECT id FROM games_users WHERE email = ?');
$query->execute([$email]);
$user = $query->fetch();
if ($user) {
    $userId = (int) $user['id'];
    note_seen($db, $userId);
    count_event($db, 'vyomastra', 'login', 0, $name);
} else {
    if (!settings()['site']['signups_open']) {
        give_up($back, 'New accounts are paused for a while. You can still play without one.');
    }
    // No password is ever set for this account: the stored hash is of random bytes nobody knows.
    $userId = create_user($db, $email, password_hash(bin2hex(random_bytes(24)), PASSWORD_DEFAULT), (string) ($person['name'] ?? ''), $name);
    count_event($db, 'vyomastra', 'login', 0, $name . '_new');
}
$photo = $pictureUrl !== '' ? photo_from_url($pictureUrl) : '';
$db->prepare('UPDATE games_users SET social_name = ?' . ($photo !== '' ? ', social_photo = ?' : '') . ' WHERE id = ?')
    ->execute($photo !== '' ? [$socialName, $photo, $userId] : [$socialName, $userId]);
if ($photo !== '') {
    // The leaderboard shows it too, until the player sets a photo of their own in the game.
    $db->prepare("UPDATE games_users SET photo = ? WHERE id = ? AND (photo IS NULL OR photo = '')")->execute([$photo, $userId]);
}

$session = start_session($db, $userId);
if (PAIR !== '') {
    $db->prepare('DELETE FROM games_pairs WHERE pair_hash = ? OR expires_at < ?')->execute([hash('sha256', PAIR), now()]);
    $db->prepare('INSERT INTO games_pairs (pair_hash, token, email, expires_at) VALUES (?, ?, ?, ?)')
        ->execute([hash('sha256', PAIR), $session, $email, now() + 600]);
    app_page('You are signed in', 'Go back to the game or app you came from: it picks up your account by itself in a moment. You can close this page.', true);
}
finish($back, ['vy_token' => $session, 'vy_email' => $email]);
