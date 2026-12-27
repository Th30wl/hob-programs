"""Constants: the dishes this hob knows and the pan temperature each one needs."""

CONF_LANGUAGE = "language"
LANGUAGE_AUTO = "auto"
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

MAX_MINUTES = 240

# Dish: pan temperature in °C, from the hob's own device description. Names are in the texts folder.
DISHES: dict[str, int] = {
    "friedeggsinbutter": 140,
    "friedeggsinoil": 180,
    "scrambledeggs": 140,
    "omelettes": 140,
    "steaksrare": 220,
    "steaksmedium": 200,
    "steakswelldone": 180,
    "ribeyerare": 200,
    "ribeyemedium": 180,
    "fillet": 180,
    "chop": 160,
    "escalope": 160,
    "escalopebreaded": 180,
    "vienneseschnitzel": 180,
    "stripsofmeat": 180,
    "skewers": 160,
    "poultrybreast": 160,
    "chickennuggetsfrozen": 180,
    "hamburgers": 160,
    "fryingmeatballs": 160,
    "mincedmeat": 180,
    "bacon": 160,
    "fryingrawsausages": 160,
    "fryingpreboiledsausages": 160,
    "fishfilletplain": 180,
    "fishfilletbreaded": 180,
    "fryingfishwhole": 160,
    "fishfingersfrozen": 180,
    "sardines": 180,
    "squid": 180,
    "prawns": 180,
    "mussels": 110,
    "frenchfriesmadefromrawpotatoes": 180,
    "fryingfrenchfriesfrozen": 200,
    "fryingpotatoesboiledintheirskin": 180,
    "potatopancakes": 200,
    "fryinggreenasparagus": 160,
    "mushrooms": 180,
    "peppers": 160,
    "garlic": 140,
    "onionrings": 180,
    "sauteingvegetablesinoil": 120,
    "tempuravegetables": 180,
    "tomatosaucewithvegetables": 120,
    "stirfriesfrozen": 160,
    "bechamelsauce": 110,
    "cheesesauce": 110,
    "creamsauce": 110,
    "reducingsauces": 110,
    "sweetsauces": 110,
    "meltingbutter": 70,
    "meltingcheese": 70,
    "meltingchocolate": 70,
    "fondue": 70,
    "pancakes": 180,
    "frenchtoast": 160,
    "toastingbread": 200,
    "fryingcroutons": 160,
    "toastingnuts": 180,
    "fryingcamembert": 180,
    "dumplings": 200,
    "springrollsfrozen": 180,
    "driedreadymeals": 110,
}
