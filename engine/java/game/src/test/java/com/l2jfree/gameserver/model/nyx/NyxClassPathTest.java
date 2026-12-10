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

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class NyxClassPathTest
{
	@Test
	@DisplayName("two points for every level after 85")
	void pointsByLevel()
	{
		assertThat(NyxClassPath.totalPoints(70)).isZero();
		assertThat(NyxClassPath.totalPoints(85)).isZero();
		assertThat(NyxClassPath.totalPoints(91)).isEqualTo(12);
		assertThat(NyxClassPath.totalPoints(95)).isEqualTo(20);
	}
	
	@Test
	@DisplayName("the tree: branches under the root, two talents under each branch, two ultimates under each talent")
	void tree()
	{
		assertThat(NyxClassPath.parent(0)).isEqualTo(-1);
		assertThat(NyxClassPath.parent(1)).isZero();
		assertThat(NyxClassPath.parent(2)).isZero();
		assertThat(NyxClassPath.parent(4)).isEqualTo(1);
		assertThat(NyxClassPath.parent(5)).isEqualTo(2);
		assertThat(NyxClassPath.parent(7)).isEqualTo(3);
		assertThat(NyxClassPath.parent(14)).isEqualTo(6);
		assertThat(NyxClassPath.branch(12)).isEqualTo(2);
		assertThat(NyxClassPath.branch(8)).isEqualTo(1);
	}
	
	@Test
	@DisplayName("a talent needs its parent, a free point, and only one side of a path")
	void rules()
	{
		NyxClassPath.Points p = new NyxClassPath.Points();
		assertThat(p.cannotAdd(0, 1, 95)).contains("first");
		assertThat(p.cannotAdd(0, 0, 85)).contains("no path points");
		assertThat(p.cannotAdd(0, 0, 95)).isNull();
		p.add(0, 0);
		p.add(0, 1);
		assertThat(p.cannotAdd(0, 2, 95)).contains("left and the right");
		assertThat(p.cannotAdd(1, 0, 95)).isNull();
		p.add(0, 1);
		p.add(0, 1);
		assertThat(p.cannotAdd(0, 1, 95)).contains("maximum");
		p.clear(0);
		assertThat(p.spent()).isZero();
	}
	
	@Test
	@DisplayName("every path has fifteen talents and the ultimates take one point")
	void paths()
	{
		for (NyxClassPath.Path path : NyxClassPath.PATHS)
		{
			assertThat(path.nodes).hasSize(NyxClassPath.NODES);
			for (int i = 0; i < NyxClassPath.NODES; i++)
				assertThat(path.nodes[i].max).isEqualTo(i < 7 ? 3 : 1);
		}
	}
}
