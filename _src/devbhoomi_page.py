"""Devbhoomi Drive's page on games.codingcush.com (/devbhoomi-drive/).
Imported by build_site.py, which passes in what it shares (page(), CSS
helpers, SITE, ORG, TODAY). The game itself is at /devbhoomi/ and its
downloads in /devbhoomi/update/ (uploaded with each release, too big for
git); _src/devbhoomi-version.json is a copy of that folder's version.json,
and a script on the page reads the live one so the links stay current."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLAY = "/devbhoomi/"
UPD = "/devbhoomi/update/"


def mb(n):
    return round(int(n) / 1048576)


def build(page, SITE, ORG, TODAY, OUT):
    v = json.loads((HERE / "devbhoomi-version.json").read_text())
    ver = v["version"]
    a, w, m = v.get("android", {}), v.get("windows", {}), v.get("macos", {})

    icon_phone = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6.5" y="2.5" width="11" height="19" rx="2.2"/><path d="M10.5 18.5h3"/></svg>'
    icon_pc = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="3.5" width="19" height="13" rx="2"/><path d="M8 20.5h8M12 16.5v4"/></svg>'
    icon_mac = '<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="4.5" width="16" height="11" rx="1.6"/><path d="M2 19.5h20l-1.6-4H3.6z"/></svg>'

    def card(key, e, name, needs, icon, kind, steps):
        if not e:
            return ""
        items = "".join(f"<li>{x}</li>" for x in steps)
        return f"""<article class="dl-card">
      <div class="dl-top"><span class="dl-icon">{icon}</span><div><h3>{name}</h3><small>{needs}</small></div></div>
      <ul class="dl-meta"><li data-dd-ver="{key}">Version {ver}</li><li data-dd-size="{key}">{mb(e['app_size'])} MB</li><li>{kind}</li></ul>
      <a class="btn" href="{UPD}{e['app']}" download data-download="devbhoomi_{key}" data-dd="{key}">⬇ Download for {name}</a>
      <details><summary>How to install</summary><ol>{items}</ol></details>
    </article>"""

    downloads = f"""
<section class="dl" id="download" aria-labelledby="dl-h">
  <div class="dl-head">
    <div><span class="tag">Free download</span><h2 id="dl-h">Download Devbhoomi Drive</h2></div>
    <p>The same game as in the browser, as an app for your phone or computer. It opens faster, runs full screen, and updates itself when a new version comes out.</p>
  </div>
  <div class="dl-grid three">
    {card("android", a, "Android", "Android phone or tablet, 64-bit", icon_phone, "APK", [
        "Tap <b>Download for Android</b>. Chrome may ask if you want to keep the file: tap <b>Download anyway</b>.",
        "Open the downloaded <b>Devbhoomi-Drive-" + ver + ".apk</b> from your notifications or the Downloads folder.",
        "If Android asks, allow <b>Install unknown apps</b> for your browser or file manager, then go back and tap <b>Install</b>.",
        "Open <b>Devbhoomi Drive</b> and turn the phone sideways. Updates later install inside the game."])}
    {card("windows", w, "Windows", "Windows 10 or 11, 64-bit", icon_pc, "Zip", [
        "Open the downloaded zip and drag the <b>Devbhoomi Drive</b> folder out, for example to your Desktop.",
        "Double-click <b>Devbhoomi Drive.exe</b>.",
        "If Windows says <b>&ldquo;Windows protected your PC&rdquo;</b>, click <b>More info</b>, then <b>Run anyway</b>. It shows for new games that Windows does not know yet."])}
    {card("macos", m, "Mac", "macOS 11+, Apple silicon and Intel", icon_mac, "Zip", [
        "Double-click the downloaded zip, then drag <b>Devbhoomi Drive</b> into your <b>Applications</b> folder.",
        "The first time, <b>right-click</b> (or Control-click) Devbhoomi Drive and choose <b>Open</b>, then <b>Open</b> again.",
        "If the Mac still refuses, open <b>System Settings &rsaquo; Privacy &amp; Security</b>, scroll down and click <b>Open Anyway</b>. After that it opens with a double-click."])}
  </div>
  <ul class="dl-perks"><li>Free, no ads, nothing to buy with money</li><li>Updates itself from this site</li><li>Progress, coins and settings kept on the device</li><li>Free account to share progress with the browser game</li></ul>
</section>
"""

    features = [
        ("A real road, mapped from real data", "The road is National Highway 109 from Kathgodam railway station to Naini Lake: 33.9 km with 14 hairpin bends, guardrails, kilometre stones, curve signs and boards in their real places. The mountains are real elevation data at true height, from 571 m on the plains to over 2,600 m on the ridges, and the 53 villages, hamlets and places along the way carry their OpenStreetMap names."),
        ("A 4x4 and a motorbike", "Drive a 4x4 SUV or ride a motorbike, and switch between them any time with <kbd>V</kbd>. Normal driving goes up to 110 km/h and turbo up to 200 km/h. Choose from three camera views (behind, the driver's seat, the bonnet), switch on the headlights, sound the horn, and on the bike kick out a leg on tight bends. The shop has more bodies: a jeep, a scooty and a cruiser."),
        ("Auto drive and easy controls", "Turn on <b>Auto drive</b> and the vehicle keeps going at about 45 km/h while you only steer; press the accelerator to go faster or the brake to stop. On a phone you can steer by <b>tilting the phone</b> like a steering wheel. Get stuck off the road? Press <kbd>R</kbd> and you are back on the road."),
        ("Get out and walk", "Park anywhere and get out with <kbd>F</kbd>. Walk, jog, run and jump, climb the temple steps, sit on a bench, lie down, wave or fold your hands in namaste. Wade into Naini Lake and swim; dive under and the view turns green and muffled like real water."),
        ("Naini Lake, boats and Mall Road", "At the top lies Naini Lake at 1,943 m, with Mall Road, the Tallital end and a lakeside terrace with benches and a chai stall. Hire a rowing boat for 50 coins and row out among swan, duck and canopy pedal boats full of tourists, with foam trailing behind every boat."),
        ("Viewpoints and a hill temple", "Stop at viewpoint decks such as Lake View and Snow View where visitors take photos, and visit a Hanuman temple on a stone terrace: ring its bells, play its radio (original music), or put your own YouTube link on the hall television."),
        ("Hill villages and roadside life", "Six hill villages sit off the highway on dirt tracks, with stone houses, walled yards, terraced fields, cows and bonfires that people gather round after dark. Along the road there are chai, momo, Maggi, bhutta and fruit stalls, bikers fixing a bike by the road, biker camps and groups of riders."),
        ("Animals and birds", "Langurs and macaques sit beside the road and only move when you come close; deer, goats, wild boar and squirrels run off into the forest, and flocks of birds fly over the valleys."),
        ("Weather, day and night", "A full day passes in 10 minutes: morning light, golden evening, street lamps and headlights at night. Rain wets the road with puddles and splashes, thunderstorms bring lightning, and landslides can close the road ahead until it is cleared."),
        ("Traffic and taxi jobs", "Local traffic shares the climb with you. Stop at one of 18 taxi stands, pick up a passenger who walks to your door and gets in, take them to the place they ask for, and get paid in coins. Passengers talk to you in Hindi or English."),
        ("Coins and a shop of looks", "Earn coins by reaching new places and by driving a taxi, and spend them on 93 things: jackets, caps and helmets, glasses, bags, paint, number plate styles, horns, luggage carriers, flags, underglow, new vehicle bodies and poses. The shop sells looks and fun only, never more speed or grip, and coins cannot be bought with money."),
        ("Ride with friends", "Make a private room and share its 4-digit code or invite link, or join a public room from the list. Up to 10 friends drive together, see each other on the road, chat by text, talk by voice (the microphone stays off until you turn it on), and share the same weather and time of day."),
        ("Photo mode, maps and 12 drivers", "Pick one of 12 drivers and put your name on the number plate. Open photo mode to frame and save pictures to the in-game gallery. A corner map follows you; tap it for a big map of the whole climb with every place on it."),
        ("Hindi, Hinglish or English", "Play in English, Hindi or Hinglish. Menus, signs, messages and passengers' voices follow the language you choose."),
    ]
    feat_html = "".join(f'<article class="feat"><h3>{t}</h3><p>{d}</p></article>' for t, d in features)

    shots = [
        ("promo_hero", "A red 4x4 climbing the forested hill road above Kathgodam in the morning"),
        ("promo_hairpin", "Hairpin bends of the Kathgodam to Nainital road seen from above the forest"),
        ("promo_bike", "A rider on a motorbike on the climb at golden hour"),
        ("lake_boat_swan", "Tourists in a swan pedal boat on Naini Lake"),
        ("lake_front", "The lakeside terrace at Naini Lake with benches, flowers and a chai stall"),
        ("hamlet_village", "A hill village with stone houses and terraced fields beside a dirt track"),
        ("hamlet_fire_night", "Villagers sitting around a bonfire at night"),
        ("roadside_stall_chai", "A roadside chai and pakora stall with travellers"),
        ("promo_night", "The 4x4 driving uphill at night with its headlights on"),
        ("taxi_passenger_car", "A taxi passenger asking to be taken to the next village"),
        ("mp_room_riders", "Friends driving together in an online room with chat"),
        ("auto_touch_tilt", "Phone controls with tilt steering and auto drive at 31 km/h"),
    ]
    gallery = "".join(f'<figure><img src="/assets/devbhoomi-shot-{f}.webp" width="960" height="540" alt="{alt}" loading="lazy" decoding="async"><figcaption>{alt}</figcaption></figure>' for f, alt in shots)

    keys = [("Accelerate, steer, brake / reverse", "<kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd> or arrows", "The arrow and brake buttons; the thumb stick or tilt the phone"),
            ("Turbo", "Hold <kbd>Shift</kbd>", "TURBO button"),
            ("Auto drive", "<kbd>Q</kbd>", "AUTO in the MORE menu"),
            ("Handbrake", "<kbd>Space</kbd>", "—"),
            ("Horn / headlights", "<kbd>H</kbd> / <kbd>L</kbd>", "HORN button / MORE menu"),
            ("Switch 4x4 and bike", "<kbd>V</kbd>", "MORE menu"),
            ("Back to the road", "<kbd>R</kbd>", "MORE menu"),
            ("Camera view / zoom", "<kbd>C</kbd> / mouse wheel", "VIEW, ZOOM + and − in the MORE menu"),
            ("Look around", "Mouse", "Drag on the screen"),
            ("Get out, get in, board a boat", "<kbd>F</kbd>", "EXIT / GET IN button"),
            ("Walk, run, jump (on foot)", "<kbd>W</kbd> <kbd>A</kbd> <kbd>S</kbd> <kbd>D</kbd>, <kbd>Shift</kbd>, <kbd>Space</kbd>", "Stick, RUN, JUMP"),
            ("Sit, sleep, wave, namaste", "<kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> <kbd>4</kbd>", "—"),
            ("Stop at a viewpoint, look", "<kbd>E</kbd>", "LOOK in the MORE menu"),
            ("Photo mode", "<kbd>P</kbd>, then <kbd>F</kbd>", "—"),
            ("Map / big map", "<kbd>M</kbd>, click the map", "Tap the map; pinch to zoom"),
            ("Weather / time +3 hours", "<kbd>B</kbd> / <kbd>T</kbd>", "Weather in Settings"),
            ("Pause menu", "<kbd>Esc</kbd>", "Menu icon")]
    key_rows = "".join(f'<tr><th scope="row">{x}</th><td>{k}</td><td>{t}</td></tr>' for x, k, t in keys)

    faq = [
        ("What is Devbhoomi Drive?", "Devbhoomi Drive is a free 3D driving game set on the real mountain road from Kathgodam to Nainital in Uttarakhand, India. It is not a race: you drive the 34 km climb at your own pace in a 4x4 or on a motorbike, stop at viewpoints, walk around, take boats out on Naini Lake, earn coins as a taxi driver and ride with friends online."),
        ("Is the road in Devbhoomi Drive real?", "Yes. The road follows National Highway 109 as mapped on OpenStreetMap, including its 14 hairpin bends, and the mountains are built from SRTM elevation data at their true height. Naini Lake sits at 1,943 m, as it does in real life, and the place names along the way are their OpenStreetMap names."),
        ("Is Devbhoomi Drive free?", "Yes. The game is free in the browser and as a download for Android, Windows and Mac. There are no ads and nothing to buy with real money: coins are earned only by playing."),
        ("How do I install the Devbhoomi Drive APK on Android?", "Tap Download for Android on this page, open the downloaded APK, allow your browser or file manager to install unknown apps if Android asks, then tap Install. The game needs a 64-bit Android phone or tablet and plays sideways."),
        ("Why does my phone or computer warn me about the download?", "Android shows a warning for any app that does not come from the Play Store, Windows shows one for new programs it does not know yet, and macOS for apps that are not from the App Store. Download the game only from games.codingcush.com; then you can install it as the steps on this page show."),
        ("Does the app update itself?", "Yes. When a new version comes out, the installed game shows a message when it starts. Tap Update now and it downloads the new version inside the game; restart it and you are playing the new version, with your progress, coins and settings kept. A few big updates need the new app, which the message links to."),
        ("Can I play Devbhoomi Drive with friends?", "Yes. Choose Play online on the title screen. Make a private room and share its 4-digit code or invite link, or join a public room. Up to 10 players drive together, with text chat and voice chat."),
        ("Can I play Devbhoomi Drive offline?", "The downloaded app plays offline. Only playing with friends, signing in and checking for updates need the internet. The browser version needs the internet to load."),
        ("Can I play Devbhoomi Drive on a phone?", "Yes, in the Android app or in a phone browser. Touch controls have an accelerator, brake, turbo and horn, a thumb stick or tilt steering, and auto drive so you only have to steer. Turn the phone sideways to play."),
        ("Which languages does Devbhoomi Drive have?", "English, Hindi and Hinglish. Choose one under Settings; menus, messages and the passengers' voices change with it."),
        ("Does Devbhoomi Drive save my progress?", "Yes, on your device automatically. Create a free account under Account on the title screen to keep your travel log and coins online and use them on another device."),
        ("What do I need to run Devbhoomi Drive?", "In a browser: a current Chrome, Edge or Firefox on a laptop or desktop works best. Android: a 64-bit phone or tablet with about 500 MB free space. Windows 10 or 11 (64-bit) or macOS 11 or newer, with a graphics card that supports OpenGL 3.3."),
    ]
    faq_html = "".join(f"<details><summary>{q}</summary><p>{x}</p></details>" for q, x in faq)

    hero_img = ('<img src="/assets/devbhoomi-800.webp" srcset="/assets/devbhoomi-480.webp 480w, /assets/devbhoomi-800.webp 800w, /assets/devbhoomi-1280.webp 1280w" '
                'sizes="(max-width: 820px) 94vw, 540px" width="1600" height="900" alt="Devbhoomi Drive: a red 4x4 on the Kathgodam to Nainital road, with the hairpin bends below" fetchpriority="high" decoding="async">')
    preload = ('<link rel="preload" as="image" href="/assets/devbhoomi-800.webp" imagesrcset="/assets/devbhoomi-480.webp 480w, /assets/devbhoomi-800.webp 800w, '
               '/assets/devbhoomi-1280.webp 1280w" imagesizes="(max-width: 820px) 94vw, 540px" fetchpriority="high">\n')

    body = f"""
<p class="crumbs"><a href="/">Games</a> › Devbhoomi Drive</p>
<div class="hero">
  <div>
    <span class="tag">3D driving game · Free</span>
    <h1>Devbhoomi Drive</h1>
    <p class="lead">Drive the real mountain road from Kathgodam to Nainital. A free 3D game set in Uttarakhand, the Devbhoomi: 34 km of hairpin bends, pine forest, hill villages and Naini Lake at the top. Play in your browser, or download it for Android, Windows and Mac.</p>
    <a class="btn" href="{PLAY}">▶ Play in browser</a><a class="btn ghost" href="#download">⬇ Download</a>
  </div>
  <a class="shot" href="{PLAY}" aria-label="Play Devbhoomi Drive in your browser">{hero_img}<span class="badge">▶ PLAY</span></a>
</div>

<ul class="facts" aria-label="Devbhoomi Drive in numbers">
  <li><b>33.9 km</b><span>real road, NH-109</span></li>
  <li><b>14</b><span>hairpin bends</span></li>
  <li><b>1,943 m</b><span>Naini Lake</span></li>
  <li><b>12</b><span>drivers</span></li>
  <li><b>10</b><span>friends in a room</span></li>
  <li><b>3</b><span>languages</span></li>
</ul>
{downloads}
<section id="about" class="prose" aria-labelledby="about-h">
  <h2 id="about-h">What is Devbhoomi Drive?</h2>
  <p>Uttarakhand is called <b>Devbhoomi</b>, the land of the gods, and the drive up from <b>Kathgodam</b> to <b>Nainital</b> is the first mountain road many travellers in India remember. Devbhoomi Drive turns that drive into a game. The terrain is built from real elevation data, the road follows the real highway, and every village name you pass comes from OpenStreetMap, so the bends, climbs and views are where they are in real life.</p>
  <p>There is no timer and no finish line to race for. You start beside the railway town on the plains, choose a <b>4x4 or a motorbike</b>, and climb through pine forest past roadside stalls, monkeys, villages and viewpoints until the hills open onto <b>Naini Lake</b>. On the way you can stop anywhere, get out and walk, sit at a chai stall, take photos, pick up taxi passengers for coins, watch a thunderstorm roll in, or wait for night and drive by headlights.</p>
  <p>Bring friends along in an online room, change your clothes and your vehicle's look in the shop, and play in <b>English, Hindi or Hinglish</b>. The game runs in a web browser and as an app for Android phones, Windows PCs and Macs, and the apps update themselves when something new is added.</p>
</section>

<section id="features" aria-labelledby="feat-h">
  <h2 id="feat-h">Features</h2>
  <div class="feats">{feat_html}</div>
</section>

<section id="screenshots" aria-labelledby="shots-h">
  <h2 id="shots-h">Screenshots</h2>
  <div class="gallery">{gallery}</div>
</section>

<section id="how" aria-labelledby="how-h">
  <h2 id="how-h">How to play Devbhoomi Drive</h2>
  <ol class="steps" style="margin-bottom:18px">
    <li>Press <b>Start drive</b>, type your name, and choose the <b>4x4 or the bike</b> and your driver.</li>
    <li>Drive up the road towards <b>Nainital</b>. The corner map and the <b>Next</b> line show the next place on the way.</li>
    <li>Stop wherever you like: press <kbd>F</kbd> to get out, <kbd>E</kbd> at a viewpoint, or stop at a <b>taxi stand</b> to earn coins.</li>
    <li>Spend coins in the <b>Shop</b>, and choose <b>Play online</b> to ride with friends.</li>
  </ol>
  <div class="scroll"><table>
    <caption>Controls</caption>
    <thead><tr><th scope="col">Action</th><th scope="col">Keyboard and mouse</th><th scope="col">Touch screen</th></tr></thead>
    <tbody>{key_rows}</tbody>
  </table></div>
</section>

<section id="requirements" aria-labelledby="req-h">
  <h2 id="req-h">System requirements</h2>
  <div class="scroll"><table>
    <caption>What Devbhoomi Drive needs</caption>
    <thead><tr><th scope="col">Where</th><th scope="col">Needs</th><th scope="col">Download</th></tr></thead>
    <tbody>
      <tr><th scope="row">Browser</th><td>Current Chrome, Edge or Firefox; a laptop or desktop works best</td><td>About 230 MB the first time</td></tr>
      <tr><th scope="row">Android</th><td>64-bit phone or tablet, Android 5.0 or newer, OpenGL ES 3.0; 4 GB of memory recommended</td><td data-dd-size2="android">{mb(a.get('app_size', 0))} MB APK</td></tr>
      <tr><th scope="row">Windows</th><td>Windows 10 or 11, 64-bit; graphics with OpenGL 3.3</td><td data-dd-size2="windows">{mb(w.get('app_size', 0))} MB zip</td></tr>
      <tr><th scope="row">Mac</th><td>macOS 11 or newer, Apple silicon or Intel</td><td data-dd-size2="macos">{mb(m.get('app_size', 0))} MB zip</td></tr>
    </tbody>
  </table></div>
  <p class="note" style="margin-top:16px">Graphics settings (from Low for phones to High) are under Settings in the game. The game is made with the Godot engine.</p>
</section>

<section id="hindi" class="prose" lang="hi" aria-labelledby="hi-h">
  <h2 id="hi-h">देवभूमि ड्राइव: काठगोदाम से नैनीताल</h2>
  <p>देवभूमि ड्राइव एक मुफ़्त 3D ड्राइविंग गेम है, जिसमें आप उत्तराखंड की असली पहाड़ी सड़क पर काठगोदाम से नैनीताल तक गाड़ी या बाइक चलाते हैं। रास्ते में हेयरपिन मोड़, देवदार के जंगल, पहाड़ी गाँव, चाय की दुकानें, मंदिर और ऊपर नैनी झील मिलती है, जहाँ आप नाव भी चला सकते हैं। गेम हिंदी, हिंग्लिश और अंग्रेज़ी में है, दोस्तों के साथ ऑनलाइन खेला जा सकता है, और इसे ब्राउज़र में खेलें या Android, Windows और Mac के लिए डाउनलोड करें।</p>
</section>

<section id="faq" aria-labelledby="faq-h">
  <h2 id="faq-h">Devbhoomi Drive questions and answers</h2>
  {faq_html}
  <p style="margin-top:22px"><a class="btn" href="{PLAY}">▶ Play Devbhoomi Drive</a><a class="btn ghost" href="#download">⬇ Download</a></p>
</section>
<script>
(function () {{ // the visitor's own platform first in the download box
  var ua = navigator.userAgent, k = /Android/i.test(ua) ? "android" : /Mac OS X|Macintosh/.test(ua) && !/iPhone|iPad/.test(ua) ? "macos" : /Windows/.test(ua) ? "windows" : "";
  var a = k && document.querySelector('[data-dd="' + k + '"]');
  if (a) {{ var c = a.closest(".dl-card"); c.parentNode.insertBefore(c, c.parentNode.firstChild); c.classList.add("mine"); }}
}})();
(function () {{ // keep the download links on the newest version on the site
  fetch("{UPD}version.json", {{ cache: "no-store" }}).then(function (r) {{ return r.ok ? r.json() : null; }}).then(function (v) {{
    if (!v || !v.version) {{ return; }}
    ["android", "windows", "macos"].forEach(function (k) {{
      var e = v[k]; if (!e || !e.app) {{ return; }}
      var mbs = Math.round(e.app_size / 1048576) + " MB";
      document.querySelectorAll('[data-dd="' + k + '"]').forEach(function (a) {{ a.href = "{UPD}" + e.app; }});
      document.querySelectorAll('[data-dd-ver="' + k + '"]').forEach(function (x) {{ x.textContent = "Version " + v.version; }});
      document.querySelectorAll('[data-dd-size="' + k + '"]').forEach(function (x) {{ x.textContent = mbs; }});
      document.querySelectorAll('[data-dd-size2="' + k + '"]').forEach(function (x) {{ x.textContent = mbs + (k === "android" ? " APK" : " zip"); }});
    }});
  }}).catch(function () {{}});
}})();
</script>
"""

    shots_abs = [SITE + f"/assets/devbhoomi-shot-{f}.webp" for f, _ in shots]
    downloads_abs = [SITE + UPD + e["app"] for e in (a, w, m) if e]
    schema = [
        {"@type": ["VideoGame", "SoftwareApplication"], "@id": SITE + "/devbhoomi-drive/#game", "name": "Devbhoomi Drive",
         "alternateName": ["Devbhoomi Drive: Kathgodam to Nainital", "देवभूमि ड्राइव"], "url": SITE + "/devbhoomi-drive/",
         "description": "A free 3D driving game on the real mountain road from Kathgodam to Nainital in Uttarakhand, India: a 4x4 and a motorbike, walking and boating on Naini Lake, hill villages, a temple, weather and day-night, taxi jobs, a shop and online rooms for up to 10 friends.",
         "genre": ["Driving", "Open world", "Simulation"], "gamePlatform": ["Web browser", "Android", "Windows", "macOS"],
         "applicationCategory": "GameApplication", "applicationSubCategory": "Driving game",
         "operatingSystem": "Web browser, Android 5.0 or newer (64-bit), Windows 10 or 11 (64-bit), macOS 11 or newer",
         "softwareVersion": ver, "downloadUrl": downloads_abs, "installUrl": SITE + "/devbhoomi-drive/#download",
         "fileSize": f"{mb(a.get('app_size', 0))} MB", "playMode": ["SinglePlayer", "MultiPlayer"], "numberOfPlayers": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 10},
         "inLanguage": ["en", "hi"], "image": SITE + "/assets/devbhoomi-og.jpg", "screenshot": shots_abs, "isAccessibleForFree": True,
         "gameLocation": {"@type": "Place", "name": "Kathgodam to Nainital, Uttarakhand, India"},
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "INR", "availability": "https://schema.org/InStock"},
         "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]}, "dateModified": TODAY},
        ORG,
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Games", "item": SITE + "/"},
                                                        {"@type": "ListItem", "position": 2, "name": "Devbhoomi Drive", "item": SITE + "/devbhoomi-drive/"}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": x}} for q, x in faq]},
    ]
    (OUT / "devbhoomi-drive").mkdir(parents=True, exist_ok=True)
    (OUT / "devbhoomi-drive" / "index.html").write_text(page("/devbhoomi-drive/",
        "Devbhoomi Drive: free 3D driving game, Kathgodam to Nainital",
        "Drive the real 34 km mountain road from Kathgodam to Nainital in Uttarakhand. Free 3D game: play in your browser or download for Android (APK), Windows and Mac.",
        body, schema, preload, og="/assets/devbhoomi-og.jpg", og_alt="Devbhoomi Drive logo over a red 4x4 on the Kathgodam to Nainital road"))
    return {"version": ver, "features": features, "faq": faq}
