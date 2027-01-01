"""Builds the animated SVGs in profile/. Each file is self-contained, because GitHub blocks scripts and outside files in SVGs.

python scripts/build.py         everything except the city
python scripts/build.py city    the contribution city, needs GITHUB_TOKEN (runs daily in generate-city.yml)

Needs Pillow. The art comes from github.com/devd-328/Portfolio. The font is Jersey 15, under the SIL Open Font License.
"""
import base64, io, json, math, os, random, sys, urllib.request
from pathlib import Path
from PIL import Image

ART = Path(__file__).parent / "art"
OUT = Path(__file__).parent.parent / "profile"
CREAM, PLUM, GOLD, RED, TEAL = "#FFF3D6", "#3B2036", "#F9CF6B", "#C4402F", "#2F6F73"
FONT = base64.b64encode((ART / "jersey.woff2").read_bytes()).decode()
CALM = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"


def art(name, scale=3, box=None):
    """A sheet at one pixel per art pixel, as a data URI"""
    im = Image.open(ART / f"{name}.png").convert("RGBA")
    im = im.resize((im.width // scale, im.height // scale), 0)
    if box: im = im.crop(box)
    b = io.BytesIO()
    im.quantize(256, method=Image.Quantize.FASTOCTREE).save(b, "PNG", optimize=True)
    return f'<image width="{im.width}" height="{im.height}" href="data:image/png;base64,{base64.b64encode(b.getvalue()).decode()}"'


def save(name, w, h, css, body, label, px=3):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w*px}" height="{h*px}" role="img" aria-label="{label}">'
           f'<style>@font-face{{font-family:J;src:url(data:font/woff2;base64,{FONT})}}text{{font-family:J,monospace}}.h{{stroke:#3A2145;stroke-width:3;paint-order:stroke;stroke-linejoin:round}}'
           f'image{{image-rendering:pixelated}}{css}{CALM}</style>{body}</svg>')
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(name, len(svg) // 1024, "KB")


def sprite(img, x, y, w, h, cls):
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h}" overflow="hidden">{img} class="{cls}"/></svg>'


def board(x, y, w, h, fill=CREAM):
    """The site's notched pixel border"""
    return (f'<path fill="{PLUM}" d="M{x} {y-1.3}h{w}v{h+2.6}h-{w}z M{x-1.3} {y}h{w+2.6}v{h}h-{w+2.6}z"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')


SIGNS = [("Al Lateef Shinwari", 345, 103), ("Mamasako", 465, 109), ("CouchSync", 590, 95), ("ConnectSquare", 725, 111), ("Strydex Robotics", 855, 105)]
signs = "".join(f'<text x="{x}" y="{y-3}" font-size="11" text-anchor="middle" fill="{CREAM}">{n}</text>' for n, x, y in SIGNS)
dogs_img, fire = art("strays"), art("fire-night")
DOGS = [204, 528, 905, 1205, 1290]
WAG = "@keyframes wag{0%{transform:translateY(-24px)}50%{transform:translateY(-48px)}}"
FLAME = "@keyframes flame{0%{transform:none}34%{transform:translateX(-32px)}67%{transform:translateX(-64px)}}.flame{animation:flame .6s step-end infinite}"


def street():
    w, h, top, t, cam = 320, 158, 12, 34, 1180
    css = WAG + FLAME + f"""
.world{{animation:world {t}s linear infinite}}@keyframes world{{0%,2%{{transform:none}}88%,100%{{transform:translateX(-{cam}px)}}}}
.sky{{animation:sky {t}s linear infinite}}@keyframes sky{{0%,2%{{transform:none}}88%,100%{{transform:translateX(-177px)}}}}
.dusk{{opacity:0;animation:dusk {t}s linear infinite}}@keyframes dusk{{0%,16%{{opacity:0}}34%,100%{{opacity:1}}}}
.night{{opacity:0;animation:night {t}s linear infinite}}@keyframes night{{0%,36%{{opacity:0}}44%,100%{{opacity:1}}}}
.go{{animation:go {t}s step-end infinite}}@keyframes go{{0%{{opacity:0}}2%{{opacity:1}}88%{{opacity:0}}}}
.stay{{animation:stay {t}s step-end infinite}}@keyframes stay{{0%{{opacity:1}}2%{{opacity:0}}88%{{opacity:1}}}}.go{{opacity:0}}
.dev{{animation:dev .6s step-end infinite}}@keyframes dev{{0%{{transform:translateX(-24px)}}25%{{transform:none}}50%{{transform:translateX(-48px)}}75%{{transform:none}}}}
.dog{{animation:dog .4s step-end infinite}}@keyframes dog{{0%{{transform:translateX(-34px)}}25%{{transform:none}}50%{{transform:translateX(-68px)}}75%{{transform:none}}}}
.dogwag{{animation:dw .4s step-end infinite}}@keyframes dw{{50%{{transform:translateX(-102px)}}}}
.steam{{animation:steam .9s step-end infinite}}@keyframes steam{{34%{{transform:translateX(-12px)}}67%{{transform:translateX(-24px)}}}}
.fade{{opacity:0;animation:fade {t}s linear infinite}}@keyframes fade{{0%{{opacity:1}}2%,97.5%{{opacity:0}}100%{{opacity:1}}}}
.l{{opacity:0;animation:l 12s step-end infinite}}.l1{{opacity:1}}@keyframes l{{0%{{opacity:1}}33.33%,100%{{opacity:0}}}}"""
    for i in range(5): css += f".w{i}{{animation:wag .4s step-end {-i*.13:.2f}s infinite}}"
    def sky(n):
        im = art(n); return f'<g class="sky">{im}/><g transform="translate(299.5 0)">{im}/></g></g>'
    dogs = "".join(sprite(dogs_img, x-13, 130, 26, 24, f"w{i}").replace("<image", f'<g transform="translate({-i*26} 0)"><image').replace("/></svg>", "/></g></svg>") for i, x in enumerate(DOGS))
    dev, dog = art("dev-sheet"), art("dog-sheet")
    lines = ["Full-stack developer in Karachi", "I build web apps and put them live", "Open to jobs and freelance work"]
    body = (f'<g transform="translate(0 {-top})">{sky("sky-day")}<g class="dusk">{sky("sky-dusk")}</g><g class="night">{sky("sky-night")}</g>'
            f'<g class="world">{art("street-day")}/>{sprite(art("fire-day"),1394,124,32,32,"flame")}'
            f'<g class="night">{art("street-night")}/>{sprite(fire,1394,124,32,32,"flame")}</g>'
            f'{sprite(art("steam"),226,101,12,22,"steam")}{signs}{dogs}</g>'
            f'<g class="go">{sprite(dog,113,136,34,26,"dog")}{sprite(dev,158,124,24,38,"dev")}</g>'
            f'<g class="stay">{sprite(dog,113,136,34,26,"dogwag")}{sprite(dev,158,124,24,38,"")}</g></g>'
            + board(8, 8, 136, 36) + f'<text x="14" y="27" font-size="22" fill="{PLUM}">Dev Das</text>'
            + "".join(f'<text class="l l{i+1}" style="animation-delay:{i*4}s" x="14" y="38" font-size="9.5" fill="{RED}">{s}</text>' for i, s in enumerate(lines))
            + f'<rect class="fade" width="{w}" height="{h}" fill="{PLUM}"/>')
    save("street", w, h, css, body, "Pixel art: Dev and a street dog walk past shops from Umerkot to a campfire in Karachi")


def shops():
    w, h, top = 136, 128, 36
    for i, (n, x, y) in enumerate(SIGNS + [("All my projects", 985, 84)]):
        x0 = x - w // 2
        box = (x0, top, x0 + w, top + h)
        css = WAG + ".w{animation:wag .4s step-end infinite}" + f"""
.n{{animation:n 7s linear {i*.5}s infinite}}@keyframes n{{0%,8%{{opacity:0}}9%{{opacity:1}}10%{{opacity:0}}12%{{opacity:1}}13%{{opacity:.2}}15%,92%{{opacity:1}}100%{{opacity:0}}}}"""
        dog = sprite(dogs_img, 100, 130 - top, 26, 24, "w").replace("<image", f'<g transform="translate({-(i%5)*26} 0)"><image').replace("/></svg>", "/></g></svg>")
        body = (f'{art("sky-dusk",3,(0,top,w,top+h))}/>{art("street-day",3,box)}/>'
                f'<g class="n">{art("sky-night",3,(0,top,w,top+h))}/>{art("street-night",3,box)}/></g>'
                f'<text x="{w/2}" y="{y-3-top}" font-size="11" text-anchor="middle" fill="{CREAM}">{n}</text>{dog}')
        if i == 5:  # The truck has no sign of its own
            body = body.replace(f'<text x="{w/2}"', board(w/2 - 36, y - 15 - top, 72, 16) + f'<text x="{w/2}"').replace(f'text-anchor="middle" fill="{CREAM}"', f'text-anchor="middle" fill="{PLUM}"')
        save("shop-" + n.split()[0].lower() if n != "Al Lateef Shinwari" else "shop-shinwari", w, h, css, body, f"Pixel art shop for {n}")


def ticker():
    w, h = 320, 34
    words = ["React", "Next.js", "TypeScript", "Tailwind CSS", "Node.js", "Express", "Supabase", "Laravel", "MySQL", "Groq", "Gemini", "Stripe", "Playwright", "Cypress", "Vercel"]
    cols = [GOLD, CREAM, "#F4A86A"]
    row = "".join(f'<tspan fill="{cols[i%3]}">{s}</tspan><tspan fill="{RED}" dx="6">&#8226;</tspan><tspan dx="6"> </tspan>' for i, s in enumerate(words))
    L = 1120  # textLength pins the row, so the loop has no jump
    css = (f".t{{animation:t 26s linear infinite}}@keyframes t{{to{{transform:translateX(-{L}px)}}}}"
           ".a{animation:b .8s step-end infinite}.b{animation:b .8s step-end -.4s infinite}@keyframes b{0%{opacity:1}50%{opacity:.25}}")
    bulbs = "".join(f'<rect class="{"ab"[k%2]}" x="{x}" y="{y}" width="3" height="3" fill="{GOLD}"/>' for y in (2, h-5) for k, x in enumerate(range(5, w-4, 9)))
    txt = "".join(f'<text x="{dx}" y="23" font-size="17" textLength="{L}" lengthAdjust="spacing" xml:space="preserve">{row}</text>' for dx in (8, 8 + L))
    body = (f'<rect width="{w}" height="{h}" fill="#5A2323"/><rect x="4" y="7" width="{w-8}" height="{h-14}" fill="#1E1120"/>{bulbs}'
            f'<svg x="4" y="0" width="{w-8}" height="{h}" overflow="hidden"><g class="t">{txt}</g></svg>')
    save("stack", w, h, css, body, "Cinema sign scrolling through: " + ", ".join(words))


def calendar():
    query = '{user(login:"devd-328"){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": query}).encode(),
                                 {"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)
    if data.get("errors"): raise SystemExit(data["errors"])  # Stops here, so the last good city stays
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def city():
    cal = calendar()
    weeks = [[d["contributionCount"] for d in k["contributionDays"]] for k in cal["weeks"][-53:]]
    w, h, ground, rnd = 320, 120, 104, random.Random(3)
    css = (".on{animation:on 16s step-end infinite}@keyframes on{0%{opacity:0}6%{opacity:1}94%{opacity:0}}"
           ".run{animation:run 16s linear infinite}@keyframes run{0%{transform:translateX(-36px)}34%,100%{transform:translateX(330px)}}"
           ".dog{animation:dog .4s step-end infinite}@keyframes dog{0%{transform:translateX(-34px)}25%{transform:none}50%{transform:translateX(-68px)}75%{transform:none}}")
    b = f'{art("sky-night",3,(0,0,300,120))}/><g transform="translate(300 0)">{art("sky-night",3,(0,0,20,120))}/></g>'
    for i, days in enumerate(weeks):
        x, total = 1 + i * 6, sum(days)
        floors = 4 + round(1.15 * math.log2(total + 1))
        H = floors * 5 + 3
        b += f'<path fill="{["#4B2347","#5A2B4E","#43204A"][i%3]}" d="M{x} {ground-H}h6v{H}h-6z"/><path fill="#2A1530" d="M{x} {ground-H}h6v1h-6z"/>'
        spots = [(x + 1 + 2.5 * c, ground - H + 3 + 5 * f) for f in range(floors) for c in (0, 1)]
        rnd.shuffle(spots)
        lit = [d for d in days if d]
        b += "".join(f'<rect x="{a}" y="{y}" width="1.5" height="2" fill="#2A1530"/>' for a, y in spots)
        if lit:
            b += f'<g class="on" style="animation-delay:{i*.1:.1f}s">' + "".join(
                f'<rect x="{a}" y="{y}" width="1.5" height="2" fill="{CREAM if d > 9 else GOLD if d > 3 else "#D98B4A"}"/>' for d, (a, y) in zip(lit, spots)) + "</g>"
    b += f'<rect y="{ground}" width="{w}" height="16" fill="#4A2C40"/><rect y="{ground}" width="{w}" height="1" fill="#2A1530"/>'
    b += f'<g class="run">{sprite(art("dog-sheet"),0,92,34,26,"dog")}</g>'
    b += f'<text class="h" x="8" y="21" font-size="17" fill="{CREAM}">{cal["totalContributions"]} contributions in the last year</text>'
    b += f'<text class="h" x="8" y="33" font-size="10" fill="{GOLD}">One building a week. One lit window for each active day.</text>'
    save("city", w, h, css, b, f'{cal["totalContributions"]} contributions in the last year, drawn as a city at night')


def campfire():
    x0, y0, w, h = 138, 14, 320, 130
    box = (x0, y0, x0 + w, y0 + h)
    css = ("@keyframes f2{0%{opacity:0}34%{opacity:1}67%{opacity:0}}@keyframes f3{0%{opacity:0}67%{opacity:1}}.f2{opacity:0;animation:f2 .6s step-end infinite}.f3{opacity:0;animation:f3 .6s step-end infinite}"
           ".s{animation:s 4s linear infinite;opacity:0}@keyframes s{0%{transform:none;opacity:1}80%{opacity:.7}100%{transform:translate(7px,-52px);opacity:0}}"
           ".k{animation:k 1.4s step-end infinite}@keyframes k{50%{transform:translateY(1.5px)}}")
    sparks = "".join(f'<rect class="s" style="animation-delay:{-k*.55:.2f}s" x="{138+k*37%17}" y="{88-k%3*3}" width="1" height="1" fill="{GOLD if k%2 else "#F4A86A"}"/>' for k in range(7))
    body = (f'{art("campfire",4,box)}/><g class="f2">{art("campfire-2",4,box)}/></g><g class="f3">{art("campfire-3",4,box)}/></g>{sparks}'
            f'<text class="h" x="160" y="29" font-size="24" text-anchor="middle" fill="{CREAM}">Come sit by the fire</text>'
            f'<text class="h" x="160" y="42" font-size="11" text-anchor="middle" fill="{GOLD}">Hiring, or have something you want built?</text>'
            f'<g class="k">{board(133, 50, 54, 14, RED)}<text x="160" y="60.5" font-size="11" text-anchor="middle" fill="#fff">Contact me</text></g>')
    save("campfire", w, h, css, body, "Dev drinking tea by a campfire while the dog sleeps. Contact me")


if sys.argv[1:] == ["city"]:
    city()
else:
    street(); shops(); ticker(); campfire()
