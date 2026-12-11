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

import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Locale;

import com.l2jfree.Config;
import com.l2jfree.gameserver.datatables.ItemTable;
import com.l2jfree.gameserver.gameobjects.L2Npc;
import com.l2jfree.gameserver.gameobjects.L2Player;
import com.l2jfree.gameserver.model.drop.L2DropCategory;
import com.l2jfree.gameserver.model.drop.L2DropData;
import com.l2jfree.gameserver.model.items.templates.L2Armor;
import com.l2jfree.gameserver.model.items.templates.L2Item;
import com.l2jfree.gameserver.model.items.templates.L2Weapon;
import com.l2jfree.gameserver.network.packets.server.NpcHtmlMessage;

/**
 * L2Nyx: the "Info of ..." window a player gets with Shift+click on a monster, like on Morpheus: a few combat stats
 * and the drop list with the chance of every drop. A drop category with many items (for example all Dynasty
 * weapons) is shown as one line so the window stays short.
 */
public final class NyxDropView
{
	/** The client refuses an HTML page longer than this. */
	private static final int MAX_HTML = 8000;

	private NyxDropView()
	{
	}

	public static void show(L2Player player, L2Npc npc)
	{
		NpcHtmlMessage html = new NpcHtmlMessage(npc.getObjectId());
		html.setHtml(build(npc));
		player.sendPacket(html);
	}

	static String build(L2Npc npc)
	{
		StringBuilder sb = new StringBuilder(4000);
		sb.append("<html><title>Info of ").append(npc.getName()).append("</title><body><center>");
		sb.append("<font color=\"LEVEL\">[Combat Stats]</font><table width=270>");
		row(sb, "Level", String.valueOf(npc.getLevel()), "MaxHP", shortNumber(npc.getMaxHp()));
		row(sb, "P.Atk.", shortNumber(npc.getPAtk(null)), "M.Atk.", shortNumber(npc.getMAtk(null, null)));
		row(sb, "P.Def.", shortNumber(npc.getPDef(null)), "M.Def.", shortNumber(npc.getMDef(null, null)));
		String respawn = "-";
		if (npc.getSpawn() != null && npc.getSpawn().getRespawnDelay() > 0)
			respawn = (npc.getSpawn().getRespawnDelay() / 1000) + " sec";
		row(sb, "Exp.", shortNumber(npc.getTemplate().getRewardExp()), "Respawn", respawn);
		sb.append("</table><br>");

		sb.append("<font color=\"LEVEL\">[Drop Info]</font><br1>");
		sb.append("<font color=\"55DD55\">100%</font> <font color=\"66CCFF\">50%+</font> ");
		sb.append("<font color=\"5599FF\">15%+</font> <font color=\"7777FF\">3%+</font> ");
		sb.append("<font color=\"FF6666\">1%+</font> <font color=\"DD4444\">1%-</font> ");
		sb.append("<font color=\"999999\">0.1%-</font>");
		sb.append("<table width=270>");

		int lines = 0;
		L2DropCategory[] cats = npc.getTemplate().getDropData();
		if (cats != null)
		{
			for (L2DropCategory cat : cats)
			{
				if (cat.isSweep())
					continue;
				List<L2DropData> drops = cat.getAllDrops();
				if (drops.isEmpty())
					continue;
				if (drops.size() > 3)
				{
					long sum = 0;
					for (L2DropData d : drops)
						sum += d.getChance();
					L2DropData first = drops.get(0);
					drop(sb, icon(first.getItemId()), groupName(drops), first.getMinDrop(), first.getMaxDrop(), sum);
					lines++;
				}
				else
				{
					for (L2DropData d : drops)
					{
						L2Item item = ItemTable.getInstance().getTemplate(d.getItemId());
						if (item == null || d.isQuestDrop())
							continue;
						drop(sb, icon(d.getItemId()), item.getName(), d.getMinDrop(), d.getMaxDrop(), d.getChance());
						lines++;
					}
				}
				if (sb.length() > MAX_HTML - 400)
					break;
			}
		}
		if (lines == 0)
			sb.append("<tr><td>This monster drops nothing.</td></tr>");
		sb.append("</table></center></body></html>");
		return sb.toString();
	}

	private static void row(StringBuilder sb, String a, String av, String b, String bv)
	{
		sb.append("<tr><td width=60><font color=\"B09878\">").append(a).append("</font></td><td width=75>").append(av);
		sb.append("</td><td width=60><font color=\"B09878\">").append(b).append("</font></td><td width=75>").append(bv);
		sb.append("</td></tr>");
	}

	private static void drop(StringBuilder sb, String icon, String name, int min, int max, long chance)
	{
		double pct = Math.min(100.0, chance * Config.RATE_DROP_ITEMS / 10000.0);
		String color = color(pct);
		sb.append("<tr><td width=36 height=36><img src=\"").append(icon).append("\" width=32 height=32></td>");
		sb.append("<td width=170><font color=\"").append(color).append("\">").append(name).append("</font><br1>");
		sb.append("<font color=\"808080\">").append(min == max ? String.valueOf(min) : min + " - " + max);
		sb.append("</font></td><td width=64 align=right><font color=\"").append(color).append("\">");
		sb.append(percent(pct)).append("</font></td></tr>");
	}

	/** Item icons from data/nyx_item_icons.csv ("id;icon"), loaded the first time a drop window opens. */
	private static volatile Map<Integer, String> _icons;
	
	static String icon(int itemId)
	{
		Map<Integer, String> icons = _icons;
		if (icons == null)
			_icons = icons = loadIcons(new File(Config.DATAPACK_ROOT, "data/nyx_item_icons.csv"));
		String icon = icons.get(itemId);
		return icon != null ? icon : "icon.etc_question_mark_i00";
	}
	
	static Map<Integer, String> loadIcons(File file)
	{
		Map<Integer, String> icons = new HashMap<Integer, String>();
		try
		{
			for (String line : Files.readAllLines(file.toPath(), StandardCharsets.UTF_8))
			{
				line = line.trim();
				int sep = line.indexOf(';');
				if (line.isEmpty() || line.startsWith("#") || sep < 1)
					continue;
				try
				{
					icons.put(Integer.parseInt(line.substring(0, sep)), line.substring(sep + 1));
				}
				catch (NumberFormatException e)
				{
					// a broken line just has no icon
				}
			}
		}
		catch (IOException e)
		{
			// no icon file: the window shows question marks
		}
		return icons;
	}
	
	static String percent(double pct)
	{
		if (pct >= 100)
			return "100%";
		if (pct >= 1)
			return String.format(Locale.ROOT, "%.0f%%", Math.floor(pct));
		if (pct >= 0.1)
			return String.format(Locale.ROOT, "%.1f%%", pct);
		return String.format(Locale.ROOT, "%.2f%%", pct);
	}

	static String color(double pct)
	{
		if (pct >= 100)
			return "55DD55";
		if (pct >= 50)
			return "66CCFF";
		if (pct >= 15)
			return "5599FF";
		if (pct >= 3)
			return "7777FF";
		if (pct >= 1)
			return "FF6666";
		if (pct > 0.1)
			return "DD4444";
		return "999999";
	}

	/** "Dynasty Weapons", "Vesper Armors" and so on: the first word the items share plus what they are. */
	static String groupName(List<L2DropData> drops)
	{
		String prefix = null;
		boolean weapons = true;
		boolean jewels = true;
		boolean armors = true;
		String last = null;
		for (L2DropData d : drops)
		{
			L2Item item = ItemTable.getInstance().getTemplate(d.getItemId());
			if (item == null)
				continue;
			String name = item.getName();
			String word = name.indexOf(' ') > 0 ? name.substring(0, name.indexOf(' ')) : name;
			if (prefix == null)
				prefix = word;
			else if (!prefix.equals(word))
				prefix = "";
			String tail = name.substring(name.lastIndexOf(' ') + 1);
			if (last == null)
				last = tail;
			else if (!last.equals(tail))
				last = "";
			if (!(item instanceof L2Armor))
				armors = false;
			if (!(item instanceof L2Weapon))
				weapons = false;
			if (!(name.contains("Ring") || name.contains("Earring") || name.contains("Necklace")))
				jewels = false;
		}
		String kind = weapons ? "Weapons" : jewels ? "Jewels" : armors ? "Armors" : "Items";
		if (prefix == null || prefix.isEmpty())
			return "Random " + (kind.equals("Items") && last != null && !last.isEmpty() ? last + "s" : kind);
		return prefix + " " + kind;
	}

	static String shortNumber(long n)
	{
		if (n >= 1000000)
			return String.format(Locale.ROOT, "%.1fkk", n / 1000000.0);
		if (n >= 10000)
			return String.format(Locale.ROOT, "%.1fk", n / 1000.0);
		return String.valueOf(n);
	}
}
