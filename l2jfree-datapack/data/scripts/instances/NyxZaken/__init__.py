# L2Nyx: Zaken instance (Cavern of the Pirate Captain), like the Day Zaken of High Five.
# The party lights the candles of Zaken's ship. A red candle calls his guards, a blue one shows the way.
# When the four blue candles around his room burn, Zaken wakes up in that room.
# Party of up to 9, level 80-85, once a day (24 hours), 60 minutes.

import sys
from java.lang                                     import System
from com.l2jfree.tools.random                      import Rnd
from com.l2jfree.gameserver.instancemanager        import InstanceManager
from com.l2jfree.gameserver.model.world            import L2World
from com.l2jfree.gameserver.model.quest            import State
from com.l2jfree.gameserver.model.quest.jython     import QuestJython as JQuest
from com.l2jfree.gameserver.model.skills.effects   import AbnormalEffect
from com.l2jfree.gameserver.network                import SystemMessageId
from com.l2jfree.gameserver.network.packets.server import SystemMessage
from com.l2jfree.gameserver.network.packets.server import ExShowScreenMessage

qn = "NyxZaken"

PATHFINDER = 90008
ZAKEN      = 90009
CANDLE     = 90010

TEMPLATE   = "Zaken-Nyx.xml"
REUSE      = 86400   # seconds
MIN_LEVEL  = 80
MAX_LEVEL  = 85
MAX_PARTY  = 9
MAX_DISTANCE = 1000

# L2Nyx farm mobs (level 86-92) guard the ship
GUARDS      = [90105, 90107, 90101]
ZAKEN_GUARDS = [90105, 90105, 90101]

ENTER_LOC = [[52684, 219989, -3496], [52669, 219120, -3224], [52672, 219439, -3312]]

# 36 candles, 12 on each of the 3 floors
CANDLE_LOC = []
for z in [-3498, -3226, -2954]:
	for xy in [[53313,220133],[53313,218079],[54240,221045],[54325,219095],[54240,217155],[55257,220028],
	           [55257,218172],[56280,221045],[56195,219095],[56280,217155],[57215,220133],[57215,218079]]:
		CANDLE_LOC.append([xy[0], xy[1], z])

# room: x, y, z and the 4 candles (1-based) around it
ROOM_DATA = [
	[54240, 220133, -3498, 1, 3, 4, 6], [54240, 218073, -3498, 2, 5, 4, 7], [55265, 219095, -3498, 4, 9, 6, 7],
	[56289, 220133, -3498, 8, 11, 6, 9], [56289, 218073, -3498, 10, 12, 7, 9],
	[54240, 220133, -3226, 13, 15, 16, 18], [54240, 218073, -3226, 14, 17, 16, 19], [55265, 219095, -3226, 21, 16, 19, 18],
	[56289, 220133, -3226, 20, 23, 21, 18], [56289, 218073, -3226, 22, 24, 19, 21],
	[54240, 220133, -2954, 25, 27, 28, 30], [54240, 218073, -2954, 26, 29, 28, 31], [55265, 219095, -2954, 33, 28, 31, 30],
	[56289, 220133, -2954, 32, 35, 30, 33], [56289, 218073, -2954, 34, 36, 31, 33]
]

class PyObject:
	pass

def roomByCandle(candleId):
	for i in range(15):
		if ROOM_DATA[i][3] == candleId or ROOM_DATA[i][4] == candleId:
			return i
	if candleId in [6, 7]:
		return 2
	if candleId in [18, 19]:
		return 7
	if candleId in [30, 31]:
		return 12
	return 0

def screenMsg(world, text):
	for objId in world.players:
		member = L2World.getInstance().findPlayer(objId)
		if member and member.getInstanceId() == world.instanceId:
			member.sendPacket(ExShowScreenMessage(text, 6000))

def members(player):
	party = player.getParty()
	if party:
		return party.getPartyMembers().toArray()
	return [player]

class NyxZaken(JQuest):
	def __init__(self, id, name, descr):
		JQuest.__init__(self, id, name, descr)
		self.worlds = {}

	def canEnter(self, player):
		party = player.getParty()
		if not party:
			if player.isGM():
				return True
			player.sendPacket(SystemMessage(SystemMessageId.NOT_IN_PARTY_CANT_ENTER))
			return False
		if party.getLeader() != player:
			player.sendPacket(SystemMessage(SystemMessageId.ONLY_PARTY_LEADER_CAN_ENTER))
			return False
		if party.getMemberCount() > MAX_PARTY:
			player.sendPacket(SystemMessage(SystemMessageId.PARTY_EXCEEDED_THE_LIMIT_CANT_ENTER))
			return False
		now = System.currentTimeMillis() / 1000
		for member in party.getPartyMembers().toArray():
			if member.getLevel() < MIN_LEVEL or member.getLevel() > MAX_LEVEL:
				sm = SystemMessage(SystemMessageId.C1_LEVEL_REQUIREMENT_NOT_SUFFICIENT)
				sm.addPcName(member)
				player.sendPacket(sm)
				return False
			if not member.isInsideRadius(player, MAX_DISTANCE, True, True):
				sm = SystemMessage(SystemMessageId.C1_IS_IN_LOCATION_THAT_CANNOT_BE_ENTERED)
				sm.addPcName(member)
				player.sendPacket(sm)
				return False
			if member.getInstanceId() != 0:
				sm = SystemMessage(SystemMessageId.C1_IS_IN_LOCATION_THAT_CANNOT_BE_ENTERED)
				sm.addPcName(member)
				player.sendPacket(sm)
				return False
			st = member.getQuestState(qn)
			if st and now < st.getInt("LastEntry") + REUSE:
				sm = SystemMessage(SystemMessageId.NO_RE_ENTER_TIME_FOR_C1)
				sm.addPcName(member)
				player.sendPacket(sm)
				return False
		return True

	def enter(self, player):
		if player.getInstanceId() != 0:
			player.sendPacket(SystemMessage(SystemMessageId.ALREADY_ENTERED_ANOTHER_INSTANCE_CANT_ENTER))
			return
		if not self.canEnter(player):
			return
		instanceId = InstanceManager.getInstance().createDynamicInstance(TEMPLATE)
		world = PyObject()
		world.instanceId = instanceId
		world.players = []
		world.blueFound = 0
		world.zakenRoom = Rnd.get(15)
		world.zakenShown = False
		world.candles = {}
		self.worlds[instanceId] = world
		blue = ROOM_DATA[world.zakenRoom][3:7]
		for i in range(36):
			loc = CANDLE_LOC[i]
			candle = self.addSpawn(CANDLE, loc[0], loc[1], loc[2], 0, False, 0, False, instanceId)
			c = PyObject()
			c.candleId = i + 1
			c.isBlue = (i + 1) in blue
			c.lit = False
			world.candles[candle.getObjectId()] = c
		now = str(System.currentTimeMillis() / 1000)
		for member in members(player):
			st = member.getQuestState(qn)
			if not st:
				st = self.newQuestState(member)
			st.set("LastEntry", now)
			world.players.append(member.getObjectId())
			member.stopAllEffectsExceptNyxBuffs()
			loc = ENTER_LOC[Rnd.get(len(ENTER_LOC))]
			member.setInstanceId(instanceId)
			member.teleToLocation(loc[0], loc[1], loc[2])
		screenMsg(world, "Light the candles: a blue flame shows the way to Zaken!")

	def spawnInRoom(self, npcId, room, world, player):
		r = ROOM_DATA[room]
		mob = self.addSpawn(npcId, r[0] + Rnd.get(350), r[1] + Rnd.get(350), r[2], 0, False, 0, False, world.instanceId)
		if player and mob:
			mob.addDamageHate(player, 0, 999)
		return mob

	def onAdvEvent(self, event, npc, player):
		if event == "enter":
			self.enter(player)
			return
		if npc and self.worlds.has_key(npc.getInstanceId()):
			world = self.worlds[npc.getInstanceId()]
			if event == "SHOW_ZAKEN" and not world.zakenShown:
				world.zakenShown = True
				r = ROOM_DATA[world.zakenRoom]
				self.addSpawn(ZAKEN, r[0], r[1], r[2], 0, False, 0, False, world.instanceId)
				for guard in ZAKEN_GUARDS:
					self.spawnInRoom(guard, world.zakenRoom, world, None)
				screenMsg(world, "Who dares awaken the mighty Zaken?!")
		return

	def onFirstTalk(self, npc, player):
		if npc.getNpcId() != CANDLE or not self.worlds.has_key(npc.getInstanceId()):
			return "<html><body>The candle does not burn.</body></html>"
		world = self.worlds[npc.getInstanceId()]
		c = world.candles.get(npc.getObjectId())
		if not c or c.lit:
			return "<html><body>This candle is already burning.</body></html>"
		c.lit = True
		if c.isBlue:
			world.blueFound += 1
			npc.setTitle("Blue Flame")
			npc.startAbnormalEffect(AbnormalEffect.ICE)
			npc.broadcastFullInfo()
			if world.blueFound >= 4:
				self.startQuestTimer("SHOW_ZAKEN", 3000, npc, player)
			else:
				screenMsg(world, "A blue flame! " + str(world.blueFound) + " of 4 found.")
			return "<html><body>The candle burns with a <font color=\"0099FF\">blue</font> flame.</body></html>"
		npc.setTitle("Red Flame")
		npc.startAbnormalEffect(AbnormalEffect.FLAME)
		npc.broadcastFullInfo()
		room = roomByCandle(c.candleId)
		for guard in GUARDS:
			self.spawnInRoom(guard, room, world, player)
		screenMsg(world, "The candles can lead you to Zaken. Destroy him!")
		return "<html><body>The candle burns with a <font color=\"FF0000\">red</font> flame... his guards come!</body></html>"

	def onTalk(self, npc, player):
		st = player.getQuestState(qn)
		if not st:
			st = self.newQuestState(player)
			st.setState(State.STARTED)
		return "90008-1.htm"

	def onKill(self, npc, player, isPet):
		instanceId = npc.getInstanceId()
		if npc.getNpcId() == ZAKEN and self.worlds.has_key(instanceId):
			world = self.worlds[instanceId]
			screenMsg(world, "Zaken has been defeated!")
			instance = InstanceManager.getInstance().getInstance(instanceId)
			if instance != None:
				instance.setDuration(300000)
			del self.worlds[instanceId]
		return

QUEST = NyxZaken(-1, qn, "instances")
QUEST.addStartNpc(PATHFINDER)
QUEST.addTalkId(PATHFINDER)
QUEST.addFirstTalkId(CANDLE)
QUEST.addKillId(ZAKEN)
