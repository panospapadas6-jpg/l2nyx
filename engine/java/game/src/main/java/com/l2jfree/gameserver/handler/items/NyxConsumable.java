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
package com.l2jfree.gameserver.handler.items;

import com.l2jfree.gameserver.datatables.SkillTable;
import com.l2jfree.gameserver.gameobjects.L2Playable;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.handler.IItemHandler;
import com.l2jfree.gameserver.model.clan.L2Clan;
import com.l2jfree.gameserver.model.items.L2ItemInstance;
import com.l2jfree.gameserver.model.skills.L2Skill;
import com.l2jfree.gameserver.network.packets.server.PledgeSkillList;

/**
 * L2Nyx FvP Merchant consumables (client items of the Morpheus client):
 * <ul>
 * <li>96001 Clan Skill Acquisition: the clan leader gets every clan skill at max level.</li>
 * <li>99991 Divine Tome of Level: the active class goes straight to level {@link #TOME_LEVEL}.</li>
 * </ul>
 */
public final class NyxConsumable implements IItemHandler
{
	public static final int CLAN_SKILLS = 96001;
	public static final int LEVEL_TOME = 99991;
	public static final int TOME_LEVEL = 85;

	/** Clan skill ids (Gracia Final pledge skills). */
	static final int FIRST_CLAN_SKILL = 370;
	static final int LAST_CLAN_SKILL = 391;

	private static final int[] ITEM_IDS = { CLAN_SKILLS, LEVEL_TOME };

	@Override
	public void useItem(L2Playable playable, L2ItemInstance item)
	{
		if (!(playable instanceof L2Player))
			return;
		final L2Player player = (L2Player)playable;

		switch (item.getItemId())
		{
			case CLAN_SKILLS:
				useClanSkills(player, item);
				break;
			case LEVEL_TOME:
				useLevelTome(player, item);
				break;
		}
	}

	private static void useClanSkills(L2Player player, L2ItemInstance item)
	{
		final L2Clan clan = player.getClan();
		if (clan == null || !player.isClanLeader())
		{
			player.sendMessage("Only a clan leader can use this item.");
			return;
		}
		if (!player.destroyItem("NyxClanSkills", item, 1, null, true))
			return;

		int added = 0;
		for (int id = FIRST_CLAN_SKILL; id <= LAST_CLAN_SKILL; id++)
		{
			final int max = SkillTable.getInstance().getMaxLevel(id);
			if (max <= 0)
				continue;
			final L2Skill skill = SkillTable.getInstance().getInfo(id, max);
			if (skill == null)
				continue;
			clan.addNewSkill(skill);
			added++;
		}

		clan.broadcastToOnlineMembers(new PledgeSkillList(clan));
		for (L2Player member : clan.getOnlineMembers(0))
			member.sendSkillList();
		player.sendMessage("Your clan learned " + added + " clan skills.");
	}

	private static void useLevelTome(L2Player player, L2ItemInstance item)
	{
		if (player.getLevel() >= TOME_LEVEL)
		{
			player.sendMessage("You are already level " + TOME_LEVEL + " or higher.");
			return;
		}
		if (!player.destroyItem("NyxLevelTome", item, 1, null, true))
			return;

		final long need = player.getStat().getExpForLevel(TOME_LEVEL) - player.getExp();
		if (need > 0)
			player.addExpAndSp(need, 0);
		player.sendMessage("You are now level " + player.getLevel() + ".");
	}

	@Override
	public int[] getItemIds()
	{
		return ITEM_IDS;
	}
}
