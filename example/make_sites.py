"""Draws the invented businesses used by demo.py. Nothing here is real: the names are made up,
the domains end in .example (reserved, can never exist), phone numbers and postcodes are zeros
and the "photos" are drawn by this script."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent / "sites"


def garden(path, seed, size=(1200, 800)):
    rnd = random.Random(seed)
    w, h = size
    img = Image.new("RGB", size)
    d = ImageDraw.Draw(img)
    horizon = int(h * rnd.uniform(0.3, 0.45))
    for y in range(h):
        if y < horizon:
            t = y / horizon
            d.line([(0, y), (w, y)], fill=(int(120 + 110 * t), int(170 + 60 * t), 235))
        else:
            t = (y - horizon) / (h - horizon)
            d.line([(0, y), (w, y)], fill=(int(95 - 50 * t), int(150 - 60 * t), int(60 - 25 * t)))
    for _ in range(260):
        x, y = rnd.randrange(w), rnd.randrange(horizon - 30, h)
        r = int(10 + 60 * (y - horizon + 30) / h)
        c = rnd.choice([(40, 90, 35), (70, 130, 50), (110, 160, 70), (190, 80, 90), (230, 190, 70), (150, 90, 160)])
        d.ellipse([x - r, y - r, x + r, y + r * 0.8], fill=tuple(max(0, min(255, v + rnd.randint(-25, 25))) for v in c))
    cx = w * rnd.uniform(0.3, 0.7)
    for i in range(14):
        t = i / 13
        y = horizon + (h - horizon) * t
        b = 30 + 160 * t
        x = cx + math.sin(t * 3 + seed) * 90
        d.rectangle([x - b / 2, y, x + b / 2, y + 12 + 30 * t], fill=(int(170 + 30 * t), 160, 145))
    noise = Image.effect_noise(size, 38).convert("RGB")
    Image.blend(img.filter(ImageFilter.GaussianBlur(1.2)), noise, 0.10).save(path, quality=80)


def logo(path):
    img = Image.new("RGB", (320, 110), "white")
    d = ImageDraw.Draw(img)
    d.ellipse([10, 15, 90, 95], fill=(38, 110, 60))
    d.line([(50, 88), (50, 40)], fill="white", width=5)
    d.line([(50, 62), (30, 44)], fill="white", width=4)
    d.line([(50, 54), (70, 36)], fill="white", width=4)
    d.text((105, 34), "GROENHOF", fill=(38, 110, 60), font_size=36)
    img.save(path)


def page(domain, name, html):
    p = HERE / domain / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(html.strip() + "\n", encoding="utf-8", newline="\n")


def main():
    # 1. a good prospect: outdated site, but with its own photos, logo and text
    d = "groenhof-tuinen.example"
    menu = '<a href="/">Home</a> | <a href="/diensten.html">Diensten</a> | <a href="/projecten.html">Projecten</a> | <a href="/contact.html">Contact</a>'
    foot = '<center><font size=1>Groenhof Tuinen, Voorbeeldweg 1, 0000 AA Voorbeeldstad, tel. 000-0000001, <a href="mailto:info@groenhof-tuinen.example">info@groenhof-tuinen.example</a> &copy; 2011</font></center>'
    page(d, "index.html", f"""
<html><head><title>Groenhof Tuinen</title><script src="/js/jquery-1.7.2.min.js"></script></head><body>
<table width="960"><tr><td><img src="/logo.png" class="logo"></td></tr></table>
<table width="960"><tr><td><nav>{menu}</nav></td></tr></table>
<table width="960"><tr><td><font size=4>Welkom</font>
<p>Groenhof Tuinen legt al jaren tuinen aan in en om Voorbeeldstad. We werken met een klein, vast team en denken graag mee over een tuin die bij u past.</p>
<img src="/img/voortuin.jpg"><img src="/img/achtertuin.jpg"><img src="/img/terras.jpg"><img src="/img/border.jpg">
<p>Vraag gerust een offerte aan.</p></td></tr></table>{foot}</body></html>""".replace("<nav>", "").replace("</nav>", ""))
    page(d, "diensten.html", f"<html><head><title>Diensten</title></head><body>{menu}<h2>Tuinaanleg</h2><h2>Bestrating</h2><h2>Tuinonderhoud</h2><h2>Snoeiwerk</h2>{foot}</body></html>")
    page(d, "projecten.html", f'<html><head><title>Projecten</title></head><body>{menu}<div><img src="/img/terras.jpg"><h3>Terras aan het water</h3></div><div><img src="/img/border.jpg"><h3>Bloemenborder</h3></div>{foot}</body></html>')
    page(d, "contact.html", f"<html><head><title>Contact</title></head><body>{menu}<p>Bel of mail ons.</p>{foot}</body></html>")
    (HERE / d / "img").mkdir(exist_ok=True)
    for i, n in enumerate(["voortuin", "achtertuin", "terras", "border"], 1):
        garden(HERE / d / "img" / f"{n}.jpg", i)
    logo(HERE / d / "logo.png")

    # 2. the incident of 23 December: no email on the site, but a script called "leaflet@1.7.1"
    d = "berkenpad-hoveniers.example"
    page(d, "index.html", """
<html><head><title>Berkenpad Hoveniers</title><script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script></head><body>
<center><font size=5>Berkenpad Hoveniers</font></center>
<p>Berkenpad Hoveniers verzorgt tuinen in Voorbeelddorp en omgeving. Van een nieuwe schutting tot het onderhoud van een grote tuin, wij komen graag langs.</p>
<img src="/img/tuin.jpg"><p>Voorbeeldlaan 2, 0000 BB Voorbeelddorp, tel. 000-0000002</p><font size=1>&copy; 2013</font></body></html>""")
    (HERE / d / "img").mkdir(exist_ok=True)
    garden(HERE / d / "img" / "tuin.jpg", 9)

    # 3. already received a mail earlier (in example/already-contacted.json)
    d = "lindelaan-groen.example"
    page(d, "index.html", """
<html><head><title>Lindelaan Groen</title></head><body><center><font size=5>Lindelaan Groen</font></center>
<p>Lindelaan Groen ontwerpt en onderhoudt tuinen voor particulieren en kleine bedrijven in Voorbeeldhaven, met aandacht voor planten die goed zijn voor vogels.</p>
<img src="/img/tuin.jpg"><p>Voorbeeldkade 3, 0000 CC Voorbeeldhaven, tel. 000-0000003, <a href="mailto:info@lindelaan-groen.example">info@lindelaan-groen.example</a></p><font size=1>&copy; 2014</font></body></html>""")
    (HERE / d / "img").mkdir(exist_ok=True)
    garden(HERE / d / "img" / "tuin.jpg", 21)

    # 4. too thin: outdated, but nothing of its own to build a demo from
    page("kaalgroen.example", "index.html", """
<html><head><title>Kaalgroen</title></head><body><center><font size=5>Kaalgroen</font></center>
<p>Voor al uw tuinwerk.</p><a href="mailto:info@kaalgroen.example">Mail ons</a><font size=1>&copy; 2010</font></body></html>""")

    # 5. a modern site: low score, so no mail
    page("moderntuin.example", "index.html", """
<!doctype html><html lang="nl"><head><meta charset="utf-8"><title>Moderntuin, hovenier in Voorbeeldstad</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Moderntuin legt tuinen aan en onderhoudt ze, in heel Voorbeeldstad.">
<link rel="canonical" href="https://moderntuin.example/"><meta property="og:title" content="Moderntuin">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"LocalBusiness","name":"Moderntuin"}</script></head>
<body><main><h1>Moderntuin</h1><p>Wij leggen tuinen aan en onderhouden ze het hele jaar door.</p>
<a href="mailto:info@moderntuin.example">info@moderntuin.example</a> <a href="/privacy">Privacy</a></main></body></html>""")

    # 6. tied to a site builder: not a prospect
    page("bouwpakket-tuinen.example", "index.html", """
<html><head><title>Bouwpakket Tuinen</title><script src="https://static.wixstatic.com/site.js"></script></head>
<body><p>Bouwpakket Tuinen helpt u met een tuin die u zelf kunt aanleggen, stap voor stap.</p>
<a href="mailto:info@bouwpakket-tuinen.example">info@bouwpakket-tuinen.example</a></body></html>""")

    # 7. the owner stopped
    page("oudeschuur-hoveniers.example", "index.html", """
<html><head><title>Oudeschuur Hoveniers</title></head><body><font size=4>Oudeschuur Hoveniers</font>
<p>Na 30 jaar gestopt. Bedankt voor alle jaren en het vertrouwen in ons bedrijf.</p>
<a href="mailto:info@oudeschuur-hoveniers.example">info@oudeschuur-hoveniers.example</a></body></html>""")

    # 8. opted out before: must never be contacted again (in example/administration.json)
    page("nooitmeer-tuinen.example", "index.html", """
<html><head><title>Nooitmeer Tuinen</title></head><body><center><font size=5>Nooitmeer Tuinen</font></center>
<p>Nooitmeer Tuinen werkt in Voorbeeldstad en is er voor klein en groot onderhoud, het hele jaar door en ook op zaterdag.</p>
<a href="mailto:info@nooitmeer-tuinen.example">info@nooitmeer-tuinen.example</a><font size=1>&copy; 2009</font></body></html>""")
    print("invented sites written to", HERE)


if __name__ == "__main__":
    main()
