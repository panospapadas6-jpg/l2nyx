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
package com.l2jfree.gameserver.persistence;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/** L2Nyx: the PvP ranking (world.player) and the Class Path points (world.nyx_class_path). */
public final class NyxStore
{
	/** A player of the PvP ranking. */
	public record PvpRank(String name, int pvpKills)
	{
	}

	/** Points of one Class Path talent. */
	public record ClassPathPoints(int path, int node, int points)
	{
	}

	private NyxStore()
	{
	}

	/** The players with the most PvP kills, GMs left out; null when the database cannot be read. */
	public static List<PvpRank> pvpRanking(int limit)
	{
		return Transactions.withConnection("read the PvP ranking", null, con -> pvpRanking(con, limit));
	}

	static List<PvpRank> pvpRanking(Connection con, int limit) throws SQLException
	{
		List<PvpRank> ranks = new ArrayList<>();
		try (PreparedStatement statement = con.prepareStatement("SELECT name, pvp_kills FROM player "
				+ "WHERE access_level = 0 AND pvp_kills > 0 ORDER BY pvp_kills DESC, name LIMIT ?"))
		{
			statement.setInt(1, limit);
			try (ResultSet rs = statement.executeQuery())
			{
				while (rs.next())
					ranks.add(new PvpRank(rs.getString(1), rs.getInt(2)));
			}
		}
		return ranks;
	}

	/** The Class Path points of a player; none when the database cannot be read. */
	public static List<ClassPathPoints> loadClassPath(int playerId)
	{
		return Transactions.withConnection("read the Class Path of player " + playerId, List.<ClassPathPoints>of(),
				con -> loadClassPath(con, playerId));
	}

	static List<ClassPathPoints> loadClassPath(Connection con, int playerId) throws SQLException
	{
		List<ClassPathPoints> points = new ArrayList<>();
		try (PreparedStatement statement =
				con.prepareStatement("SELECT path, node, points FROM nyx_class_path WHERE player_id = ?"))
		{
			statement.setInt(1, playerId);
			try (ResultSet rs = statement.executeQuery())
			{
				while (rs.next())
					points.add(new ClassPathPoints(rs.getInt(1), rs.getInt(2), rs.getInt(3)));
			}
		}
		return points;
	}

	/** @return whether the points of the talent were saved */
	public static boolean saveClassPath(int playerId, ClassPathPoints points)
	{
		return Transactions.withConnection("save the Class Path of player " + playerId, con -> {
			try (PreparedStatement statement = con.prepareStatement("INSERT INTO nyx_class_path "
					+ "(player_id, path, node, points) VALUES (?, ?, ?, ?) "
					+ "ON CONFLICT (player_id, path, node) DO UPDATE SET points = EXCLUDED.points"))
			{
				statement.setInt(1, playerId);
				statement.setInt(2, points.path());
				statement.setInt(3, points.node());
				statement.setInt(4, points.points());
				statement.executeUpdate();
			}
		});
	}

	/** @return whether the points of the path were removed */
	public static boolean clearClassPath(int playerId, int path)
	{
		return Transactions.withConnection("clear the Class Path of player " + playerId, con -> {
			try (PreparedStatement statement =
					con.prepareStatement("DELETE FROM nyx_class_path WHERE player_id = ? AND path = ?"))
			{
				statement.setInt(1, playerId);
				statement.setInt(2, path);
				statement.executeUpdate();
			}
		});
	}
}
