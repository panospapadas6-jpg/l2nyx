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

# Sections of the teleport window, like the L2Morpheus teleportation service: (title, [teleport indexes])
TELEPORT_SECTIONS = [
 ("Main Town", [0]),
 ("Towns", [1, 2, 3, 4, 5, 6]),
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
       return frame("<font color=\"LEVEL\">L2Nyx Teleportation Service</font><br><br>" + body + "<br><button value=\"Back\" action=\"bypass -h _nyx main\" width=120 height=24 " + BTN + ">")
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
