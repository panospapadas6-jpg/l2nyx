# L2Nyx: Nyx Prophet, the buffer NPC.
# Ready packs for fighters and mages, buffs by category, heal, cancel,
# and one personal scheme per character that is kept between sessions.
from com.l2jfree.gameserver.datatables import SkillTable
from com.l2jfree.gameserver.model.nyx import NyxBuffs
from com.l2jfree.gameserver.model.quest import State
from com.l2jfree.gameserver.model.quest.jython import QuestJython as JQuest

qn = "9100_NyxBuffer"

NYX_PROPHET = 90001

# category: [ (skillId, level, name), ... ]
BUFFS = {
 "Prophet" : [
   (1204,2,"Wind Walk"),(1040,3,"Shield"),(1035,4,"Mental Shield"),(1045,6,"Bless the Body"),
   (1048,6,"Bless the Soul"),(1068,3,"Might"),(1036,2,"Magic Barrier"),(1077,3,"Focus"),
   (1086,2,"Haste"),(1240,3,"Guidance"),(1242,3,"Death Whisper"),(1243,6,"Bless Shield"),
   (1268,4,"Vampiric Rage"),(1062,2,"Berserker Spirit"),(1059,3,"Empower"),(1085,3,"Acumen"),
   (1303,2,"Wild Magic"),(1078,6,"Concentration"),(1087,3,"Agility"),(1388,3,"Greater Might"),
   (1389,3,"Greater Shield"),(1397,3,"Clarity"),(1044,3,"Regeneration"),(1257,3,"Decrease Weight")],
 "Dances" : [
   (271,1,"Dance of Warrior"),(272,1,"Dance of Inspiration"),(273,1,"Dance of Mystic"),
   (274,1,"Dance of Fire"),(275,1,"Dance of Fury"),(276,1,"Dance of Concentration"),
   (277,1,"Dance of Light"),(309,1,"Dance of Earth Guard"),(310,1,"Dance of Vampire"),
   (311,1,"Dance of Protection"),(307,1,"Dance of Aqua Guard"),(365,1,"Siren's Dance")],
 "Songs" : [
   (264,1,"Song of Earth"),(265,1,"Song of Life"),(266,1,"Song of Water"),(267,1,"Song of Warding"),
   (268,1,"Song of Wind"),(269,1,"Song of Hunter"),(270,1,"Song of Invocation"),(304,1,"Song of Vitality"),
   (305,1,"Song of Vengeance"),(306,1,"Song of Flame Guard"),(308,1,"Song of Storm Guard"),
   (349,1,"Song of Renewal"),(363,1,"Song of Meditation"),(364,1,"Song of Champion")],
 "Chants" : [
   (1002,3,"Flame Chant"),(1006,3,"Chant of Fire"),(1007,3,"Chant of Battle"),(1009,3,"Chant of Shielding"),
   (1251,2,"Chant of Fury"),(1252,3,"Chant of Evasion"),(1253,3,"Chant of Rage"),(1284,3,"Chant of Revenge"),
   (1308,3,"Chant of Predator"),(1309,3,"Chant of Eagle"),(1310,4,"Chant of Vampire"),
   (1362,1,"Chant of Spirit"),(1390,3,"War Chant"),(1391,3,"Earth Chant")],
 "Resists" : [
   (1191,3,"Resist Fire"),(1189,3,"Resist Wind"),(1182,3,"Resist Aqua"),(1033,3,"Resist Poison"),
   (1259,4,"Resist Shock"),(1392,3,"Holy Resistance"),(1393,3,"Unholy Resistance"),
   (1352,1,"Elemental Protection"),(1353,1,"Divine Protection")],
 "Special" : [
   (1363,1,"Chant of Victory"),(1413,1,"Magnus' Chant"),(1356,1,"Prophecy of Fire"),
   (1355,1,"Prophecy of Water"),(1357,1,"Prophecy of Wind"),(1323,1,"Noblesse Blessing")],
}
CATEGORIES = ["Prophet","Dances","Songs","Chants","Resists","Special"]

FIGHTER_PACK = [1204,1040,1035,1045,1068,1077,1086,1240,1242,1243,1268,1062,1036,1388,1389,
                271,272,274,275,276,310,264,267,268,269,304,349,364,1363,1356,1323]
MAGE_PACK    = [1204,1040,1035,1048,1036,1059,1085,1303,1078,1389,1397,
                273,276,277,264,267,268,304,349,363,1413,1355,1323]

LEVELS = {}
for cat in CATEGORIES :
   for skillId, level, name in BUFFS[cat] :
      LEVELS[skillId] = level

def canUse(player) :
   if player.isInOlympiadMode() : return "You cannot use the buffer during the Olympiad."
   if player.getPvpFlag() != 0 : return "You cannot use the buffer while you are flagged for PvP."
   if player.getKarma() > 0 : return "Players with karma cannot use the buffer."
   if player.isInCombat() : return "You cannot use the buffer while you are in combat."
   return None

def targets(player, forSummon) :
   if forSummon :
      pet = player.getPet()
      if pet : return [pet]
      return []
   return [player]

def buff(npc, target, skillId) :
   level = LEVELS.get(skillId)
   if not level : return
   skill = SkillTable.getInstance().getInfo(skillId, level)
   if skill : NyxBuffs.give(npc, target, skill)

def page(body) :
   return "<html><title>Nyx Prophet</title><body><center>" + body + "</center></body></html>"

def link(event, text, width=200) :
   return "<button value=\"%s\" action=\"bypass -h Quest %s %s\" width=%d height=21 back=\"L2UI_ct1.button_df\" fore=\"L2UI_ct1.button_df\"><br1>" % (text, qn, event, width)

def mainPage(forSummon) :
   prefix = forSummon and "s_" or ""
   toggle = forSummon and "main" or "main_summon"
   who = forSummon and "Buff Me" or "Buff My Summon"
   body  = "<font color=\"LEVEL\">Nyx Prophet</font><br>The night protects those who are ready.<br>"
   body += "Buffs go to: <font color=\"00FF00\">%s</font><br>" % (forSummon and "your summon" or "you")
   body += link(prefix + "pack_fighter", "Fighter Pack") + link(prefix + "pack_mage", "Mage Pack")
   for cat in CATEGORIES :
      body += link(prefix + "cat_" + cat, cat)
   body += "<br>" + link(prefix + "scheme_use", "Use My Scheme") + link(prefix + "scheme_save", "Save Buffs as My Scheme")
   body += "<br>" + link(prefix + "heal", "Heal") + link(prefix + "cancel", "Remove Buffs")
   body += "<br>" + link(toggle, who)
   return page(body)

def categoryPage(cat, forSummon) :
   prefix = forSummon and "s_" or ""
   body = "<font color=\"LEVEL\">%s</font><br>" % cat
   for skillId, level, name in BUFFS[cat] :
      body += link(prefix + "buff_%d_%s" % (skillId, cat), name)
   body += "<br>" + link(forSummon and "main_summon" or "main", "Back")
   return page(body)

class Quest (JQuest) :

 def __init__(self,id,name,descr): JQuest.__init__(self,id,name,descr)

 def onFirstTalk (self,npc,player) :
    st = player.getQuestState(qn)
    if not st :
       st = self.newQuestState(player)
       st.setState(State.STARTED)
    return mainPage(False)

 def onAdvEvent (self,event,npc,player) :
    st = player.getQuestState(qn)
    if not st or not npc : return
    if event == "main" : return mainPage(False)
    if event == "main_summon" : return mainPage(True)

    forSummon = event.startswith("s_")
    if forSummon : event = event[2:]

    if event.startswith("cat_") :
       cat = event[4:]
       if cat in BUFFS : return categoryPage(cat, forSummon)
       return mainPage(forSummon)

    reason = canUse(player)
    if reason : return page(reason + "<br>" + link(forSummon and "main_summon" or "main", "Back"))

    chars = targets(player, forSummon)
    if not chars : return page("You have no summon.<br>" + link("main", "Back"))

    if event.startswith("buff_") :
       parts = event.split("_")
       skillId = int(parts[1])
       for c in chars : buff(npc, c, skillId)
       if len(parts) > 2 and parts[2] in BUFFS : return categoryPage(parts[2], forSummon)
       return mainPage(forSummon)
    elif event == "pack_fighter" :
       for c in chars :
          for skillId in FIGHTER_PACK : buff(npc, c, skillId)
    elif event == "pack_mage" :
       for c in chars :
          for skillId in MAGE_PACK : buff(npc, c, skillId)
    elif event == "heal" :
       for c in chars :
          c.getStatus().setCurrentHpMp(c.getMaxHp(), c.getMaxMp())
          c.getStatus().setCurrentCp(c.getMaxCp())
    elif event == "cancel" :
       for c in chars : c.stopAllEffects()
    elif event == "scheme_save" :
       ids = []
       for e in chars[0].getAllEffects() :
          skillId = e.getSkill().getId()
          if skillId in LEVELS and str(skillId) not in ids : ids.append(str(skillId))
       st.set(forSummon and "scheme_summon" or "scheme", ",".join(ids))
       return page("Your scheme now has %d buffs.<br>" % len(ids) + link(forSummon and "main_summon" or "main", "Back"))
    elif event == "scheme_use" :
       saved = st.get(forSummon and "scheme_summon" or "scheme")
       if not saved : return page("You have no scheme yet. Take the buffs you like, then press Save Buffs as My Scheme.<br>" + link(forSummon and "main_summon" or "main", "Back"))
       for c in chars :
          for skillId in str(saved).split(",") :
             if skillId : buff(npc, c, int(skillId))
    return mainPage(forSummon)

QUEST = Quest(-1, qn, "custom")
QUEST.addStartNpc(NYX_PROPHET)
QUEST.addFirstTalkId(NYX_PROPHET)
QUEST.addTalkId(NYX_PROPHET)
