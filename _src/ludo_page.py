"""Ludo 3D's page on games.codingcush.com (/ludo-3d/). Imported by build_site.py.
A download-only game (Android APK, Windows zip in /downloads/, named
Ludo-3D-<version>-Android.apk / -Windows.zip), built in the CodingCush
"Ludo game in Godot 4" course."""

BLOG = "https://codingcush.com/ludo-game-godot-4-full-course-hindi"
VIDEO = "https://youtu.be/e22u8aPCpcA"

FAQ = [
    ("Is Ludo 3D free?", "Yes. Ludo 3D is free, has no ads and no purchases, and needs no account. Download it for Android or Windows and play offline."),
    ("Can I play Ludo 3D against the computer?", "Yes. For each of the four colours you choose Human, Easy bot, Smart bot or Off, so you can play alone against one to three bots or pass the device between two to four players."),
    ("How do I roll the dice in Ludo 3D?", "Tap the dice in your box to roll it, hold it and swipe to throw it onto the board, or press the Roll button. On a keyboard press Space. The dice is a real physics object, so every throw is different."),
    ("Which Ludo rules does the game use?", "A token leaves its yard on a six. Landing on another colour's token sends it home, except on the eight safe squares (the four start squares and the four star squares). A six, a capture or reaching home gives another turn, three sixes in a row end the turn, and a token needs the exact number to reach home."),
    ("Can I learn to make this game myself?", "Yes. Ludo 3D was built from scratch in a free 1 hour 47 minute Godot 4 course in Hindi, with an English audio track and subtitles. The course page on codingcush.com has the video, the starter project and the full source code."),
    ("Does the game save my match?", "Yes. The match is saved at the start of every turn. If you close the game, the main menu shows Continue and the match starts again where you left it."),
]


def find(OUT, platform, ext):
    found = sorted((OUT / "downloads").glob(f"Ludo-3D-*-{platform}.{ext}"))
    if not found:
        return None
    f = found[-1]
    return {"href": "/downloads/" + f.name, "version": f.name.split("-")[2], "mb": round(f.stat().st_size / 1048576)}


def build(page, SITE, ORG, TODAY, OUT, download_card, ICON_PHONE, ICON_PC):
    apk, win = find(OUT, "Android", "apk"), find(OUT, "Windows", "zip")
    img = ('<img src="/assets/ludo3d-800.webp" srcset="/assets/ludo3d-480.webp 480w, /assets/ludo3d-800.webp 800w, /assets/ludo3d-1280.webp 1280w" '
           'sizes="(max-width: 820px) 94vw, 540px" width="1280" height="720" alt="Ludo 3D gameplay: the four-colour board seen from above, tokens on the track and the dice in the red player\'s box" fetchpriority="high" decoding="async">')
    preload = ('<link rel="preload" as="image" href="/assets/ludo3d-800.webp" imagesrcset="/assets/ludo3d-480.webp 480w, /assets/ludo3d-800.webp 800w, /assets/ludo3d-1280.webp 1280w" '
               'imagesizes="(max-width: 820px) 94vw, 540px" fetchpriority="high">\n')
    downloads = f"""
<section class="dl" id="download" aria-labelledby="dl-h">
  <div class="dl-head">
    <div><span class="tag">Play offline</span><h2 id="dl-h">Download Ludo 3D for your phone or computer</h2></div>
    <p>A free app for Android and Windows. It needs no internet, no account and has no ads.</p>
  </div>
  <div class="dl-grid">
    {download_card(apk, "ludo3d_android", "Android", "Android 7 or newer, 64-bit phone or tablet", ICON_PHONE, [
        "Tap <b>Download for Android</b>. If Chrome asks whether to keep the file, tap <b>Download anyway</b>.",
        "Open the downloaded <b>Ludo 3D</b> APK from your notifications or the Downloads folder.",
        "If Android asks, allow <b>Install unknown apps</b> for your browser or file manager, then go back and tap <b>Install</b>.",
        "Open <b>Ludo 3D</b>, tap <b>Play</b>, choose the players and tap <b>Start</b>."], "APK", "How to install")}
    {download_card(win, "ludo3d_win", "Windows", "Windows 10 or 11, 64-bit", ICON_PC, [
        "Open the downloaded zip and drag the <b>Ludo 3D</b> folder out, for example to your Desktop.",
        "Double-click <b>Ludo3D.exe</b>. It is one file with nothing to install.",
        "If Windows says <b>&ldquo;Windows protected your PC&rdquo;</b>, click <b>More info</b>, then <b>Run anyway</b>. This shows for new games that are not yet known to Windows."])}
  </div>
  <ul class="dl-perks"><li>Works without internet</li><li>1 to 4 players on one device</li><li>Easy and smart bots</li><li>Match saved automatically</li></ul>
</section>
"""
    body = f"""
<p class="crumbs"><a href="/">Games</a> › Ludo 3D</p>
<div class="hero">
  <div>
    <span class="tag">Board game · Free · Android &amp; Windows</span>
    <h1>Ludo 3D</h1>
    <p class="lead">Ludo 3D is a free Ludo board game for Android and Windows with a real physics dice: tap it to roll, or hold and swipe to throw it onto the board. Play against easy or smart computer players, or pass the device between up to four people. It works offline, with no ads and no account.</p>
    <a class="btn" href="#download">⬇ Download</a><a class="btn ghost" href="{BLOG}">Learn to make it</a>
  </div>
  <a class="shot" href="#download" aria-label="Download Ludo 3D">{img}<span class="badge">⬇ FREE</span></a>
</div>
{downloads}
<section id="how" aria-labelledby="how-h">
  <h2 id="how-h">How to play Ludo 3D</h2>
  <div class="prose"><p>Each player has four tokens. Roll the dice, move a token that many squares clockwise around the board, and be the first to bring all four tokens home. Tokens that can move glow; tap one to move it. When only one token can move, it moves by itself.</p></div>
  <div class="scroll"><table>
    <caption>Controls</caption>
    <thead><tr><th scope="col">Action</th><th scope="col">Touch or mouse</th><th scope="col">Keyboard</th></tr></thead>
    <tbody>
      <tr><th scope="row">Roll the dice</th><td>Tap the dice, hold and swipe it, or press Roll</td><td><kbd>Space</kbd></td></tr>
      <tr><th scope="row">Move a token</th><td>Tap a glowing token</td><td><kbd>1</kbd> to <kbd>4</kbd></td></tr>
      <tr><th scope="row">Turn the board</th><td>—</td><td><kbd>Q</kbd> and <kbd>E</kbd></td></tr>
      <tr><th scope="row">Pause</th><td>Pause button</td><td><kbd>Esc</kbd></td></tr>
    </tbody>
  </table></div>
</section>

<section aria-labelledby="rules-h">
  <h2 id="rules-h">Rules of the game</h2>
  <div class="scroll"><table>
    <caption>Ludo rules used in Ludo 3D</caption>
    <thead><tr><th scope="col">Rule</th><th scope="col">How it works</th></tr></thead>
    <tbody>
      <tr><th scope="row">Leaving the yard</th><td>A token comes out only on a six and lands on its colour's start square.</td></tr>
      <tr><th scope="row">Capturing</th><td>Landing on a square with another colour's token sends that token back to its yard.</td></tr>
      <tr><th scope="row">Safe squares</th><td>The four start squares and the four star squares. Tokens there cannot be captured.</td></tr>
      <tr><th scope="row">Extra turn</th><td>A six, a capture, or a token reaching home gives another turn.</td></tr>
      <tr><th scope="row">Three sixes</th><td>Three sixes in a row end the turn without a move.</td></tr>
      <tr><th scope="row">Reaching home</th><td>A token needs the exact number to reach home, 56 squares from its start.</td></tr>
      <tr><th scope="row">Winning</th><td>The first player with all four tokens home is ranked first; the game goes on until one player is left.</td></tr>
    </tbody>
  </table></div>
  <div class="shots" style="margin-top:20px;grid-template-columns:repeat(auto-fit,minmax(240px,400px))">
    <img src="/assets/ludo3d-shot-dice.webp" width="800" height="450" loading="lazy" decoding="async" alt="The physics dice rolling across the Ludo 3D board">
    <img src="/assets/ludo3d-shot-setup.webp" width="800" height="450" loading="lazy" decoding="async" alt="Ludo 3D match setup: Human, Bot Easy, Bot Smart or Off for each colour">
  </div>
</section>

<section aria-labelledby="bots-h">
  <h2 id="bots-h">Computer players</h2>
  <div class="prose"><p>The <b>easy bot</b> plays any move it is allowed to make. The <b>smart bot</b> gives every possible move a score, for example 100 for a capture, 80 for bringing a token home and 40 for stopping on a safe square, takes points off for stopping within six squares in front of an opponent, and plays the best one. In 1,000 test games against three easy bots, the smart bot won 782.</p></div>
</section>

<section aria-labelledby="learn-h">
  <h2 id="learn-h">Made in a free Godot 4 course</h2>
  <div class="prose"><p>Ludo 3D was built from an empty script in a free one-shot course on CodingCush: 1 hour 47 minutes, 12 chapters, taught in Hindi with an English audio track and English subtitles. The course covers the board, the rules, the physics dice, the bots, saving, and the Android and Windows export. The starter project and the complete source code are free.</p>
  <p><a class="btn" href="{BLOG}">Course page and source code</a><a class="btn ghost" href="{VIDEO}" rel="noopener">Watch on YouTube</a></p></div>
</section>

<section aria-labelledby="faq-h">
  <h2 id="faq-h">Ludo 3D questions and answers</h2>
  {''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in FAQ)}
  <p style="margin-top:22px"><a class="btn" href="#download">⬇ Download Ludo 3D</a></p>
</section>
"""
    desc = "Ludo 3D is a free Ludo board game with a real physics dice, easy and smart computer players and 1 to 4 players on one device. Download it for Android or Windows and play offline."
    schema = [
        {"@type": ["VideoGame", "SoftwareApplication"], "@id": SITE + "/ludo-3d/#game", "name": "Ludo 3D", "url": SITE + "/ludo-3d/", "description": desc,
         "genre": ["Board game", "Ludo"], "gamePlatform": ["Android", "Windows"], "applicationCategory": "GameApplication", "operatingSystem": "Android 7 or newer, Windows 10 or 11",
         "playMode": ["SinglePlayer", "MultiPlayer"], "numberOfPlayers": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 4}, "inLanguage": "en",
         "softwareVersion": (apk or win or {}).get("version", "1.0.0"), "image": SITE + "/assets/ludo3d-og.jpg", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]},
         "subjectOf": {"@type": "Course", "name": "Ludo Game in Godot 4: Full Course in Hindi", "url": BLOG, "provider": {"@id": ORG["@id"]},
                       "description": "A free one-shot course that builds Ludo 3D from scratch in Godot 4 with GDScript."}, "dateModified": TODAY},
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Games", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": "Ludo 3D", "item": SITE + "/ludo-3d/"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    (OUT / "ludo-3d").mkdir(parents=True, exist_ok=True)
    (OUT / "ludo-3d" / "index.html").write_text(page("/ludo-3d/", "Ludo 3D: free Ludo game with a real physics dice (Android, Windows)", desc, body, schema, preload,
        og="/assets/ludo3d-og.jpg", og_alt="Ludo 3D board with tokens and the dice"))
    return {"apk": apk, "win": win, "blog": BLOG}
