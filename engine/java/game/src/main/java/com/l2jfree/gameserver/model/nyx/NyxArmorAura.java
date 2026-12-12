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

import java.util.LinkedHashMap;
import java.util.Map;

import com.l2jfree.Config;
import com.l2jfree.gameserver.datatables.ArmorSetsTable;
import com.l2jfree.gameserver.datatables.SkillTable;
import com.l2jfree.gameserver.model.L2ArmorSet;
import com.l2jfree.gameserver.model.skills.L2Skill;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.gameobjects.itemcontainer.Inventory;
import com.l2jfree.gameserver.model.items.L2ItemInstance;
import com.l2jfree.gameserver.model.items.templates.L2Item;

/**
 * L2Nyx: a red glow aura around a player who wears a whole armor set enchanted high enough.
 * <p>
 * The set is told by the name of the pieces: chest, legs (unless the chest is a full armor), gloves and boots must all
 * start with the same set name and all be enchanted to at least its level. Default: Vesper +16, Titanium +12, Dread +8.
 */
public final class NyxArmorAura
{
	private static final int[] SLOTS = { Inventory.PAPERDOLL_CHEST, Inventory.PAPERDOLL_LEGS,
			Inventory.PAPERDOLL_GLOVES, Inventory.PAPERDOLL_FEET };

	private NyxArmorAura()
	{
	}

	/** Parses "Vesper:16;Titanium:12;Dread:8" into set name -> enchant level. */
	public static Map<String, Integer> parse(String value)
	{
		final Map<String, Integer> sets = new LinkedHashMap<String, Integer>();
		for (String part : value.split(";"))
		{
			final String[] kv = part.trim().split(":");
			if (kv.length == 2 && !kv[0].trim().isEmpty())
				sets.put(kv[0].trim(), Integer.parseInt(kv[1].trim()));
		}
		return sets;
	}

	/** @return the set name the player wears enchanted high enough, or null */
	public static String auraSet(L2Player player)
	{
		final Inventory inv = player.getInventory();
		if (inv == null || Config.L2NYX_ARMOR_AURA.isEmpty())
			return null;
		final L2ItemInstance chest = inv.getPaperdollItem(Inventory.PAPERDOLL_CHEST);
		if (chest == null)
			return null;
		final boolean fullArmor = chest.getItem().getBodyPart() == L2Item.SLOT_FULL_ARMOR;
		for (Map.Entry<String, Integer> set : Config.L2NYX_ARMOR_AURA.entrySet())
		{
			final String prefix = set.getKey() + " ";
			boolean all = true;
			for (int slot : SLOTS)
			{
				if (slot == Inventory.PAPERDOLL_LEGS && fullArmor)
					continue;
				final L2ItemInstance item = inv.getPaperdollItem(slot);
				if (item == null || !item.getItem().getName().startsWith(prefix)
						|| item.getEnchantLevel() < set.getValue())
				{
					all = false;
					break;
				}
			}
			if (all)
				return set.getKey();
		}
		return null;
	}

	/** @return the abnormal effect mask of the aura when L2NyxArmorAuraEffect is "abnormal:hex", else 0 */
	public static int abnormalMask(L2Player player)
	{
		return Config.L2NYX_ARMOR_AURA_SPECIAL || auraSet(player) == null ? 0 : Config.L2NYX_ARMOR_AURA_MASK;
	}

	/** @return the special effect mask of the aura when L2NyxArmorAuraEffect is "special:hex", else 0 */
	public static int specialMask(L2Player player)
	{
		return !Config.L2NYX_ARMOR_AURA_SPECIAL || auraSet(player) == null ? 0 : Config.L2NYX_ARMOR_AURA_MASK;
	}

	/**
	 * @return the enchant level every piece of the set whose chest is named so needs for the set's enchant bonus skill
	 *         (L2NyxSetEnchantLevel, e.g. Titanium 12, Dread 8; 6 like retail for every other set)
	 */
	public static int setEnchantLevel(String chestName)
	{
		if (chestName != null)
			for (Map.Entry<String, Integer> set : Config.L2NYX_SET_ENCHANT_LEVEL.entrySet())
				if (chestName.startsWith(set.getKey() + " "))
					return set.getValue();
		return 6;
	}

	/** Gives or takes the enchant bonus skill of the worn armor set after an enchant changed a worn piece. */
	public static void refreshSetEnchantSkill(L2Player player)
	{
		final L2ItemInstance chest = player.getInventory().getPaperdollItem(Inventory.PAPERDOLL_CHEST);
		if (chest == null)
			return;
		final L2ArmorSet set = ArmorSetsTable.getInstance().getSet(chest.getItemId());
		if (set == null || set.getEnchant6skillId() <= 0)
			return;
		final L2Skill skill = SkillTable.getInstance().getInfo(set.getEnchant6skillId(), 1);
		if (skill == null)
			return;
		final boolean has = player.getKnownSkill(skill.getId()) != null;
		final boolean should = set.containAll(player) && set.isEnchanted6(player);
		if (should && !has)
			player.addSkill(skill, false);
		else if (!should && has)
			player.removeSkill(skill, false);
		else
			return;
		player.sendSkillList();
	}
}
