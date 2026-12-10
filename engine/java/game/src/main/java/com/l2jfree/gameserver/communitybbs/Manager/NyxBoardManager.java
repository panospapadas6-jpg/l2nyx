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
package com.l2jfree.gameserver.communitybbs.Manager;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import com.l2jfree.Config;
import com.l2jfree.L2DatabaseFactory;
import com.l2jfree.gameserver.GameServer;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.model.entity.events.AutomatedTvT;
import com.l2jfree.gameserver.model.world.L2World;

/**
 * L2Nyx: the Community Board (Alt+B) home, with the server rates, the players online, the events and
 * the PvP ranking. Commands: _bbshome, _bbsnyx;online;page, _bbsnyx;events, _bbsnyx;pvp.
 */
public final class NyxBoardManager extends BaseBBSManager
{
	private static final Logger _log = LoggerFactory.getLogger(NyxBoardManager.class);

	/** Players shown on one page of the online list. */
	static final int PLAYERS_PER_PAGE = 50;
	/** Columns of the online list. */
	static final int COLUMNS = 5;

	private NyxBoardManager()
	{
	}

	@Override
	public void parsecmd(String command, L2Player activeChar)
	{
		final String[] parts = command.split(";");
		final String page = parts.length > 1 ? parts[1] : "home";
		if ("online".equals(page))
			separateAndSend(online(parts.length > 2 ? parsePage(parts[2]) : 1), activeChar);
		else if ("events".equals(page))
			separateAndSend(events(), activeChar);
		else if ("pvp".equals(page))
			separateAndSend(pvpRanking(), activeChar);
		else
			separateAndSend(home(activeChar), activeChar);
	}

	@Override
	public void parsewrite(String ar1, String ar2, String ar3, String ar4, String ar5, L2Player activeChar)
	{
	}

	static int parsePage(String value)
	{
		try
		{
			return Math.max(1, Integer.parseInt(value.trim()));
		}
		catch (NumberFormatException e)
		{
			return 1;
		}
	}

	private static String header(String title)
	{
		final StringBuilder sb = new StringBuilder(512);
		sb.append("<html><body><br><center>");
		sb.append("<font color=\"LEVEL\">L2Nyx</font> - ").append(title).append("<br>");
		sb.append("<table width=700><tr>");
		sb.append(tab("Home", "_bbshome"));
		sb.append(tab("Online", "_bbsnyx;online;1"));
		sb.append(tab("Events", "_bbsnyx;events"));
		sb.append(tab("PvP Ranking", "_bbsnyx;pvp"));
		sb.append(tab("Clan", "_bbsclan"));
		sb.append("</tr></table><br>");
		return sb.toString();
	}

	private static String tab(String name, String bypass)
	{
		return "<td align=center><button value=\"" + name + "\" action=\"bypass " + bypass
				+ "\" width=120 height=24 back=\"L2UI_ct1.button_df\" fore=\"L2UI_ct1.button_df\"></td>";
	}

	private static String nyxButton(String name, String event)
	{
		return "<td align=center><button value=\"" + name + "\" action=\"bypass _nyx " + event
				+ "\" width=130 height=24 back=\"L2UI_ct1.button_df\" fore=\"L2UI_ct1.button_df\"></td>";
	}

	private static String footer()
	{
		return "</center></body></html>";
	}

	static String rate(float value)
	{
		return value == Math.rint(value) ? String.valueOf((long)value) : String.valueOf(value);
	}

	private static String home(L2Player player)
	{
		final StringBuilder sb = new StringBuilder(4096);
		sb.append(header("Home"));
		sb.append("Welcome, <font color=\"LEVEL\">").append(player.getName()).append("</font>.<br>");
		final String started =
				new SimpleDateFormat("EEE dd MMM yyyy HH:mm").format(GameServer.getStartedTime().getTime());
		sb.append("Server restarted: ").append(started).append("<br><br>");
		sb.append("<table width=500 bgcolor=000000>");
		sb.append("<tr><td>XP Rate: ").append(rate(Config.RATE_XP)).append("</td><td>Party XP Rate: ")
				.append(rate(Config.RATE_PARTY_XP)).append("</td></tr>");
		sb.append("<tr><td>SP Rate: ").append(rate(Config.RATE_SP)).append("</td><td>Adena Rate: ")
				.append(rate(Config.RATE_DROP_ADENA)).append("</td></tr>");
		sb.append("<tr><td>Drop Rate: ").append(rate(Config.RATE_DROP_ITEMS)).append("</td><td>Spoil Rate: ")
				.append(rate(Config.RATE_DROP_SPOIL)).append("</td></tr>");
		sb.append("</table><br>");
		sb.append("<font color=\"00FF66\">").append(L2World.getInstance().getAllPlayersCount())
				.append(" player(s) online</font><br><br>");
		sb.append("Quick menu<br><table width=560><tr>");
		sb.append(nyxButton("Buffer", "buffs"));
		sb.append(nyxButton("Teleport", "teleport"));
		sb.append(nyxButton("Shop", "shop"));
		sb.append(nyxButton("Stats", "stats"));
		sb.append("</tr></table><br>");
		sb.append("Type <font color=\"LEVEL\">.menu</font> or open the <font color=\"LEVEL\">L2Nyx Book</font> for the full panel.");
		sb.append(footer());
		return sb.toString();
	}

	private static String online(int page)
	{
		final List<String> names = new ArrayList<String>();
		for (L2Player p : L2World.getInstance().getAllPlayers())
			if (p != null && !p.isGM() && p.getAppearance() != null && !p.getAppearance().isInvisible())
				names.add(p.getName());
		Collections.sort(names, String.CASE_INSENSITIVE_ORDER);

		final int pages = Math.max(1, (names.size() + PLAYERS_PER_PAGE - 1) / PLAYERS_PER_PAGE);
		page = Math.min(page, pages);
		final int from = (page - 1) * PLAYERS_PER_PAGE;
		final int to = Math.min(names.size(), from + PLAYERS_PER_PAGE);

		final StringBuilder sb = new StringBuilder(4096);
		sb.append(header("Players Online"));
		sb.append(names.size()).append(" player(s) online<br><br>");
		sb.append("<table width=650>");
		for (int i = from; i < to; i++)
		{
			if ((i - from) % COLUMNS == 0)
				sb.append("<tr>");
			sb.append("<td width=130>").append(names.get(i)).append("</td>");
			if ((i - from) % COLUMNS == COLUMNS - 1 || i == to - 1)
				sb.append("</tr>");
		}
		sb.append("</table><br><table width=300><tr>");
		if (page > 1)
			sb.append(tab("Prev", "_bbsnyx;online;" + (page - 1)));
		sb.append("<td align=center>Page ").append(page).append(" / ").append(pages).append("</td>");
		if (page < pages)
			sb.append(tab("Next", "_bbsnyx;online;" + (page + 1)));
		sb.append("</tr></table>");
		sb.append(footer());
		return sb.toString();
	}

	private static String events()
	{
		final StringBuilder sb = new StringBuilder(2048);
		sb.append(header("Events"));
		sb.append("<table width=500 bgcolor=000000>");
		sb.append("<tr><td width=200><font color=\"LEVEL\">Team vs Team</font></td><td>")
				.append(AutomatedTvT.getStatusText()).append("</td></tr>");
		sb.append("<tr><td>Players registered</td><td>").append(AutomatedTvT.getParticipantCount()).append("</td></tr>");
		if (Config.AUTO_TVT_ENABLED)
		{
			sb.append("<tr><td>Every</td><td>").append(Config.AUTO_TVT_DELAY_BETWEEN_EVENTS / 60000L)
					.append(" minutes</td></tr>");
			sb.append("<tr><td>Levels</td><td>").append(Config.AUTO_TVT_LEVEL_MIN).append(" - ")
					.append(Config.AUTO_TVT_LEVEL_MAX).append("</td></tr>");
		}
		sb.append("</table><br>");
		sb.append("Join with <font color=\"LEVEL\">.jointvt</font> while registration is open.<br>");
		sb.append("Every kill in an event gives a PvP Token, like any PvP kill.<br><br>");
		sb.append("<font color=\"808080\">Coming next: Capture The Flag, Domination, Deathmatch.</font>");
		sb.append(footer());
		return sb.toString();
	}

	private static String pvpRanking()
	{
		final StringBuilder sb = new StringBuilder(2048);
		sb.append(header("PvP Ranking"));
		sb.append("<table width=400 bgcolor=000000><tr><td width=40>#</td><td width=220>Name</td><td>PvP</td></tr>");
		Connection con = null;
		try
		{
			con = L2DatabaseFactory.getInstance().getConnection();
			final PreparedStatement ps =
					con.prepareStatement("SELECT name, pvp_kills FROM player WHERE access_level = 0 AND pvp_kills > 0"
							+ " ORDER BY pvp_kills DESC, name LIMIT 20");
			final ResultSet rs = ps.executeQuery();
			int rank = 0;
			while (rs.next())
			{
				rank++;
				sb.append("<tr><td>").append(rank).append("</td><td>").append(rs.getString(1)).append("</td><td>")
						.append(rs.getInt(2)).append("</td></tr>");
			}
			rs.close();
			ps.close();
			if (rank == 0)
				sb.append("<tr><td></td><td>No PvP kills yet.</td><td></td></tr>");
		}
		catch (Exception e)
		{
			_log.warn("NyxBoard: could not read the PvP ranking", e);
			sb.append("<tr><td></td><td>The ranking is not available right now.</td><td></td></tr>");
		}
		finally
		{
			L2DatabaseFactory.close(con);
		}
		sb.append("</table>");
		sb.append(footer());
		return sb.toString();
	}

	public static NyxBoardManager getInstance()
	{
		return SingletonHolder._instance;
	}

	@SuppressWarnings("synthetic-access")
	private static class SingletonHolder
	{
		protected static final NyxBoardManager _instance = new NyxBoardManager();
	}
}
