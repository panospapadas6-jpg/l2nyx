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

import java.util.ArrayList;
import java.util.List;

import com.l2jfree.gameserver.datatables.SkillTable;
import com.l2jfree.gameserver.gameobjects.L2Creature;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.model.skills.L2Skill;
import com.l2jfree.gameserver.model.skills.effects.L2Effect;
import com.l2jfree.util.concurrent.ForEachExecutable;

/**
 * L2Nyx: buffs from the Nyx Prophet and the L2Nyx Book have no timer. They stay on through death and are given back
 * after a subclass change. They only go away with "Remove Buffs" or an enemy cancel.
 * <p>
 * A buff is "permanent" when its remaining time is longer than any normal buff can be, so the mark survives logout:
 * the effect is stored and restored with its remaining time.
 */
public final class NyxBuffs
{
	/** About 23 days, the longest delay the effect timer takes in seconds without overflowing. */
	public static final int PERMANENT_SECONDS = 2000000;

	private static final long THRESHOLD_SECONDS = 1000000;

	private NyxBuffs()
	{
	}

	/** Gives the buff to the target with no timer. */
	public static void give(L2Creature effector, L2Creature target, L2Skill skill)
	{
		if (skill == null || target == null)
			return;
		skill.getEffects(effector, target, new ForEachExecutable<L2Effect>()
		{
			@Override
			public void execute(L2Effect effect)
			{
				makePermanent(effect);
			}
		});
	}

	static void makePermanent(L2Effect effect)
	{
		if (!effect.isBuff() || effect.getTotalCount() > 1)
			return;
		effect.setTiming(effect.getCount(), PERMANENT_SECONDS);
	}

	/** True for a buff that {@link #give} made permanent on a player. */
	public static boolean isPermanent(L2Effect effect)
	{
		if (effect == null || !(effect.getEffected() instanceof L2Player) || !effect.isBuff())
			return false;
		try
		{
			return effect.getRemainingTaskTime() > THRESHOLD_SECONDS;
		}
		catch (RuntimeException e)
		{
			// the effect timer is not scheduled yet
			return false;
		}
	}

	/** The permanent buffs the player has now, as skills, to give back after a subclass change. */
	public static List<L2Skill> collect(L2Player player)
	{
		List<L2Skill> skills = new ArrayList<L2Skill>();
		for (L2Effect e : player.getAllEffects())
		{
			if (isPermanent(e) && !skills.contains(e.getSkill()))
				skills.add(e.getSkill());
		}
		return skills;
	}

	/** Gives back the buffs from {@link #collect} that the player does not have. */
	public static void restore(L2Player player, List<L2Skill> skills)
	{
		for (L2Skill skill : skills)
		{
			if (isPermanent(player.getFirstEffect(skill.getId())))
				continue;
			L2Skill fresh = SkillTable.getInstance().getInfo(skill.getId(), skill.getLevel());
			give(player, player, fresh != null ? fresh : skill);
		}
	}
}
