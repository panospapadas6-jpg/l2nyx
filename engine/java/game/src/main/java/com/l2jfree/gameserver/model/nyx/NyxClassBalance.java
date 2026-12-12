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

import java.util.Arrays;

import com.l2jfree.config.L2Properties;
import com.l2jfree.gameserver.gameobjects.L2Creature;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.gameobjects.base.ClassId;
import com.l2jfree.gameserver.model.skills.L2Skill;
import com.l2jfree.gameserver.model.skills.templates.L2SkillType;

/**
 * L2Nyx class balance (config/classbalance.properties): six multipliers for every class, applied to all damage, PvP
 * and PvE alike.
 * <ol>
 * <li>Physical: normal attacks</li>
 * <li>Skill: physical skills (not blows)</li>
 * <li>Blow: dagger blows</li>
 * <li>Magic: magic skills</li>
 * <li>Critical: extra multiplier when a physical hit or skill is critical</li>
 * <li>Defense: damage the class takes (0.90 = takes 10% less)</li>
 * <li>Max HP, Max MP, Max CP (optional; a line of six numbers keeps them at 1.00)</li>
 * </ol>
 * A class without a line, or a line that cannot be read, keeps 1.00 everywhere.
 */
public final class NyxClassBalance
{
	public static final int PHYSICAL = 0;
	public static final int SKILL = 1;
	public static final int BLOW = 2;
	public static final int MAGIC = 3;
	public static final int CRITICAL = 4;
	public static final int DEFENSE = 5;
	public static final int MAX_HP = 6;
	public static final int MAX_MP = 7;
	public static final int MAX_CP = 8;
	public static final int FACTORS = 9;
	/** A line may stop after the damage factors. */
	static final int DAMAGE_FACTORS = 6;
	
	private static final int MAX_CLASS_ID = 256;
	
	private static volatile double[][] _factors = neutral();
	
	private NyxClassBalance()
	{
	}
	
	private static double[][] neutral()
	{
		final double[][] f = new double[MAX_CLASS_ID][FACTORS];
		for (double[] row : f)
			Arrays.fill(row, 1.0);
		return f;
	}
	
	/** Reads one "Name = p, s, b, m, c, d" line for every class of {@link ClassId}. */
	public static void load(L2Properties properties)
	{
		final double[][] f = neutral();
		for (ClassId id : ClassId.values())
		{
			final String value = properties.getProperty(id.name());
			if (value == null || id.getId() < 0 || id.getId() >= MAX_CLASS_ID)
				continue;
			final double[] row = parse(value);
			if (row != null)
				f[id.getId()] = row;
		}
		_factors = f;
	}
	
	/** @return the nine multipliers, or null when the line is not six or nine positive numbers */
	static double[] parse(String value)
	{
		final String[] parts = value.split(",");
		if (parts.length != FACTORS && parts.length != DAMAGE_FACTORS)
			return null;
		final double[] row = new double[FACTORS];
		Arrays.fill(row, 1.0);
		try
		{
			for (int i = 0; i < parts.length; i++)
			{
				row[i] = Double.parseDouble(parts[i].trim());
				if (!(row[i] > 0) || row[i] > 10)
					return null;
			}
		}
		catch (NumberFormatException e)
		{
			return null;
		}
		return row;
	}
	
	public static double factor(int classId, int kind)
	{
		if (classId < 0 || classId >= MAX_CLASS_ID)
			return 1.0;
		return _factors[classId][kind];
	}
	
	private static int classOf(L2Creature creature)
	{
		return creature instanceof L2Player ? ((L2Player)creature).getClassId().getId() : -1;
	}
	
	/** Multiplier for physical damage: normal attacks, skills and blows. */
	public static double physical(L2Creature attacker, L2Creature target, L2Skill skill, boolean crit)
	{
		final int a = classOf(attacker);
		int kind = PHYSICAL;
		if (skill != null)
			kind = skill.getSkillType() == L2SkillType.BLOW ? BLOW : SKILL;
		double f = factor(a, kind);
		if (crit)
			f *= factor(a, CRITICAL);
		return f * factor(classOf(target), DEFENSE);
	}
	
	/** Multiplier for the max HP, MP or CP of a player. */
	public static double pool(L2Player player, int kind)
	{
		if (player == null || player.getClassId() == null)
			return 1.0;
		return factor(player.getClassId().getId(), kind);
	}
	
	/** Multiplier for magic damage. */
	public static double magic(L2Creature attacker, L2Creature target)
	{
		return factor(classOf(attacker), MAGIC) * factor(classOf(target), DEFENSE);
	}
}
