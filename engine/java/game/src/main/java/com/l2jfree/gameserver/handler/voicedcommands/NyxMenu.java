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
package com.l2jfree.gameserver.handler.voicedcommands;

import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.handler.IVoicedCommandHandler;
import com.l2jfree.gameserver.handler.items.NyxBook;

/** L2Nyx: .menu and .nyx open the Nyx Book panel, the same as using the Nyx Book. */
public class NyxMenu implements IVoicedCommandHandler
{
	private static final String[] VOICED_COMMANDS = { "menu", "nyx" };
	
	@Override
	public boolean useVoicedCommand(String command, L2Player activeChar, String target)
	{
		NyxBook.onBypass(activeChar, "main");
		return true;
	}
	
	@Override
	public String[] getVoicedCommandList()
	{
		return VOICED_COMMANDS;
	}
}
