# L2Nyx: the Nyx Book panel. The Nyx Book item (5588) and every "_nyx" bypass land here,
# anywhere in the world, with npc = None.
from com.l2jfree.gameserver.datatables import SkillTable
from com.l2jfree.gameserver.model.nyx import NyxBuffs
from com.l2jfree.gameserver.datatables import MultisellTable
from com.l2jfree.gameserver.model.zone import L2Zone
from com.l2jfree.gameserver.model.quest.jython import QuestJython as JQuest

qn = "9101_NyxPanel"
BUFFER_QN = "9100_NyxBuffer"

# name: (x, y, z)
TELEPORTS = [
 ("Giran", 83400, 147943, -3404),
 ("Aden", 146331, 25762, -2018),
 ("Goddard", 147928, -55273, -2734),
 ("Rune", 43799, -47727, -798),
 ("Oren", 82956, 53162, -1495),
 ("Dion", 15670, 142983, -2705),
 ("Heine", 111409, 219364, -3545),
 ("Hunters Village", 116819, 76994, -2714),
 ("Forge of the Gods", 169178, -116244, -2421),
 ("Cemetery", 172136, 20325, -3326),
 ("Ruins of Despair", -20057, 137618, -3897),
 ("Gludin Village", -80826, 149775, -3043),
 ("Orc Village", -44836, -112524, -235),
 ("Cave of Trials", 17776, 108288, -9056),
]

# Every town and newbie village with the hunting grounds around it, from the gatekeeper lists: (town, (x, y, z), [(area, x, y, z)])
TOWNS = [
 ('Talking Island', (-84318, 244579, -3730), [
   ('Elven Ruins', -113329, 235327, -3653),
   ('Singing Waterfall', -107456, 242669, -3493),
   ('Talking Island, Western Territory (Northern Area)', -101294, 212553, -3093),
   ('Obelisk of Victory', -99678, 237562, -3567),
   ('Center of the Elven Ruins', 49315, 248452, -5960),
 ]),
 ('Elven Village', (46934, 51467, -2977), [
   ('Elven Forest', 21362, 51122, -3688),
   ('Elven Fortress', 29294, 74968, -3776),
   ('Neutral Zone', -10674, 75550, -3597),
   ('The Center of the Neutral Zone', -18415, 85624, -3680),
 ]),
 ('Dark Elven Village', (9745, 15606, -4574), [
   ('Dark Forest', -22224, 14168, -3232),
   ('Swampland', -30777, 49750, -3552),
   ('Spider Nest', -56532, 78321, -2960),
   ('Neutral Zone', -23520, 68688, -3640),
   ('School of Dark Arts', -49185, 49441, -5912),
 ]),
 ('Orc Village', (-44836, -112524, -235), [
   ('Immortal Plateau, Southern Region', -17870, -90980, -2528),
   ('The Immortal Plateau', -8804, -114748, -3088),
   ('Cave of Trials', 9340, -112509, -2536),
   ('Frozen Waterfall', 7603, -138871, -920),
   ('Immortal Plateau, Northern Region', -25309, -131569, -680),
 ]),
 ('Dwarven Village', (115113, -178212, -901), [
   ('Mithril Mines', 171946, -173352, 3448),
   ('Abandoned Coal Mines', 139714, -177456, -1536),
   ('Eastern Mining Zone (Northeastern Shore)', 169008, -208272, -3504),
   ('Western Mining Zone (Central Shore)', 136910, -205082, -3664),
   ('The Center of the Mithril Mines', 175499, -181586, -904),
   ('The Center of the Abandoned Coal Mines', 144706, -173223, -1520),
 ]),
 ('Kamael Village', (-117251, 46771, 380), [
   ('Stronghold I', -122410, 73205, -2872),
   ('Stronghold II', -95540, 52150, -2024),
   ('Stronghold III', -85928, 37095, -2048),
   ('Isle of Souls Harbor', -74016, 51932, -3680),
 ]),
 ('Gludin Village', (-80826, 149775, -3043), [
   ('Langk Lizardman Dwelling', -45210, 202654, -3592),
   ('Windmill Hill', -68628, 162336, -3592),
   ('Fellmere Harvesting Grounds', -70387, 115501, -3472),
   ('Forgotten Temple', -52841, 190730, -3518),
   ('Orc Barracks', -89839, 105362, -3580),
   ('Windy Hill', -88525, 83379, -2864),
   ('Abandoned Camp', -46932, 140883, -2936),
   ('Wastelands', -16730, 209417, -3664),
   ('Red Rock Ridge', -42256, 198333, -2800),
   ('Center of the Forgotten Temple', -54026, 179504, -4640),
   ('Wastelands, Western Region', -47506, 179572, -3632),
 ]),
 ('Gludio', (-12672, 122776, -3116), [
   ('Ruins of Agony', -42504, 120046, -3519),
   ('Ruins of Despair', -20057, 137618, -3897),
   ('The Ant Nest', -9993, 176457, -4182),
   ('Windawood Manor', -23789, 169683, -3424),
   ('Evil Hunting Grounds', -6989, 109503, -3040),
 ]),
 ('Dion', (15670, 142983, -2705), [
   ('Cruma Marshlands', 5106, 126916, -3664),
   ('Cruma Tower', 17192, 114178, -3439),
   ('Fortress of Resistance', 46467, 126885, -3720),
   ('Plains of Dion', 630, 179184, -3720),
   ('Bee Hive', 20505, 189036, -3344),
   ('Tanor Canyon', 58316, 163851, -2816),
   ('Execution Grounds', 50568, 152408, -2656),
   ('The Center of the Cruma Marshlands', 5941, 125455, -3640),
   ('Cruma Tower - First Floor', 17718, 117315, -12064),
   ('Cruma Tower - Second Floor', 17728, 110325, -9312),
 ]),
 ('Giran', (83400, 147943, -3404), [
   ('Giran Harbor', 47942, 186764, -3485),
   ('Hardins Private Academy', 105918, 109759, -3207),
   ('Dragon Valley', 73024, 118485, -3688),
   ('Antharas Lair', 132828, 114421, -3725),
   ('Devils Isle', 43408, 206881, -3752),
   ('Brekas Stronghold', 79798, 130624, -3677),
   ('Gorgon Flower Garden', 113553, 134813, -3640),
   ('Antharas Lair - Magic Force Field Bridge', 116425, 109898, -3424),
   ('The Heart of Antharas Lair', 154396, 121235, -3808),
   ('The Center of Dragon Valley', 122824, 110836, -3720),
 ]),
 ('Oren', (82956, 53162, -1495), [
   ('Ivory Tower', 85348, 16142, -3699),
   ('Hardins Private Academy', 105918, 109759, -3207),
   ('Skyshadow Meadow', 82764, 61145, -3502),
   ('Plains of the Lizardmen', 87252, 85514, -3056),
   ('Outlaw Forest', 85995, -2433, -3528),
   ('Sea of Spores', 64328, 26803, -3768),
   ('Forest of Evil', 93218, 16969, -3904),
   ('Timak Outpost', 67097, 68815, -3648),
   ('Altar of Rites', -44566, 77508, -3736),
 ]),
 ('Hunters Village', (116819, 76994, -2714), [
   ('Hardins Private Academy', 105918, 109759, -3207),
   ('Enchanted Valley, Southern Region', 124904, 61992, -3920),
   ('Enchanted Valley, Northern Region', 104426, 33746, -3800),
   ('Forest of Mirrors', 142065, 81300, -3000),
   ('The Center of the Forest of Mirrors', 166080, 75574, -2992),
   ('The Center of the Enchanted Valley', 114674, 44150, -3376),
 ]),
 ('Aden', (146331, 25762, -2018), [
   ('Forsaken Plains', 168217, 37990, -4072),
   ('Seal of Shilen', 184742, 19745, -3168),
   ('Forest of Mirrors', 142065, 81300, -3000),
   ('Blazing Swamp', 155310, -16339, -3320),
   ('Fields of Massacre', 183543, -14974, -2776),
   ('Ancient Battleground', 106517, -2871, -3416),
   ('Silent Valley', 170838, 55776, -5280),
   ('Tower of Insolence', 114649, 11115, -5120),
   ('Entrance to The Giants Cave', 174528, 52683, -4369),
   ('Plains of Glory', 135756, 19557, -3424),
   ('War-Torn Plains', 156898, 11217, -4032),
   ('Tower of Insolence, 3rd Floor', 110848, 16154, -2120),
   ('Tower of Insolence, 5th Floor', 118404, 15988, 832),
   ('Tower of Insolence, 7th Floor', 115064, 12181, 2960),
   ('Tower of Insolence, 10th Floor', 118525, 16455, 5984),
   ('Tower of Insolence, 13th Floor', 115384, 16820, 9000),
   ('Anghel Waterfall', 166182, 91560, -3168),
 ]),
 ('Heine', (111409, 219364, -3545), [
   ('Giran Harbor', 47942, 186764, -3485),
   ('Field of Silence', 82684, 183551, -3597),
   ('Field of Whispers', 91186, 217104, -3649),
   ('Alligator Island', 115583, 192261, -3488),
   ('Garden of Eva', 86006, 231069, -3600),
   ('Field of Silence (Western Section)', 69748, 186111, -2872),
   ('Field of Whispers (Eastern Section)', 97786, 209303, -3040),
   ('The Center of Alligator Island', 113708, 178387, -3232),
   ('Inside the Garden of Eva', 82693, 242220, -6712),
 ]),
 ('Goddard', (147928, -55273, -2734), [
   ('Varka Silenos Stronghold', 125543, -40953, -3724),
   ('Ketra Orc Outpost', 146954, -67390, -3660),
   ('Hot Springs', 149594, -112698, -2065),
   ('Wall of Argos', 165054, -47861, -3560),
   ('Monastery of Silence', 106414, -87799, -2920),
   ('Devils Pass', 106349, -61870, -2904),
   ('Garden of Beasts', 132997, -60608, -2960),
   ('Four Sepulchers', 178127, -84435, -7216),
   ('Imperial Tomb', 186699, -75915, -2824),
   ('Forge of the Gods, entrance', 169018, -116303, -2432),
   ('Forge of the Gods, lower level', 179887, -111241, -5824),
 ]),
 ('Rune', (43799, -47727, -798), [
   ('Wild Beast Pastures', 57059, -82976, -2847),
   ('Valley of Saints', 67992, -72012, -3748),
   ('Forest of the Dead', 52112, -53939, -3159),
   ('Swamp of Screams', 70006, -49902, -3251),
   ('Monastery of Silence', 123743, -75032, -2902),
   ('The Center of the Forest of the Dead', 54425, -41692, -3072),
   ('The Center of the Valley of Saints', 84092, -80084, -3504),
   ('Stakato Nest', 88969, -45307, -2104),
 ]),
 ('Schuttgart', (87386, -143246, -1293), [
   ('Den of Evil', 68693, -110438, -1904),
   ('Plunderous Plains', 111965, -154172, -1528),
   ('Frozen Labyrinth', 113903, -108752, -848),
   ('Crypts of Disgrace', 47692, -115745, -3744),
   ('Pavel Ruins', 91280, -117152, -3928),
   ('Frost Lake', 107577, -122392, -3632),
   ('Sky Wagon Relic', 121618, -141554, -1496),
 ]),
]

# Sections of the teleport window, like the L2Morpheus teleportation service: (title, [teleport indexes])
TELEPORT_SECTIONS = [
 ("Main Town", [0]),
 ("Farming Zones", [9, 10, 13]),
 ("Newbie PvP Area", [12]),
 ("PvP Areas", [7, 11]),
]

# Same buffs and levels as the Nyx Prophet.
FIGHTER_PACK = [(1204,2),(1040,3),(1035,4),(1045,6),(1068,3),(1077,3),(1086,2),(1240,3),(1242,3),(1243,6),
                (1268,4),(1062,2),(1036,2),(1388,3),(1389,3),(271,1),(272,1),(274,1),(275,1),(276,1),(310,1),
                (264,1),(267,1),(268,1),(269,1),(304,1),(349,1),(364,1),(1363,1),(1356,1),(1323,1)]
MAGE_PACK    = [(1204,2),(1040,3),(1035,4),(1048,6),(1036,2),(1059,3),(1085,3),(1303,2),(1078,6),(1389,3),
                (1397,3),(273,1),(276,1),(277,1),(264,1),(267,1),(268,1),(304,1),(349,1),(363,1),(1413,1),
                (1355,1),(1323,1)]
LEVELS = {}
for skillId, level in FIGHTER_PACK + MAGE_PACK : LEVELS[skillId] = level
# Buffs the Nyx Prophet's scheme can hold, with the levels it gives them.
SCHEME_LEVELS = {1204:2,1040:3,1035:4,1045:6,1048:6,1068:3,1036:2,1077:3,1086:2,1240:3,1242:3,1243:6,1268:4,
   1062:2,1059:3,1085:3,1303:2,1078:6,1087:3,1388:3,1389:3,1397:3,1044:3,1257:3,271:1,272:1,273:1,274:1,275:1,
   276:1,277:1,309:1,310:1,311:1,307:1,365:1,264:1,265:1,266:1,267:1,268:1,269:1,270:1,304:1,305:1,306:1,308:1,
   349:1,363:1,364:1,1002:3,1006:3,1007:3,1009:3,1251:2,1252:3,1253:3,1284:3,1308:3,1309:3,1310:4,1362:1,1390:3,
   1391:3,1191:3,1189:3,1182:3,1033:3,1259:4,1392:3,1393:3,1352:1,1353:1,1363:1,1413:1,1356:1,1355:1,1357:1,1323:1}

SHOPS = [("PvP / Rare Items", 900001), ("Farm Rewards (Silver / Blue Eva)", 900002)]

# label: (red, green, blue)
COLORS = [("White", 255,255,255), ("Night Purple", 170,110,255), ("Blood Red", 255,60,60), ("Ice Blue", 90,200,255),
          ("Toxic Green", 120,255,90), ("Gold", 255,210,60), ("Pink", 255,120,200), ("Black Smoke", 120,120,120)]

TITLE = "L2Nyx All-In-One Panel"
DECO = "<img src=\"L2UI_CH3.herotower_deco\" width=256 height=32>"
BTN = "back=\"L2UI_ct1.button_df\" fore=\"L2UI_ct1.button_df\""

def frame(body) :
   return "<html><title>" + TITLE + "</title><body><center>" + DECO + "<br>" + body + "<br>" + DECO + "</center></body></html>"

def page(title, body) :
   return frame("<font color=\"LEVEL\">" + title + "</font><br><br>" + body + "<br><button value=\"Back\" action=\"bypass -h _nyx main\" width=120 height=24 " + BTN + ">")

def btn(event, text, width=230) :
   return "<button value=\"%s\" action=\"bypass -h _nyx %s\" width=%d height=25 %s>" % (text, event, width, BTN)

def bbs(bypass, text, width=230) :
   return "<button value=\"%s\" action=\"bypass %s\" width=%d height=25 %s>" % (text, bypass, width, BTN)

def row(*cells) :
   return "<table width=240><tr>" + "".join(["<td align=center>" + c + "</td>" for c in cells]) + "</tr></table>"

def button(event, text, width=230) :
   return row(btn(event, text, width))

def header(text) :
   return "<br1><font color=\"FFFFFF\">" + text + "</font><br1>"

def mainPage(player) :
   body  = "<font color=\"LEVEL\">" + TITLE + "</font><br1>"
   body += "<font color=\"808080\">Welcome, %s. The night is yours.</font><br><br>" % player.getName()
   body += row(btn("stats", "Stats", 112), bbs("_bbsnyx;cp", "Class Path", 112))
   body += row(btn("teleport", "Teleport"))
   body += row(btn("shop", "Shop"))
   body += row(btn("buffs", "Buffs"))
   body += row(bbs("_bbshome", "Community Board", 112), bbs("_bbsnyx;events", "Events", 112))
   body += row(btn("color", "Name Color (Custom)"))
   body += row(btn("col_reset", "Remove Name Color"))
   return frame(body)

def blocked(player, action) :
   if player.isDead() : return "You cannot %s while dead." % action
   if player.isInOlympiadMode() : return "You cannot %s during the Olympiad." % action
   if player.isInJail() : return "You cannot %s in jail." % action
   if player.getPvpFlag() != 0 : return "You cannot %s while flagged for PvP." % action
   if player.isInCombat() : return "You cannot %s while in combat." % action
   if player.getKarma() > 0 : return "Players with karma cannot %s." % action
   return None

def applyBuffs(player, pairs) :
   for skillId, level in pairs :
      skill = SkillTable.getInstance().getInfo(skillId, level)
      if skill : NyxBuffs.give(player, player, skill)

class Quest (JQuest) :

 def __init__(self,id,name,descr): JQuest.__init__(self,id,name,descr)

 def onAdvEvent (self,event,npc,player) :
    if not player : return
    if event == "main" : return mainPage(player)

    if event == "buffs" :
       body = button("buff_fighter", "Fighter Pack") + button("buff_mage", "Mage Pack") + button("buff_scheme", "My Scheme (from the Nyx Prophet)")
       body += button("buff_heal", "Heal") + button("buff_cancel", "Remove Buffs")
       return page("Buffs", body)
    if event.startswith("buff_") :
       reason = blocked(player, "take buffs")
       if reason : return page("Buffs", reason)
       if event == "buff_fighter" : applyBuffs(player, FIGHTER_PACK)
       elif event == "buff_mage" : applyBuffs(player, MAGE_PACK)
       elif event == "buff_heal" :
          player.getStatus().setCurrentHpMp(player.getMaxHp(), player.getMaxMp())
          player.getStatus().setCurrentCp(player.getMaxCp())
       elif event == "buff_cancel" : player.stopAllEffects()
       elif event == "buff_scheme" :
          st = player.getQuestState(BUFFER_QN)
          saved = st and st.get("scheme")
          if not saved : return page("Buffs", "You have no scheme yet. Visit the Nyx Prophet in Giran, take the buffs you like and save them.")
          pairs = []
          for s in str(saved).split(",") :
             if s and int(s) in SCHEME_LEVELS : pairs.append((int(s), SCHEME_LEVELS[int(s)]))
          applyBuffs(player, pairs)
       return self.onAdvEvent("buffs", npc, player)

    if event == "teleport" :
       body = ""
       for title, indexes in TELEPORT_SECTIONS :
          body += header(title)
          # Short names fit three to a row; longer ones get two wider buttons so the text stays inside.
          longest = max([len(TELEPORTS[i][0]) for i in indexes])
          per, width = (3, 76) if longest <= 8 else (2, 115)
          for k in range(0, len(indexes), per) :
             cells = [btn("tp_%d" % i, TELEPORTS[i][0], width) for i in indexes[k:k+per]]
             body += row(*cells)
          body += "<br1>"
       # Towns: each opens its own page with the town and the areas around it
       body += header("Towns")
       for k in range(0, len(TOWNS), 2) :
          cells = [btn("town_%d" % i, TOWNS[i][0], 115) for i in range(k, min(k + 2, len(TOWNS)))]
          body += row(*cells)
       return frame("<font color=\"LEVEL\">L2Nyx Teleportation Service</font><br><br>" + body + "<br><button value=\"Back\" action=\"bypass -h _nyx main\" width=120 height=24 " + BTN + ">")
    if event.startswith("town_") :
       i = int(event[5:])
       if not (0 <= i < len(TOWNS)) : return None
       town, loc, areas = TOWNS[i]
       body = header(town) + row(btn("ta_%d_-1" % i, "Go to " + town, 230))
       if areas :
          body += "<br1>" + header("Areas around " + town)
          for j in range(len(areas)) :
             body += row(btn("ta_%d_%d" % (i, j), areas[j][0][:34], 230))
       return frame("<font color=\"LEVEL\">L2Nyx Teleportation Service</font><br><br>" + body + "<br><button value=\"Back\" action=\"bypass -h _nyx teleport\" width=120 height=24 " + BTN + ">")
    if event.startswith("ta_") :
       reason = blocked(player, "teleport")
       if reason : return page("Teleport", reason)
       parts = event[3:].split("_")
       i, j = int(parts[0]), int(parts[1])
       if 0 <= i < len(TOWNS) :
          town, loc, areas = TOWNS[i]
          if j == -1 : player.teleToLocation(loc[0], loc[1], loc[2])
          elif 0 <= j < len(areas) : player.teleToLocation(areas[j][1], areas[j][2], areas[j][3])
       return None
    if event.startswith("tp_") :
       reason = blocked(player, "teleport")
       if reason : return page("Teleport", reason)
       i = int(event[3:])
       if 0 <= i < len(TELEPORTS) :
          name, x, y, z = TELEPORTS[i]
          player.teleToLocation(x, y, z)
       return None

    if event == "shop" :
       body = ""
       for name, listId in SHOPS : body += button("ms_%d" % listId, name)
       return page("Shop", body)
    if event.startswith("ms_") :
       if not player.isInsideZone(L2Zone.FLAG_PEACE) : return page("Shop", "The shop opens only inside a town.")
       listId = int(event[3:])
       for name, shopId in SHOPS :
          if shopId == listId :
             player.setNyxBookMultisell(listId)
             MultisellTable.getInstance().separateAndSend(listId, player, 0, False, 0.0)
       return None

    if event == "color" :
       body = ""
       for i in range(len(COLORS)) : body += button("col_%d" % i, COLORS[i][0])
       return page("Name Color", body)
    if event == "col_reset" :
       player.getAppearance().setNameColor(255, 255, 255)
       player.broadcastUserInfo()
       return mainPage(player)
    if event.startswith("col_") :
       i = int(event[4:])
       if 0 <= i < len(COLORS) :
          label, r, g, b = COLORS[i]
          player.getAppearance().setNameColor(r, g, b)
          player.broadcastUserInfo()
       return self.onAdvEvent("color", npc, player)

    if event == "stats" :
       hours = player.getOnlineTime() / 3600
       body  = "Level: <font color=\"00FF00\">%d</font><br1>" % player.getLevel()
       body += "PvP kills: <font color=\"00FF00\">%d</font><br1>" % player.getPvpKills()
       body += "PK kills: <font color=\"FF5555\">%d</font><br1>" % player.getPkKills()
       body += "Time online: %d hours<br1>" % hours
       return page("My Stats", body)

    return mainPage(player)

QUEST = Quest(-1, qn, "custom")
