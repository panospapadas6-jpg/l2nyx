# L2Nyx: DVC Invasion, like on L2Morpheus.
# "The Dragon Valley Cave is filled with monsters! Clear them out as fast as you can."
# Party of 7 to 9, level 80-85, every 36 hours, no time limit (3 hours), mobs do not respawn.
# When every monster is dead, the Behemoth Dragon comes out of the deep.
# When the Behemoth Dragon falls, Darion (Lv95) rises with his Executioners,
# Faithful Servants and Enforcers - the final boss, like on L2Morpheus.
# The monster positions are the Antharas' Lair spawns of the L2J High Five datapack.

from java.lang                                     import System
from com.l2jfree.tools.random                      import Rnd
from com.l2jfree.gameserver.instancemanager        import InstanceManager
from com.l2jfree.gameserver.model.world            import L2World
from com.l2jfree.gameserver.model.quest            import State
from com.l2jfree.gameserver.model.quest.jython     import QuestJython as JQuest
from com.l2jfree.gameserver.network                import SystemMessageId
from com.l2jfree.gameserver.network.packets.server import SystemMessage
from com.l2jfree.gameserver.network.packets.server import ExShowScreenMessage

qn = "NyxDVC"

MALKION = 90015
MOBS    = [90011, 90012, 90013]
BOSS    = 90014
DARION  = 90016
DARION_GUARDS = [90017, 90017, 90018, 90018, 90019, 90019]  # Executioner, Faithful Servant, Enforcer

TEMPLATE  = "DVC-Nyx.xml"
REUSE     = 129600  # 36 hours
MIN_LEVEL = 80
MAX_LEVEL = 85
MIN_PARTY = 7       # GMs may enter alone to test
MAX_PARTY = 9
MIN_PVP   = 0       # Morpheus asks for 750 PvP kills
MAX_DISTANCE = 1000

ENTER = [147071, 120156, -4520]
BOSS_LOC = [153808, 107356, -5152]
SPAWNS = [
	[147636, 120937, -4780], [148450, 120096, -4864], [148504, 121330, -4848], [149026, 120516, -4864], [146541, 118226, -3946], [149111, 119685, -4864],
	[145369, 121640, -3912], [149029, 121521, -4864], [144930, 121288, -3912], [149427, 121106, -4864], [145101, 118440, -3912], [144738, 118876, -3912],
	[149787, 120248, -4848], [144408, 119480, -3912], [145333, 117827, -3912], [144264, 121006, -3904], [150048, 120573, -3704], [150056, 120855, -4864],
	[144520, 118282, -3912], [150004, 121503, -4864], [143491, 120864, -3912], [143709, 117749, -3912], [143043, 121337, -3912], [150705, 117988, -3680],
	[149962, 117011, -3704], [142804, 120412, -3912], [142730, 119487, -3912], [150968, 117927, -5087], [149664, 116418, -3704], [142632, 118885, -3912],
	[151375, 118408, -3856], [151733, 120869, -3808], [142385, 120989, -3904], [151839, 119348, -3800], [143472, 116859, -3912], [142691, 117971, -3912],
	[151928, 118714, -3856], [151986, 121476, -3800], [152183, 120455, -3808], [148436, 115174, -5472], [149004, 115327, -5472], [142893, 116916, -3912],
	[141937, 118838, -3896], [151661, 117284, -5246], [152402, 119135, -3800], [149722, 115324, -5472], [143183, 116245, -3904], [141631, 121424, -3912],
	[152434, 121876, -3808], [150640, 115745, -5472], [152736, 119765, -3808], [149004, 114664, -5472], [141936, 117367, -3912], [151189, 115646, -5472],
	[140927, 120917, -3912], [150242, 114791, -5472], [153208, 119031, -3792], [141038, 121856, -3912], [150778, 114979, -5472], [140839, 118840, -3912],
	[143347, 114704, -3720], [140433, 119631, -3912], [151598, 115245, -5472], [150207, 114206, -5464], [140323, 120924, -3912], [153775, 118965, -3808],
	[151269, 114641, -5472], [140241, 121532, -3896], [146992, 113055, -3725], [140049, 119008, -3904], [154018, 118305, -3808], [153345, 116378, -5256],
	[146062, 112882, -3725], [153786, 117142, -5256], [141866, 114705, -3720], [142966, 113731, -3720], [146726, 112511, -3727], [153399, 115809, -5256],
	[142161, 114240, -3720], [144365, 112898, -3944], [151802, 113922, -5525], [153138, 115093, -5256], [143742, 112860, -3944], [140938, 114846, -3720],
	[150206, 112655, -5512], [141407, 114312, -3720], [140287, 115154, -3720], [154560, 116244, -5256], [153615, 114741, -5248], [154126, 114954, -5248],
	[150674, 112140, -5520], [143378, 112043, -3944], [141631, 112838, -3720], [140161, 114169, -3720], [154385, 114466, -5256], [149894, 111316, -5496],
	[140840, 113257, -3720], [150518, 111419, -5520], [141973, 112226, -3760], [147558, 110646, -3944], [146898, 110495, -3944], [141299, 112325, -3712],
	[149502, 110612, -5424], [151064, 111007, -5512], [145649, 110266, -3904], [153606, 112538, -5520], [144173, 110400, -3944], [153218, 111842, -5520],
	[143475, 110424, -3944], [149817, 110143, -5280], [147536, 109715, -3944], [145178, 109780, -3944], [154338, 112410, -5520], [153954, 111998, -5496],
	[144013, 109831, -3944], [145761, 109272, -3944], [153952, 111337, -5512], [149767, 109245, -5176], [150977, 109592, -5152], [145029, 109004, -3944],
	[140761, 110328, -3949], [151362, 109185, -5136], [141220, 109860, -3949], [149268, 108519, -4416], [143283, 108917, -3949], [149885, 108337, -4568],
	[148613, 108032, -4248], [147019, 107891, -3904], [144438, 108157, -3944], [153009, 109343, -5152], [141311, 109118, -3949], [153697, 109579, -5136],
	[145321, 107729, -3944], [148305, 107386, -4168], [153656, 109018, -5152], [144564, 107391, -3944], [147803, 107159, -4064], [150372, 107535, -4696],
	[140554, 108742, -3949], [153237, 108524, -5128], [141118, 108394, -3949], [142414, 107540, -3949], [152717, 107901, -5120], [154041, 108532, -5152],
	[154664, 108818, -5152], [153244, 107663, -5144], [142490, 106968, -3951],
]

class PyObject:
	pass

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

class NyxDVC(JQuest):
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
		if party.getMemberCount() < MIN_PARTY and not player.isGM():
			player.sendMessage("You need a party of at least " + str(MIN_PARTY) + " players to enter the DVC.")
			return False
		now = System.currentTimeMillis() / 1000
		for member in party.getPartyMembers().toArray():
			if member.getLevel() < MIN_LEVEL or member.getLevel() > MAX_LEVEL:
				sm = SystemMessage(SystemMessageId.C1_LEVEL_REQUIREMENT_NOT_SUFFICIENT)
				sm.addPcName(member)
				player.sendPacket(sm)
				return False
			if member.getPvpKills() < MIN_PVP:
				player.sendMessage(member.getName() + " needs " + str(MIN_PVP) + " PvP kills to enter the DVC.")
				return False
			if not member.isInsideRadius(player, MAX_DISTANCE, True, True) or member.getInstanceId() != 0:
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
		world.left = 0
		world.bossOut = False
		self.worlds[instanceId] = world
		for loc in SPAWNS:
			self.addSpawn(MOBS[Rnd.get(len(MOBS))], loc[0], loc[1], loc[2], Rnd.get(65536), False, 0, False, instanceId)
			world.left += 1
		now = str(System.currentTimeMillis() / 1000)
		for member in members(player):
			st = member.getQuestState(qn)
			if not st:
				st = self.newQuestState(member)
			st.set("LastEntry", now)
			world.players.append(member.getObjectId())
			member.stopAllEffectsExceptNyxBuffs()
			member.setInstanceId(instanceId)
			member.teleToLocation(ENTER[0] + Rnd.get(-100, 100), ENTER[1] + Rnd.get(-100, 100), ENTER[2])
		screenMsg(world, "DVC Invasion: clear out all " + str(world.left) + " monsters!")

	def onAdvEvent(self, event, npc, player):
		if event == "enter":
			self.enter(player)
		return

	def onTalk(self, npc, player):
		st = player.getQuestState(qn)
		if not st:
			st = self.newQuestState(player)
			st.setState(State.STARTED)
		return "90015-1.htm"

	def onKill(self, npc, player, isPet):
		instanceId = npc.getInstanceId()
		if not self.worlds.has_key(instanceId):
			return
		world = self.worlds[instanceId]
		if npc.getNpcId() == BOSS:
			if not getattr(world, "darionOut", False):
				world.darionOut = True
				self.addSpawn(DARION, npc.getX(), npc.getY(), npc.getZ(), 0, False, 0, False, instanceId)
				for guard in DARION_GUARDS:
					self.addSpawn(guard, npc.getX() + Rnd.get(-200, 200), npc.getY() + Rnd.get(-200, 200), npc.getZ(), Rnd.get(65536), False, 0, False, instanceId)
				screenMsg(world, "The Behemoth Dragon has fallen... Darion rises from the darkness!")
			return
		if npc.getNpcId() == DARION:
			screenMsg(world, "Darion has been defeated! DVC cleared!")
			instance = InstanceManager.getInstance().getInstance(instanceId)
			if instance != None:
				instance.setDuration(300000)
			del self.worlds[instanceId]
			return
		world.left -= 1
		if world.left <= 0 and not world.bossOut:
			world.bossOut = True
			self.addSpawn(BOSS, BOSS_LOC[0], BOSS_LOC[1], BOSS_LOC[2], 0, False, 0, False, instanceId)
			screenMsg(world, "The cave is clear... the Behemoth Dragon awakens in the deep!")
		elif world.left % 20 == 0:
			screenMsg(world, str(world.left) + " monsters left.")
		return

QUEST = NyxDVC(-1, qn, "instances")
QUEST.addStartNpc(MALKION)
QUEST.addTalkId(MALKION)
for mob in MOBS:
	QUEST.addKillId(mob)
QUEST.addKillId(BOSS)
QUEST.addKillId(DARION)
