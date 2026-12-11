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

import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

import com.l2jfree.Config;
import com.l2jfree.gameserver.GameServer;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.model.entity.events.AutomatedTvT;
import com.l2jfree.gameserver.model.nyx.NyxClassPath;
import com.l2jfree.gameserver.model.world.L2World;
import com.l2jfree.gameserver.persistence.NyxStore;

/**
 * L2Nyx: the Community Board (Alt+B) home, with the server rates, the players online, the events and
 * the PvP ranking. Commands: _bbshome, _bbsnyx;online;page, _bbsnyx;events, _bbsnyx;pvp.
 */
public final class NyxBoardManager extends BaseBBSManager
{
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
		else if ("eventjoin".equals(page))
		{
			AutomatedTvT.getInstance().registerPlayer(activeChar);
			separateAndSend(events(), activeChar);
		}
		else if ("eventleave".equals(page))
		{
			AutomatedTvT.getInstance().cancelRegistration(activeChar);
			separateAndSend(events(), activeChar);
		}
		else if ("pvp".equals(page))
			separateAndSend(pvpRanking(), activeChar);
		else if ("cp".equals(page))
		{
			if (parts.length > 2)
				separateAndSend(classPath(activeChar, parsePath(parts[2]), null), activeChar);
			else
				separateAndSend(classPathIndex(activeChar), activeChar);
		}
		else if ("cpadd".equals(page) && parts.length > 3)
		{
			final int path = parsePath(parts[2]);
			final String reason = NyxClassPath.addPoint(activeChar, path, parsePage(parts[3]) - 1);
			separateAndSend(classPath(activeChar, path, reason), activeChar);
		}
		else if ("cpclear".equals(page) && parts.length > 2)
		{
			final int path = parsePath(parts[2]);
			NyxClassPath.clearPath(activeChar, path);
			separateAndSend(classPath(activeChar, path, "The points of this path are back."), activeChar);
		}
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
		sb.append(tab("Class Path", "_bbsnyx;cp"));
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
		sb.append("<tr><td width=200><font color=\"LEVEL\">").append(AutomatedTvT.getRoundName())
				.append("</font></td><td>").append(AutomatedTvT.getStatusText()).append("</td></tr>");
		sb.append("<tr><td>Players registered</td><td>").append(AutomatedTvT.getParticipantCount()).append("</td></tr>");
		if (Config.AUTO_TVT_ENABLED)
		{
			sb.append("<tr><td>Every</td><td>").append(Config.AUTO_TVT_DELAY_BETWEEN_EVENTS / 60000L)
					.append(" minutes</td></tr>");
			sb.append("<tr><td>Levels</td><td>").append(Config.AUTO_TVT_LEVEL_MIN).append(" - ")
					.append(Config.AUTO_TVT_LEVEL_MAX).append("</td></tr>");
		}
		sb.append("</table><br>");
		sb.append("<table width=300><tr>").append(tab("Register", "_bbsnyx;eventjoin"))
				.append(tab("Unregister", "_bbsnyx;eventleave")).append("</tr></table><br>");
		sb.append("Or type <font color=\"LEVEL\">.jointvt</font> while registration is open.<br><br>");
		sb.append("The rounds rotate: <font color=\"LEVEL\">Team vs Team</font>, ");
		sb.append("<font color=\"LEVEL\">Capture the Flag</font> (walk onto the enemy flag, bring it to yours), ");
		sb.append("<font color=\"LEVEL\">Siege</font> (Team 1 defends the Siege Crystal, the rest destroy it).<br>");
		sb.append("Every enemy kill: 1 Event Kill Token and double PvP Tokens. A captured flag: 3 Event Kill Tokens.<br>");
		sb.append("The winner team gets PvP Tokens, a Medal of Victory and a Glittering Medal.");
		sb.append(footer());
		return sb.toString();
	}

	private static String pvpRanking()
	{
		final StringBuilder sb = new StringBuilder(2048);
		sb.append(header("PvP Ranking"));
		sb.append("<table width=400 bgcolor=000000><tr><td width=40>#</td><td width=220>Name</td><td>PvP</td></tr>");
		final List<NyxStore.PvpRank> ranks = NyxStore.pvpRanking(20);
		if (ranks == null)
			sb.append("<tr><td></td><td>The ranking is not available right now.</td><td></td></tr>");
		else if (ranks.isEmpty())
			sb.append("<tr><td></td><td>No PvP kills yet.</td><td></td></tr>");
		else
			for (int i = 0; i < ranks.size(); i++)
				sb.append("<tr><td>").append(i + 1).append("</td><td>").append(ranks.get(i).name())
						.append("</td><td>").append(ranks.get(i).pvpKills()).append("</td></tr>");
		sb.append("</table>");
		sb.append(footer());
		return sb.toString();
	}

	static int parsePath(String value)
	{
		return Math.min(NyxClassPath.PATHS.length - 1, parsePage(value) - 1);
	}
	
	private static String pointsLine(L2Player player)
	{
		final int total = NyxClassPath.totalPoints(player.getLevel());
		final int left = total - NyxClassPath.of(player).spent();
		return "Remaining points: <font color=\"LEVEL\">" + Math.max(0, left) + "</font> of " + total + "<br>";
	}
	
	private static String classPathIndex(L2Player player)
	{
		final StringBuilder sb = new StringBuilder(2048);
		sb.append(header("Class Path"));
		sb.append(pointsLine(player));
		sb.append("<br><table width=560><tr>");
		for (int i = 0; i < NyxClassPath.PATHS.length; i++)
			sb.append(tab(NyxClassPath.PATHS[i].name, "_bbsnyx;cp;" + (i + 1)));
		sb.append("</tr></table><br>");
		sb.append("You get ").append(NyxClassPath.POINTS_PER_LEVEL).append(" path points for every level after ")
				.append(NyxClassPath.START_LEVEL).append(". Spend them in the four paths;<br1>");
		sb.append("you can combine paths, but not the left and the right side of the same path.");
		sb.append(footer());
		return sb.toString();
	}
	
	private static String nodeButton(L2Player player, int path, int node, int width)
	{
		final NyxClassPath.Node n = NyxClassPath.PATHS[path].nodes[node];
		final int pts = NyxClassPath.of(player).get(path, node);
		final String color = pts > 0 ? "00FF66" : "A0A0A0";
		return "<td align=center width=" + width + "><font color=\"" + color + "\">" + pts + "/" + n.max + "</font><br1>"
				+ "<button value=\"" + n.label + "\" action=\"bypass _bbsnyx;cpadd;" + (path + 1) + ";" + (node + 1)
				+ "\" width=" + (width - 6) + " height=22 back=\"L2UI_ct1.button_df\" fore=\"L2UI_ct1.button_df\"></td>";
	}
	
	private static String classPath(L2Player player, int path, String message)
	{
		final NyxClassPath.Path p = NyxClassPath.PATHS[path];
		final StringBuilder sb = new StringBuilder(8192);
		sb.append(header(p.name + " Path"));
		sb.append(pointsLine(player));
		if (message != null)
			sb.append("<font color=\"FF9955\">").append(message).append("</font><br>");
		sb.append("<br><table width=720>");
		sb.append("<tr>").append(nodeButton(player, path, 0, 720)).append("</tr></table>");
		sb.append("<table width=720><tr>").append(nodeButton(player, path, 1, 360)).append(nodeButton(player, path, 2, 360))
				.append("</tr></table>");
		sb.append("<table width=720><tr>");
		for (int node = 3; node <= 6; node++)
			sb.append(nodeButton(player, path, node, 180));
		sb.append("</tr></table><table width=720><tr>");
		for (int node = 7; node < NyxClassPath.NODES; node++)
			sb.append(nodeButton(player, path, node, 90));
		sb.append("</tr></table><br>");
		sb.append("<table width=600 bgcolor=000000>");
		for (int node = 7; node < NyxClassPath.NODES; node++)
			sb.append("<tr><td width=160><font color=\"LEVEL\">").append(p.nodes[node].label).append("</font></td><td>")
					.append(p.nodes[node].description).append("</td></tr>");
		sb.append("</table><br><table width=400><tr>");
		sb.append(tab("Clear Path", "_bbsnyx;cpclear;" + (path + 1)));
		sb.append(tab("All Paths", "_bbsnyx;cp"));
		sb.append("</tr></table>");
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
