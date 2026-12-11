/*
 * This program is free software: you can redistribute it and/or modify it under
 * the terms of the GNU General Public License as published by the Free Software
 * Foundation, either version 3 of the License, or (at your option) any later
 * version.
 *
 * This program is distributed in the hope that it will be useful, but WITHOUT
 * ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
 * details.
 *
 * You should have received a copy of the GNU General Public License along with
 * this program. If not, see <http://www.gnu.org/licenses/>.
 */
package com.l2jfree.gameserver.model.entity.events;

import java.util.ArrayList;
import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import com.l2jfree.gameserver.Announcements;
import com.l2jfree.gameserver.datatables.NpcTable;
import com.l2jfree.gameserver.gameobjects.L2Npc;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.gameobjects.templates.L2NpcTemplate;
import com.l2jfree.gameserver.model.Location;
import com.l2jfree.gameserver.model.world.spawn.L2Spawn;

/**
 * L2Nyx: the objectives of the automated event rounds that are not plain Team vs Team.
 * <ul>
 * <li><b>Capture the Flag</b>: every team has a flag at its base. Walk onto the enemy flag to take it and
 * bring it back to your own flag for {@link #CAPTURE_POINTS} points. A carrier who dies or leaves drops it.</li>
 * <li><b>Siege</b>: team 1 defends a Siege Crystal at its base, the other teams attack it. The attackers win
 * when the crystal falls, the defenders win when the time runs out.</li>
 * </ul>
 */
public final class NyxEventObjectives
{
	private static final Logger _log = LoggerFactory.getLogger(NyxEventObjectives.class);

	public static final int MODE_TVT = 0;
	public static final int MODE_CTF = 1;
	public static final int MODE_SIEGE = 2;
	public static final int MODES = 3;

	static final String[] NAMES = { "Team vs Team", "Capture the Flag", "Siege" };

	/** Retail "Headquarters" flag. */
	static final int FLAG_NPC = 35062;
	/** L2Nyx Siege Crystal (custom_npc_template). */
	static final int CRYSTAL_NPC = 90007;

	static final int PICKUP_RANGE = 150;
	static final int CAPTURE_RANGE = 200;
	static final int CAPTURE_POINTS = 10;
	/** The flag stands this far from the team spawn, towards the enemy. */
	static final int FLAG_OFFSET = 300;

	/** Where the objective stands for a team: a little in front of its spawn, towards the middle. */
	static Location objectiveSpot(Location[] bases, int team)
	{
		final Location own = bases[team];
		long cx = 0, cy = 0;
		for (Location l : bases)
		{
			cx += l.getX();
			cy += l.getY();
		}
		cx /= bases.length;
		cy /= bases.length;
		final double dx = cx - own.getX(), dy = cy - own.getY();
		final double len = Math.sqrt(dx * dx + dy * dy);
		if (len < 1)
			return own;
		final double step = Math.min(FLAG_OFFSET, len / 2);
		return new Location((int)(own.getX() + dx / len * step), (int)(own.getY() + dy / len * step), own.getZ());
	}

	private final int _mode;
	private final Location[] _bases;
	private final List<L2Spawn> _spawns = new ArrayList<L2Spawn>();
	/** CTF: the flag NPC of every team. */
	private L2Npc[] _flags;
	/** CTF: who carries the flag of every team, or null. */
	private L2Player[] _carriers;
	/** Siege: the crystal of the defenders. */
	private L2Npc _crystal;

	NyxEventObjectives(int mode, Location[] bases)
	{
		_mode = mode;
		_bases = bases;
	}

	int getMode()
	{
		return _mode;
	}

	/** Spawns the flags or the crystal when the combat starts. */
	void start()
	{
		if (_mode == MODE_CTF)
		{
			_flags = new L2Npc[_bases.length];
			_carriers = new L2Player[_bases.length];
			for (int t = 0; t < _bases.length; t++)
			{
				_flags[t] = spawn(FLAG_NPC, objectiveSpot(_bases, t));
				if (_flags[t] != null)
				{
					_flags[t].setTitle("Team " + (t + 1) + " Flag");
					_flags[t].broadcastFullInfo();
				}
			}
		}
		else if (_mode == MODE_SIEGE)
		{
			_crystal = spawn(CRYSTAL_NPC, objectiveSpot(_bases, 0));
		}
	}

	private L2Npc spawn(int npcId, Location loc)
	{
		try
		{
			final L2NpcTemplate tmpl = NpcTable.getInstance().getTemplate(npcId);
			if (tmpl == null)
			{
				_log.warn("NyxEventObjectives: missing NPC template " + npcId);
				return null;
			}
			final L2Spawn spawn = new L2Spawn(tmpl);
			spawn.setLocx(loc.getX());
			spawn.setLocy(loc.getY());
			spawn.setLocz(loc.getZ());
			spawn.setHeading(0);
			spawn.setAmount(1);
			spawn.setRespawnDelay(1);
			spawn.init();
			spawn.stopRespawn();
			_spawns.add(spawn);
			return spawn.getLastSpawn();
		}
		catch (Exception e)
		{
			_log.warn("NyxEventObjectives: could not spawn NPC " + npcId, e);
			return null;
		}
	}

	/**
	 * Runs every second during the combat.
	 *
	 * @param event the running event
	 * @return true when the round is decided early (the crystal fell)
	 */
	boolean tick(AutomatedTvT event)
	{
		if (_mode == MODE_CTF)
			tickFlags(event);
		else if (_mode == MODE_SIEGE)
			return _crystal != null && _crystal.isDead();
		return false;
	}

	private void tickFlags(AutomatedTvT event)
	{
		for (int flagTeam = 0; flagTeam < _flags.length; flagTeam++)
		{
			final L2Npc flag = _flags[flagTeam];
			if (flag == null)
				continue;
			L2Player carrier = _carriers[flagTeam];

			if (carrier != null && (carrier.isDead() || carrier.isOnline() == 0 || !AutomatedTvT.isPlaying(carrier)))
			{
				dropFlag(flagTeam, carrier.getName() + " lost the flag of Team " + (flagTeam + 1) + "!");
				carrier = null;
			}

			if (carrier == null)
			{
				for (L2Player player : event.getCombatants())
				{
					if (player.isDead() || AutomatedTvT.getTeam(player) == flagTeam || isCarrier(player))
						continue;
					if (player.isInsideRadius(flag, PICKUP_RANGE, false, false))
					{
						_carriers[flagTeam] = player;
						player.getAppearance().setVisibleTitle("*FLAG*");
						player.broadcastTitleInfo();
						announce(player.getName() + " took the flag of Team " + (flagTeam + 1) + "!");
						break;
					}
				}
				continue;
			}

			// The carrier scores at his own flag, if his own flag is home.
			final int ownTeam = AutomatedTvT.getTeam(carrier);
			if (ownTeam < 0 || ownTeam >= _flags.length || _flags[ownTeam] == null || _carriers[ownTeam] != null)
				continue;
			if (carrier.isInsideRadius(_flags[ownTeam], CAPTURE_RANGE, false, false))
			{
				event.addTeamPoints(ownTeam, CAPTURE_POINTS);
				event.rewardObjective(carrier);
				dropFlag(flagTeam, carrier.getName() + " captured the flag of Team " + (flagTeam + 1) + " for Team "
						+ (ownTeam + 1) + "!");
				event.refreshTitle(carrier);
			}
		}
	}

	private boolean isCarrier(L2Player player)
	{
		for (L2Player c : _carriers)
			if (c == player)
				return true;
		return false;
	}

	private void dropFlag(int flagTeam, String message)
	{
		_carriers[flagTeam] = null;
		announce(message);
	}

	/** Siege: the team that won, or -1 to decide by points. */
	int siegeWinner(int teams)
	{
		if (_mode != MODE_SIEGE || _crystal == null)
			return -1;
		if (!_crystal.isDead())
			return 0;
		// The attackers with the most kills, if more than one attacking team.
		return teams > 1 ? 1 : -1;
	}

	void announce(String message)
	{
		Announcements.getInstance().announceToAll(NAMES[_mode] + ": " + message);
	}

	/** Removes the flags or the crystal. */
	void cleanup()
	{
		for (L2Spawn spawn : _spawns)
		{
			try
			{
				spawn.stopRespawn();
				final L2Npc npc = spawn.getLastSpawn();
				if (npc != null)
					npc.deleteMe();
			}
			catch (Exception e)
			{
				_log.warn("NyxEventObjectives: cleanup", e);
			}
		}
		_spawns.clear();
	}
}
