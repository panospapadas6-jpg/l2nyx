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
 * L2Nyx: jewel set bonuses from the item descriptions.
 * <ul>
 * <li>Vesper earring, necklace and ring worn together: physical damage is reflected at a 10% rate.</li>
 * <li>All three Vesper jewels at +15 or more: damage received is reduced by 50.</li>
 * <li>Five Dynasty jewels (2 earrings, necklace, 2 rings) all at +17 or more: the Dynasty jewel set bonus.</li>
 * </ul>
 */
public final class NyxJewelSets
{
	public static final int VESPER_SET_SKILL = 13160;
	public static final int VESPER_ENCHANTED_SET_SKILL = 13161;
	public static final int DYNASTY_SET_SKILL = 13162;

	private static final int[] JEWEL_SLOTS = { Inventory.PAPERDOLL_REAR, Inventory.PAPERDOLL_LEAR, Inventory.PAPERDOLL_NECK,
			Inventory.PAPERDOLL_RFINGER, Inventory.PAPERDOLL_LFINGER };

	private NyxJewelSets()
	{
	}

	static boolean isVesperEarring(int id)
	{
		return id == 14163;
	}

	static boolean isVesperNecklace(int id)
	{
		return id == 14164;
	}

	static boolean isVesperRing(int id)
	{
		return id == 14165;
	}

	static boolean isDynastyJewel(int id)
	{
		return (id >= 9455 && id <= 9457) || (id >= 11599 && id <= 11601);
	}

	/** Works out which set bonuses the worn jewels give: [vesper, vesper +15, dynasty +17]. */
	static boolean[] bonuses(int[] ids, int[] enchants)
	{
		boolean earring = false, necklace = false, ring = false;
		int vesperLow = Integer.MAX_VALUE;
		int dynasty = 0;
		int dynastyLow = Integer.MAX_VALUE;
		for (int i = 0; i < ids.length; i++)
		{
			int id = ids[i];
			if (isVesperEarring(id) || isVesperNecklace(id) || isVesperRing(id))
			{
				earring |= isVesperEarring(id);
				necklace |= isVesperNecklace(id);
				ring |= isVesperRing(id);
				vesperLow = Math.min(vesperLow, enchants[i]);
			}
			if (isDynastyJewel(id))
			{
				dynasty++;
				dynastyLow = Math.min(dynastyLow, enchants[i]);
			}
		}
		boolean vesper = earring && necklace && ring;
		return new boolean[] { vesper, vesper && vesperLow >= 15, dynasty == 5 && dynastyLow >= 17 };
	}

	/** Gives or takes the set bonus skills to match the jewels the player wears now. */
	public static void refresh(L2Player player)
	{
		if (player == null)
			return;
		Inventory inv = player.getInventory();
		int[] ids = new int[JEWEL_SLOTS.length];
		int[] enchants = new int[JEWEL_SLOTS.length];
		for (int i = 0; i < JEWEL_SLOTS.length; i++)
		{
			L2ItemInstance item = inv.getPaperdollItem(JEWEL_SLOTS[i]);
			ids[i] = item == null ? 0 : item.getItemId();
			enchants[i] = item == null ? 0 : item.getEnchantLevel();
		}
		boolean[] on = bonuses(ids, enchants);
		set(player, VESPER_SET_SKILL, on[0]);
		set(player, VESPER_ENCHANTED_SET_SKILL, on[1]);
		set(player, DYNASTY_SET_SKILL, on[2]);
	}

	private static void set(L2Player player, int skillId, boolean on)
	{
		boolean has = player.getKnownSkill(skillId) != null;
		if (on == has)
			return;
		if (on)
		{
			L2Skill skill = SkillTable.getInstance().getInfo(skillId, 1);
			if (skill != null)
				player.addSkill(skill, false);
		}
		else
			player.removeSkill(player.getKnownSkill(skillId), false);
		player.sendSkillList();
	}

	/** Paperdoll listener that refreshes the set bonuses whenever a jewel goes on or off. */
	public static final class Listener implements Inventory.PaperdollListener
	{
		private final Inventory _inventory;

		public Listener(Inventory inventory)
		{
			_inventory = inventory;
		}

		private void update(int slot)
		{
			if (slot != Inventory.PAPERDOLL_REAR && slot != Inventory.PAPERDOLL_LEAR && slot != Inventory.PAPERDOLL_NECK
					&& slot != Inventory.PAPERDOLL_RFINGER && slot != Inventory.PAPERDOLL_LFINGER)
				return;
			refresh(_player);
		}

		@Override
		public void notifyEquiped(int slot, L2ItemInstance inst)
		{
			update(slot);
		}

		@Override
		public void notifyUnequiped(int slot, L2ItemInstance inst)
		{
			update(slot);
		}

		@Override
		public void notifyUnequiped(int slot, L2ItemInstance inst, boolean noChange)
		{
			update(slot);
		}
	}
}
