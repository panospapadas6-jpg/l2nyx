package com.l2jfree.gameserver.model.nyx;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

@DisplayName("Jewel set bonuses")
class NyxJewelSetsTest
{
	@Test
	@DisplayName("three Vesper jewels give the set, +15 on all of them gives the damage reduction")
	void vesper()
	{
		assertThat(NyxJewelSets.bonuses(new int[] { 14163, 0, 14164, 14165, 0 }, new int[] { 0, 0, 0, 0, 0 }))
				.containsExactly(true, false, false);
		assertThat(NyxJewelSets.bonuses(new int[] { 14163, 14163, 14164, 14165, 14165 }, new int[] { 15, 16, 15, 20, 15 }))
				.containsExactly(true, true, false);
		assertThat(NyxJewelSets.bonuses(new int[] { 14163, 0, 14164, 0, 0 }, new int[] { 20, 0, 20, 0, 0 }))
				.containsExactly(false, false, false);
	}
	
	@Test
	@DisplayName("five Dynasty jewels at +17 give the Dynasty set")
	void dynasty()
	{
		assertThat(NyxJewelSets.bonuses(new int[] { 9455, 9455, 9456, 9457, 9457 }, new int[] { 17, 17, 17, 17, 17 }))
				.containsExactly(false, false, true);
		assertThat(NyxJewelSets.bonuses(new int[] { 9455, 9455, 9456, 9457, 9457 }, new int[] { 17, 17, 16, 17, 17 }))
				.containsExactly(false, false, false);
	}
}
