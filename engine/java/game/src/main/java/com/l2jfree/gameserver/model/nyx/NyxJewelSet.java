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

import com.l2jfree.gameserver.datatables.SkillTable;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.gameobjects.itemcontainer.Inventory;
import com.l2jfree.gameserver.model.items.L2ItemInstance;
import com.l2jfree.gameserver.model.skills.L2Skill;

/**
 * L2Nyx: jewelry set bonuses as on L2Morpheus.
 * <ul>
 * <li>Dynasty: all 5 pieces (2 earrings, necklace, 2 rings) worn and enchanted +17: skill 13182.</li>
 * <li>Vesper: a Vesper earring, necklace and ring worn: skill 13183; those pieces all +15 or higher: skill 13184.</li>
 * </ul>
 */
public final class NyxJewelSet
{
	public static final int DYNASTY_SKILL = 13182;
	public static final int VESPER_SKILL = 13183;
	public static final int VESPER_15_SKILL = 13184;

	public static final int DYNASTY_ENCHANT = 17;
	public static final int VESPER_ENCHANT = 15;

	private static final int[] SLOTS = { Inventory.PAPERDOLL_REAR, Inventory.PAPERDOLL_LEAR, Inventory.PAPERDOLL_NECK,
			Inventory.PAPERDOLL_RFINGER, Inventory.PAPERDOLL_LFINGER };

	private NyxJewelSet()
	{
	}

	/** @return true for a jewelry slot */
	public static boolean isJewelSlot(int slot)
	{
		for (int s : SLOTS)
			if (s == slot)
				return true;
		return false;
	}

	private static boolean isSet(L2ItemInstance item, String set)
	{
		return item != null && item.getItem().getName().startsWith(set + " ");
	}

	/** @return true when every jewelry slot holds a piece of the set enchanted to at least the level */
	static boolean dynasty(Inventory inv)
	{
		for (int slot : SLOTS)
		{
			final L2ItemInstance item = inv.getPaperdollItem(slot);
			if (!isSet(item, "Dynasty") || item.getEnchantLevel() < DYNASTY_ENCHANT)
				return false;
		}
		return true;
	}

	/** @return 0: no Vesper set, 1: earring, necklace and ring worn, 2: and all of them +15 or higher */
	static int vesper(Inventory inv)
	{
		final L2ItemInstance neck = inv.getPaperdollItem(Inventory.PAPERDOLL_NECK);
		L2ItemInstance ear = null, ring = null;
		for (int slot : new int[] { Inventory.PAPERDOLL_REAR, Inventory.PAPERDOLL_LEAR })
		{
			final L2ItemInstance item = inv.getPaperdollItem(slot);
			if (isSet(item, "Vesper") && (ear == null || item.getEnchantLevel() > ear.getEnchantLevel()))
				ear = item;
		}
		for (int slot : new int[] { Inventory.PAPERDOLL_RFINGER, Inventory.PAPERDOLL_LFINGER })
		{
			final L2ItemInstance item = inv.getPaperdollItem(slot);
			if (isSet(item, "Vesper") && (ring == null || item.getEnchantLevel() > ring.getEnchantLevel()))
				ring = item;
		}
		if (!isSet(neck, "Vesper") || ear == null || ring == null)
			return 0;
		if (neck.getEnchantLevel() >= VESPER_ENCHANT && ear.getEnchantLevel() >= VESPER_ENCHANT
				&& ring.getEnchantLevel() >= VESPER_ENCHANT)
			return 2;
		return 1;
	}

	/** Gives or takes the jewelry set skills after the worn jewelry or its enchant changed. */
	public static void refresh(L2Player player)
	{
		final Inventory inv = player.getInventory();
		if (inv == null)
			return;
		final int vesper = vesper(inv);
		boolean changed = set(player, DYNASTY_SKILL, dynasty(inv));
		changed |= set(player, VESPER_SKILL, vesper >= 1);
		changed |= set(player, VESPER_15_SKILL, vesper >= 2);
		if (changed)
			player.sendSkillList();
	}

	private static boolean set(L2Player player, int skillId, boolean should)
	{
		final boolean has = player.getKnownSkill(skillId) != null;
		if (should == has)
			return false;
		if (should)
		{
			final L2Skill skill = SkillTable.getInstance().getInfo(skillId, 1);
			if (skill == null)
				return false;
			player.addSkill(skill, false);
		}
		else
			player.removeSkill(player.getKnownSkill(skillId), false);
		return true;
	}
}
