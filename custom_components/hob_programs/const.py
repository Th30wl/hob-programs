"""Constants: the dishes this hob knows and the pan temperature each one needs."""

DOMAIN = "hob_programs"
SOURCE_DOMAIN = "homeconnect_ws"

DISH_PREFIX = "Cooking.Hob.Program.Dish.FryingSensor."
POWER_PROGRAM = "Cooking.Hob.Program.PowerLevelMode"
SENSOR_PROGRAM = "Cooking.Hob.Program.FryingSensorMode"

# Zones with a frying sensor. The two right-hand zones have none.
SENSOR_ZONES = (100, 120, 200)
ZONES = (100, 120, 200, 300, 400)
JOINED_LEFT = 120
LEFT_HALVES = (100, 200)

ZONE_NAMES = {
    100: "Prednja leva",
    120: "Cela leva",
    200: "Zadnja leva",
    300: "Zadnja desna",
    400: "Prednja desna",
}

MAX_MINUTES = 240

# key: (label, default temperature from the hob's own device description)
DISHES: dict[str, tuple[str, int]] = {
    "friedeggsinbutter": ("Jaja na oko (puter)", 140),
    "friedeggsinoil": ("Jaja na oko (ulje)", 180),
    "scrambledeggs": ("Kajgana", 140),
    "omelettes": ("Omlet", 140),
    "steaksrare": ("Biftek, krvav", 220),
    "steaksmedium": ("Biftek, srednje", 200),
    "steakswelldone": ("Biftek, dobro pečen", 180),
    "ribeyerare": ("Ribaj, krvav", 200),
    "ribeyemedium": ("Ribaj, srednje", 180),
    "fillet": ("File", 180),
    "chop": ("Kotlet", 160),
    "escalope": ("Šnicla", 160),
    "escalopebreaded": ("Pohovana šnicla", 180),
    "vienneseschnitzel": ("Bečka šnicla", 180),
    "stripsofmeat": ("Trakice mesa", 180),
    "skewers": ("Ražnjići", 160),
    "poultrybreast": ("Pileća prsa", 160),
    "chickennuggetsfrozen": ("Pileći medaljoni", 180),
    "hamburgers": ("Pljeskavice", 160),
    "fryingmeatballs": ("Ćufte", 160),
    "mincedmeat": ("Mleveno meso", 180),
    "bacon": ("Slanina", 160),
    "fryingrawsausages": ("Sveže kobasice", 160),
    "fryingpreboiledsausages": ("Barene kobasice", 160),
    "fishfilletplain": ("Riblji file", 180),
    "fishfilletbreaded": ("Pohovani riblji file", 180),
    "fryingfishwhole": ("Cela riba", 160),
    "fishfingersfrozen": ("Riblji štapići", 180),
    "sardines": ("Sardine", 180),
    "squid": ("Lignje", 180),
    "prawns": ("Škampi", 180),
    "mussels": ("Dagnje", 110),
    "frenchfriesmadefromrawpotatoes": ("Domaći pomfrit", 180),
    "fryingfrenchfriesfrozen": ("Smrznuti pomfrit", 200),
    "fryingpotatoesboiledintheirskin": ("Prženi kuvani krompir", 180),
    "potatopancakes": ("Uštipci od krompira", 200),
    "fryinggreenasparagus": ("Zelene špargle", 160),
    "mushrooms": ("Pečurke", 180),
    "peppers": ("Paprike", 160),
    "garlic": ("Beli luk", 140),
    "onionrings": ("Kolutovi luka", 180),
    "sauteingvegetablesinoil": ("Dinstano povrće", 120),
    "tempuravegetables": ("Povrće u tempuri", 180),
    "tomatosaucewithvegetables": ("Paradajz sos s povrćem", 120),
    "stirfriesfrozen": ("Smrznuto povrće (vok)", 160),
    "bechamelsauce": ("Bešamel", 110),
    "cheesesauce": ("Sos od sira", 110),
    "creamsauce": ("Sos od pavlake", 110),
    "reducingsauces": ("Ukuvavanje sosa", 110),
    "sweetsauces": ("Slatki sosevi", 110),
    "meltingbutter": ("Topljenje putera", 70),
    "meltingcheese": ("Topljenje sira", 70),
    "meltingchocolate": ("Topljenje čokolade", 70),
    "fondue": ("Fondi", 70),
    "pancakes": ("Palačinke", 180),
    "frenchtoast": ("Prženice", 160),
    "toastingbread": ("Tostiranje hleba", 200),
    "fryingcroutons": ("Krutoni", 160),
    "toastingnuts": ("Prženje orašastih plodova", 180),
    "fryingcamembert": ("Prženi kamamber", 180),
    "dumplings": ("Pržene knedle", 200),
    "springrollsfrozen": ("Prolećne rolnice", 180),
    "driedreadymeals": ("Gotova suva jela", 110),
}
