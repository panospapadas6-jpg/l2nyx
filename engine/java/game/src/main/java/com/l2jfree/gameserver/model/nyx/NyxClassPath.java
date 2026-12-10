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
package com.l2jfree.gameserver.model.nyx;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.model.skills.L2Skill;
import com.l2jfree.gameserver.model.skills.Stats;
import com.l2jfree.gameserver.model.skills.funcs.FuncAdd;
import com.l2jfree.gameserver.model.skills.funcs.FuncMul;
import com.l2jfree.gameserver.model.skills.funcs.FuncOwner;
import com.l2jfree.gameserver.persistence.NyxStore;

/**
 * L2Nyx: Class Path, talent trees bought with path points (2 for every level above {@link #START_LEVEL}).
 * <p>
 * Each of the four paths is a tree: a root, a left and a right branch with two nodes each, and two
 * ultimates under every lowest node. Nodes take up to 3 points, ultimates 1. A node needs a point in
 * its parent, and one path cannot have points in both its left and its right branch.
 * <p>
 * Node indexes inside a path: 0 root, 1 left, 2 right, 3 left-left, 4 left-right, 5 right-left,
 * 6 right-right, then the ultimates 7..14 (two under each of 3..6).
 */
public final class NyxClassPath
{
	/** Path points start after this level: level 91 gives 12 points, level 95 gives 20. */
	public static final int START_LEVEL = 85;
	/** Points each level gives. */
	public static final int POINTS_PER_LEVEL = 2;
	/** Most points a normal node takes. */
	public static final int NODE_MAX = 3;
	/** Nodes in one path, ultimates included. */
	public static final int NODES = 15;

	/** One talent: a stat changed by a value for every point (added, or multiplied as 1 + value * points). */
	public static final class Node
	{
		public final String label;
		public final String description;
		public final Stats stat;
		public final boolean multiply;
		public final double perPoint;
		public final int max;

		Node(String label, String description, Stats stat, boolean multiply, double perPoint, int max)
		{
			this.label = label;
			this.description = description;
			this.stat = stat;
			this.multiply = multiply;
			this.perPoint = perPoint;
			this.max = max;
		}
	}

	public static final class Path
	{
		public final String name;
		public final Node[] nodes;

		Path(String name, Node... nodes)
		{
			if (nodes.length != NODES)
				throw new IllegalArgumentException(name + " needs " + NODES + " nodes");
			this.name = name;
			this.nodes = nodes;
		}
	}

	private static Node add(String label, Stats stat, double perPoint)
	{
		return new Node(label, label + " per point", stat, false, perPoint, NODE_MAX);
	}

	private static Node mul(String label, Stats stat, double perPoint)
	{
		return new Node(label, label + " per point", stat, true, perPoint, NODE_MAX);
	}

	private static Node ult(String label, String description, Stats stat, boolean multiply, double value)
	{
		return new Node(label, description, stat, multiply, value, 1);
	}

	public static final Path[] PATHS = {
			new Path("Offense",
					add("P.Atk +100", Stats.POWER_ATTACK, 100),
					add("R.Crit +10", Stats.CRITICAL_RATE, 10),
					mul("P.Atk +1%", Stats.POWER_ATTACK, 0.01),
					mul("Crit Dmg +5%", Stats.CRITICAL_DAMAGE, 0.05),
					add("Atk Speed +10", Stats.POWER_ATTACK_SPEED, 10),
					add("Acc +1", Stats.ACCURACY_COMBAT, 1),
					mul("P.Reuse -2%", Stats.PHYS_REUSE_RATE, -0.02),
					ult("Heavy Blows", "P.Atk +3%.", Stats.POWER_ATTACK, true, 0.03),
					ult("Skill Refresh", "Physical skill reuse -5%.", Stats.PHYS_REUSE_RATE, true, -0.05),
					ult("Stunning Blows", "Stun land rate +10%.", Stats.STUN_PROF, false, 10),
					ult("Vital Blows", "Bleed land rate +10%.", Stats.BLEED_PROF, false, 10),
					ult("Sharp Blows", "Accuracy +3.", Stats.ACCURACY_COMBAT, false, 3),
					ult("Crippling Blows", "Critical rate +20.", Stats.CRITICAL_RATE, false, 20),
					ult("Overpower", "Critical damage +5%.", Stats.CRITICAL_DAMAGE, true, 0.05),
					ult("Dexterity", "Attack speed +3%.", Stats.POWER_ATTACK_SPEED, true, 0.03)),
			new Path("Magic",
					add("M.Atk +400", Stats.MAGIC_ATTACK, 400),
					add("C.Spd +10", Stats.MAGIC_ATTACK_SPEED, 10),
					add("MC.Rate +10", Stats.MCRITICAL_RATE, 10),
					mul("M.Reuse -2%", Stats.MAGIC_REUSE_RATE, -0.02),
					add("C.Range +10", Stats.MAGIC_ATTACK_RANGE, 10),
					mul("M.Atk +1%", Stats.MAGIC_ATTACK, 0.01),
					mul("MP Cost -2%", Stats.MAGIC_CONSUME_RATE, -0.02),
					ult("Magic Stasis", "Magic skill reuse -5%.", Stats.MAGIC_REUSE_RATE, true, -0.05),
					ult("Magic Trick", "Casting speed +4%.", Stats.MAGIC_ATTACK_SPEED, true, 0.04),
					ult("Magic Anemia", "Debuff land rate +5%.", Stats.DEBUFF_PROF, false, 5),
					ult("Magic Gravity", "Cast range +50.", Stats.MAGIC_ATTACK_RANGE, false, 50),
					ult("Wild Magic", "M.Atk +3%.", Stats.MAGIC_ATTACK, true, 0.03),
					ult("Critical Magic", "Magic critical rate +10%.", Stats.MCRITICAL_RATE, true, 0.10),
					ult("Magic Hex", "Cancel land rate +5%.", Stats.CANCEL_PROF, false, 5),
					ult("Magic Sap", "MP cost of spells -5%.", Stats.MAGIC_CONSUME_RATE, true, -0.05)),
			new Path("Defense",
					add("P-M.Def +40", Stats.POWER_DEFENCE, 40),
					mul("S.Rate +2%", Stats.SHIELD_RATE, 0.02),
					add("HP +300", Stats.MAX_HP, 300),
					mul("Stun Resist +4%", Stats.STUN_VULN, -0.04),
					add("S.Def +200", Stats.SHIELD_DEFENCE, 200),
					add("CP +400", Stats.MAX_CP, 400),
					mul("M.Def +3%", Stats.MAGIC_DEFENCE, 0.03),
					ult("Aggression Mastery", "Root resistance +10%.", Stats.ROOT_VULN, true, -0.10),
					ult("Aggression Swiftness", "Run speed +5.", Stats.RUN_SPEED, false, 5),
					ult("Shielding Fortress", "Shield defense angle +60.", Stats.SHIELD_ANGLE, false, 60),
					ult("Perfect Shielding", "Shield rate +5%.", Stats.SHIELD_RATE, true, 0.05),
					ult("Flash Heal", "HP regeneration +10%.", Stats.REGENERATE_HP_RATE, true, 0.10),
					ult("Intimidation", "PvP physical damage taken -3%.", Stats.PVP_PHYSICAL_DEF, true, 0.03),
					ult("Iron Will", "Debuff resistance +5%.", Stats.DEBUFF_VULN, true, -0.05),
					ult("Iron Skin", "Critical damage taken -5%.", Stats.CRIT_VULN, true, -0.05)),
			new Path("Utility",
					mul("M.Reuse -3%", Stats.MAGIC_REUSE_RATE, -0.03),
					add("MP +500", Stats.MAX_MP, 500),
					mul("Debuff Vuln -2%", Stats.DEBUFF_VULN, -0.02),
					mul("Heal +3%", Stats.HEAL_PROFICIENCY, 0.03),
					mul("Mp.Cons -2.5%", Stats.MAGIC_CONSUME_RATE, -0.025),
					mul("Crit Vuln -1%", Stats.CRIT_VULN, -0.01),
					mul("P.Def +3%", Stats.POWER_DEFENCE, 0.03),
					ult("Party Flash Heal", "Heals received +5%.", Stats.HEAL_EFFECTIVNESS, true, 0.05),
					ult("Critical Heals", "Heal power +5%.", Stats.HEAL_PROFICIENCY, true, 0.05),
					ult("Flash Restore", "MP regeneration +10%.", Stats.REGENERATE_MP_RATE, true, 0.10),
					ult("Heal Clarity", "MP cost of spells -5%.", Stats.MAGIC_CONSUME_RATE, true, -0.05),
					ult("Mana Zone", "5% of damage taken goes to MP.", Stats.ABSORB_MANA_DAMAGE_PERCENT, false, 5),
					ult("Focused Healing", "Casting speed +3%.", Stats.MAGIC_ATTACK_SPEED, true, 0.03),
					ult("Skill Evader", "Physical skill evasion +3.", Stats.P_SKILL_EVASION, false, 3),
					ult("Ghost Moving", "Evasion +3.", Stats.EVASION_RATE, false, 3)) };

	/** Parent of every node; -1 for the root. */
	static int parent(int node)
	{
		if (node == 0)
			return -1;
		if (node <= 2)
			return 0;
		if (node <= 6)
			return node <= 4 ? 1 : 2;
		return 3 + (node - 7) / 2;
	}

	/** 1 for the left branch, 2 for the right one, 0 for the root. */
	static int branch(int node)
	{
		int n = node;
		while (n > 2)
			n = parent(n);
		return n;
	}

	/** Points a player of this level has in total. */
	public static int totalPoints(int level)
	{
		return Math.max(0, level - START_LEVEL) * POINTS_PER_LEVEL;
	}

	/** The points of one player: [path][node]. */
	public static final class Points
	{
		final int[][] values = new int[PATHS.length][NODES];

		public int get(int path, int node)
		{
			return values[path][node];
		}

		public int spent()
		{
			int sum = 0;
			for (int[] path : values)
				for (int v : path)
					sum += v;
			return sum;
		}

		/** Why a point cannot go to this node, or null if it can. */
		public String cannotAdd(int path, int node, int level)
		{
			if (path < 0 || path >= PATHS.length || node < 0 || node >= NODES)
				return "Unknown talent.";
			if (spent() >= totalPoints(level))
				return "You have no path points left. You get " + POINTS_PER_LEVEL + " for every level after "
						+ START_LEVEL + ".";
			if (values[path][node] >= PATHS[path].nodes[node].max)
				return "This talent is already at its maximum.";
			final int parent = parent(node);
			if (parent >= 0 && values[path][parent] == 0)
				return "Put a point in " + PATHS[path].nodes[parent].label + " first.";
			final int branch = branch(node);
			if (branch != 0)
				for (int other = 1; other < NODES; other++)
					if (branch(other) != branch && values[path][other] > 0)
						return "You cannot take both the left and the right side of the " + PATHS[path].name + " path.";
			return null;
		}

		void add(int path, int node)
		{
			values[path][node]++;
		}

		void clear(int path)
		{
			for (int i = 0; i < NODES; i++)
				values[path][i] = 0;
		}
	}

	private static final class Owner implements FuncOwner
	{
		Owner()
		{
		}

		@Override
		public String getFuncOwnerName()
		{
			return "Class Path";
		}

		@Override
		public L2Skill getFuncOwnerSkill()
		{
			return null;
		}
	}

	private static final Map<Integer, Points> POINTS = new ConcurrentHashMap<Integer, Points>();
	private static final Map<Integer, Owner> OWNERS = new ConcurrentHashMap<Integer, Owner>();

	private NyxClassPath()
	{
	}

	public static Points of(L2Player player)
	{
		Points p = POINTS.get(player.getObjectId());
		if (p == null)
		{
			p = load(player.getObjectId());
			POINTS.put(player.getObjectId(), p);
		}
		return p;
	}

	/** Loads the points and applies their stats; called when the player enters the world. */
	public static void onEnterWorld(L2Player player)
	{
		POINTS.remove(player.getObjectId());
		apply(player);
	}

	/** Forgets the cached points of a player who left. */
	public static void onLogout(L2Player player)
	{
		POINTS.remove(player.getObjectId());
		OWNERS.remove(player.getObjectId());
	}

	/** Spends one point; returns why it could not, or null when it did. */
	public static String addPoint(L2Player player, int path, int node)
	{
		final Points p = of(player);
		final String reason = p.cannotAdd(path, node, player.getLevel());
		if (reason != null)
			return reason;
		p.add(path, node);
		NyxStore.saveClassPath(player.getObjectId(), new NyxStore.ClassPathPoints(path, node, p.get(path, node)));
		apply(player);
		return null;
	}

	/** Gives back all the points of one path. */
	public static void clearPath(L2Player player, int path)
	{
		if (path < 0 || path >= PATHS.length)
			return;
		of(player).clear(path);
		NyxStore.clearClassPath(player.getObjectId(), path);
		apply(player);
	}

	private static void apply(L2Player player)
	{
		Owner owner = OWNERS.get(player.getObjectId());
		if (owner == null)
		{
			owner = new Owner();
			OWNERS.put(player.getObjectId(), owner);
		}
		player.removeStatsOwner(owner);
		final Points p = of(player);
		for (int path = 0; path < PATHS.length; path++)
		{
			for (int node = 0; node < NODES; node++)
			{
				final int pts = p.get(path, node);
				if (pts <= 0)
					continue;
				final Node n = PATHS[path].nodes[node];
				if (n.multiply)
					player.addStatFunc(new FuncMul(n.stat, 0x30, owner, 1 + n.perPoint * pts, null));
				else
					player.addStatFunc(new FuncAdd(n.stat, 0x40, owner, n.perPoint * pts, null));
			}
		}
	}

	private static Points load(int playerId)
	{
		final Points p = new Points();
		for (NyxStore.ClassPathPoints row : NyxStore.loadClassPath(playerId))
			if (row.path() >= 0 && row.path() < PATHS.length && row.node() >= 0 && row.node() < NODES)
				p.values[row.path()][row.node()] = Math.min(row.points(), PATHS[row.path()].nodes[row.node()].max);
		return p;
	}
}
