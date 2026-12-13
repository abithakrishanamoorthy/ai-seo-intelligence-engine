"""Writes two fictional tea shops. The target (BrewLeaf) has deliberately seeded SEO faults.

Run: python generate.py      Serve: python serve.py  (target :8001, competitor :8002)
"""
from pathlib import Path

ROOT = Path(__file__).parent


def page(site, path, title, description, h1, sections, links, extra_head="", extra_body=""):
    nav = " ".join(f'<a href="{href}">{text}</a>' for href, text in links)
    head = f"<title>{title}</title>"
    if description:
        head += f'<meta name="description" content="{description}">'
    body = f"<h1>{h1}</h1>" if h1 else ""
    body += "".join(f"<h2>{h}</h2><p>{p}</p>" for h, p in sections)
    target = ROOT / site / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">{head}{extra_head}</head>'
                      f"<body><nav>{nav}</nav><main>{body}{extra_body}</main></body></html>", encoding="utf-8")


def site_files(name, port, paths, disallow=""):
    (ROOT / name / "robots.txt").write_text(
        f"User-agent: *\nDisallow: {disallow}\nSitemap: http://localhost:{port}/sitemap.xml\n", encoding="utf-8")
    urls = "".join(f"<url><loc>http://localhost:{port}/{p}</loc></url>" for p in paths)
    (ROOT / name / "sitemap.xml").write_text(
        f'<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>',
        encoding="utf-8")


GREEN = [
    ("What is green tea", "Green tea is made from leaves that are heated soon after picking, which stops oxidation. "
     "This keeps the colour bright and the flavour fresh and grassy. Our green tea comes from small gardens and is "
     "packed within a few weeks of harvest so the leaves stay lively in the cup."),
    ("How to brew green tea", "Use water at about 80 degrees rather than boiling water. Steep one teaspoon of leaves "
     "for two minutes. Green tea turns bitter when the water is too hot or the leaves sit too long, so taste early "
     "and pour every drop out of the pot."),
    ("Choosing loose leaf green tea", "Loose leaf green tea has whole leaves that unfurl slowly and can be steeped "
     "several times. Sencha is brisk and vegetal, while dragonwell is soft and nutty."),
]
BLACK = [
    ("Our black tea range", "Black tea is fully oxidised, giving a dark liquor and a malty taste. Assam is strong "
     "enough for milk, Darjeeling is light and floral, and Ceylon is bright and clean. Each black tea is sold loose "
     "in resealable bags so you can buy the amount you actually drink."),
    ("Brewing black tea", "Boiling water suits black tea. Steep for three to four minutes, then add milk or lemon "
     "if you like. A warmed pot keeps the flavour round and stops the cup cooling too fast."),
]


def build_target():
    nav = [("/", "Home"), ("/green-tea.html", "Green tea"), ("/black-tea.html", "Black tea"),
           ("/about.html", "About")]
    home = nav + [("/offers.html", "Offers"), ("/old-catalogue.html", "Catalogue"), ("/private/stock.html", "Stock")]
    page("target", "index.html", "BrewLeaf Tea Shop - Loose Leaf Green and Black Tea",
         "BrewLeaf sells loose leaf green tea and black tea from small gardens, with simple brewing advice.",
         "Loose leaf tea from small gardens",
         [("Fresh tea, clearly described", "BrewLeaf is a small tea shop selling loose leaf green tea and black tea. "
           "We describe how each tea tastes and how to brew it, so you can pick a tea you will enjoy. New harvests "
           "arrive through the spring and autumn and we rotate stock often."),
          ("What we sell", "Browse our green tea for fresh, grassy cups or our black tea for rich, malty mornings. "
           "Every order is packed by hand and posted in recyclable packaging with brewing notes included.")],
         home, extra_body='<img src="/shop.jpg"><img src="/leaves.jpg" alt="Loose tea leaves on a tray">')
    page("target", "green-tea.html", "BrewLeaf Tea", None, "Green tea", GREEN, nav)
    page("target", "black-tea.html", "BrewLeaf Tea", "Black tea.", "Black tea", BLACK, nav)
    # no H1 and a heading level jump
    page("target", "about.html", "About BrewLeaf and the people behind the shop",
         "Who runs BrewLeaf, how we choose gardens and how to get in touch with our small team.", None, [], nav,
         extra_body="<h2>Our story</h2><p>BrewLeaf started as a market stall run by two friends who wanted better "
                    "tea.</p><h4>Contact</h4><p>Write to us through the shop.</p>")
    page("target", "offers.html", "Seasonal offers and discounts at BrewLeaf tea",
         "Current seasonal offers on BrewLeaf loose leaf teas, updated at the start of each month.",
         "Seasonal offers", [("This month", "Check back soon.")], nav,
         extra_head='<meta name="robots" content="noindex">')
    # orphan: listed in the sitemap but never linked
    page("target", "gift-boxes.html", "Tea gift boxes for every occasion | BrewLeaf",
         "Hand packed tea gift boxes with a choice of loose leaf teas and a printed brewing card.",
         "Tea gift boxes",
         [("Gift sets", "Each tea gift box holds four loose leaf teas and a brewing card. It suits birthdays and "
           "housewarmings, and we can add a handwritten note at no cost.")], nav)
    page("target", "private/stock.html", "Internal stock list for BrewLeaf staff", "Stock.", "Stock", [], nav)
    site_files("target", 8001, ["", "green-tea.html", "black-tea.html", "about.html", "gift-boxes.html"], "/private/")


def build_competitor():
    topics = {
        "green-tea.html": ("Buy Loose Leaf Green Tea Online | Steepwell", "Green tea",
                           [("Buy green tea online", "Order loose leaf green tea online with free delivery over a "
                             "small minimum. Sencha, dragonwell and jasmine green tea are all in stock."),
                            ("Green tea health benefits", "Green tea contains catechins and a modest amount of "
                             "caffeine. Many people drink it for calm focus through the afternoon.")]),
        "matcha.html": ("Ceremonial Matcha Powder and How to Whisk It | Steepwell", "Matcha powder",
                        [("Buy ceremonial matcha powder", "Ceremonial grade matcha powder is stone ground from shaded "
                          "green leaves. Order a tin online and we ship it sealed."),
                         ("How to make a matcha latte", "Sift half a teaspoon of matcha, whisk it with a little warm "
                          "water until smooth, then top with steamed milk for a matcha latte."),
                         ("Matcha whisk and bowl set", "A bamboo matcha whisk breaks up clumps and builds foam. The "
                          "matcha set includes a whisk, scoop and bowl.")]),
        "oolong.html": ("Oolong Tea Guide: Types, Taste and Brewing | Steepwell", "Oolong tea guide",
                        [("What is oolong tea", "Oolong tea is partly oxidised, sitting between green and black tea. "
                          "Flavours run from floral and creamy to roasted and dark."),
                         ("How to brew oolong tea", "Brew oolong with water near 90 degrees and short repeated "
                          "steeps. Rolled leaves open over several infusions.")]),
        "teapots.html": ("Best Teapots Compared: Cast Iron, Glass and Clay | Steepwell", "Best teapots compared",
                         [("Cast iron teapot review", "A cast iron teapot holds heat well and suits black tea. It is "
                           "heavy and needs drying after use."),
                          ("Glass teapot with infuser", "A glass teapot with infuser lets you watch loose leaves open "
                           "and is easy to clean. It is the best teapot for green tea.")]),
        "subscription.html": ("Monthly Tea Subscription Box Delivered | Steepwell", "Monthly tea subscription box",
                              [("Subscribe to a tea box", "Our monthly tea subscription box delivers three loose leaf "
                                "teas with tasting notes. Pause or cancel the subscription at any time.")]),
    }
    nav = [("/", "Home")] + [(f"/{p}", v[1]) for p, v in topics.items()]
    page("competitor", "index.html", "Steepwell Tea Co - Matcha, Oolong and Teaware",
         "Steepwell sells matcha, oolong, green tea and teaware online with a monthly subscription box.",
         "Steepwell Tea Co",
         [("Tea and teaware", "Shop matcha powder, oolong tea, green tea and teapots, or join the monthly tea "
           "subscription box. Our guides explain brewing in plain language.")], nav)
    for path, (title, h1, sections) in topics.items():
        page("competitor", path, title, f"{h1} from Steepwell: what it is, how to use it and where to order it.",
             h1, sections, nav)
    site_files("competitor", 8002, [""] + list(topics))


if __name__ == "__main__":
    build_target()
    build_competitor()
    print("Demo sites written.")
