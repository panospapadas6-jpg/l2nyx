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

import com.l2jfree.gameserver.gameobjects.L2Playable;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.handler.IItemHandler;
import com.l2jfree.gameserver.instancemanager.QuestManager;
import com.l2jfree.gameserver.model.items.L2ItemInstance;
import com.l2jfree.gameserver.model.quest.Quest;
import com.l2jfree.gameserver.network.packets.server.ActionFailed;

/**
 * L2Nyx: the Nyx Book. Using it opens the L2Nyx panel, which the datapack script
 * {@value #PANEL_SCRIPT} draws. The panel's buttons send bypasses that start with
 * {@value #BYPASS_PREFIX}; they reach the same script, anywhere in the world.
 */
public final class NyxBook implements IItemHandler
{
	/** The newbie guide every new character gets; L2Nyx uses it as the Nyx Book. */
	public static final int NYX_BOOK = 5588;
	/** The datapack script that draws the panel. */
	public static final String PANEL_SCRIPT = "9101_NyxPanel";
	/** Bypasses for the panel start with this. */
	public static final String BYPASS_PREFIX = "_nyx";
	
	private static final int[] ITEM_IDS = { NYX_BOOK };
	
	@Override
	public void useItem(L2Playable playable, L2ItemInstance item)
	{
		if (!(playable instanceof L2Player))
			return;
		
		final L2Player player = (L2Player)playable;
		onBypass(player, "main");
		player.sendPacket(ActionFailed.STATIC_PACKET);
	}
	
	/** Passes one panel event to the panel script, which answers with the next page. */
	public static void onBypass(L2Player player, String event)
	{
		final Quest panel = QuestManager.getInstance().getQuest(PANEL_SCRIPT);
		if (panel == null)
		{
			player.sendMessage("The Nyx Book is not available right now.");
			return;
		}
		panel.notifyEvent(event.isEmpty() ? "main" : event, null, player);
	}
	
	@Override
	public int[] getItemIds()
	{
		return ITEM_IDS;
	}
}
