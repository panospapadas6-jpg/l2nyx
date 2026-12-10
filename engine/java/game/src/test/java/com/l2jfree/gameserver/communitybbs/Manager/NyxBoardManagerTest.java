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

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

class NyxBoardManagerTest
{
	@Test
	@DisplayName("page numbers below one or not numbers open the first page")
	void parsesPages()
	{
		assertThat(NyxBoardManager.parsePage("3")).isEqualTo(3);
		assertThat(NyxBoardManager.parsePage(" 2 ")).isEqualTo(2);
		assertThat(NyxBoardManager.parsePage("0")).isEqualTo(1);
		assertThat(NyxBoardManager.parsePage("-4")).isEqualTo(1);
		assertThat(NyxBoardManager.parsePage("abc")).isEqualTo(1);
	}

	@Test
	@DisplayName("whole rates show without decimals, others keep them")
	void formatsRates()
	{
		assertThat(NyxBoardManager.rate(9300f)).isEqualTo("9300");
		assertThat(NyxBoardManager.rate(1.75f)).isEqualTo("1.75");
	}
}
