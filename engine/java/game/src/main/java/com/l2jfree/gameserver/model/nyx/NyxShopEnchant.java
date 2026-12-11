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

import java.util.function.IntSupplier;

import com.l2jfree.Config;
import com.l2jfree.gameserver.datatables.ItemTable;
import com.l2jfree.gameserver.model.items.templates.L2Item;
import com.l2jfree.tools.random.Rnd;

/**
 * L2Nyx: weapons, armors and jewels bought from a shop come already enchanted, like on Morpheus.
 * <ul>
 * <li>Dynasty: +15, with a chance for each level up to +20.</li>
 * <li>Vesper: +11, with a chance for each level up to +15.</li>
 * <li>Titanium (the Titanium weapons and the Vesper Noble armor, which the client calls Titanium): +8, up to +11.</li>
 * </ul>
 * Upgrades that keep the enchant level of the old item are not touched.
 */
public final class NyxShopEnchant
{
	/** Chance in percent to go one level higher, tried again after every success. */
	static final int STEP_CHANCE = 40;
	
	private static final int[] TITANIUM_ARMOR = { 13140, 13141, 13142, 13435, 13436, 13437, 13448, 13449, 13450, 13451,
			13452, 13453, 13454, 13455, 13456 };
	
	private NyxShopEnchant()
	{
	}
	
	/** {min, max} enchant for the item, or null when the shop sells it at +0. */
	static int[] range(int itemId, String name)
	{
		if ((itemId >= 80175 && itemId <= 80190) || itemId == 80230 || itemId == 80232)
			return new int[] { 8, 11 };
		for (int id : TITANIUM_ARMOR)
			if (id == itemId)
				return new int[] { 8, 11 };
		if (name == null)
			return null;
		if (name.startsWith("Dynasty"))
			return new int[] { 15, 20 };
		if (name.startsWith("Vesper"))
			return new int[] { 11, 15 };
		return null;
	}
	
	static int roll(int[] range, IntSupplier percent)
	{
		int level = range[0];
		while (level < range[1] && percent.getAsInt() < STEP_CHANCE)
			level++;
		return level;
	}
	
	/** The enchant level a freshly bought item gets, 0 for items without a rule. */
	public static int enchantFor(int itemId)
	{
		if (!Config.L2NYX_SHOP_ENCHANT)
			return 0;
		L2Item item = ItemTable.getInstance().getTemplate(itemId);
		if (item == null || item.isStackable() || item.getType2() == L2Item.TYPE2_OTHER)
			return 0;
		int[] range = range(itemId, item.getName());
		if (range == null)
			return 0;
		return roll(range, () -> Rnd.get(100));
	}
}
