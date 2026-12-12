package com.l2jfree.gameserver.model.nyx;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.Iterator;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

@DisplayName("Shop enchant levels")
class NyxShopEnchantTest
{
	@Test
	@DisplayName("each tier has its own range")
	void ranges()
	{
		assertThat(NyxShopEnchant.range(9416, "Dynasty Breast Plate")).containsExactly(15, 20);
		assertThat(NyxShopEnchant.range(13457, "Vesper Cutter")).containsExactly(11, 15);
		assertThat(NyxShopEnchant.range(80175, "Titanium Razors")).containsExactly(8, 11);
		assertThat(NyxShopEnchant.range(71031, "Titanium Breastplate")).containsExactly(8, 11);
		assertThat(NyxShopEnchant.range(13435, "Vesper Noble Breastplate")).containsExactly(11, 15);
		assertThat(NyxShopEnchant.range(90000, "Dread Slayer")).isNull();
	}
	
	@Test
	@DisplayName("the roll starts at the minimum and never passes the maximum")
	void roll()
	{
		Iterator<Integer> fail = List.of(99).iterator();
		assertThat(NyxShopEnchant.roll(new int[] { 15, 20 }, fail::next)).isEqualTo(15);
		Iterator<Integer> twice = List.of(0, 0, 99).iterator();
		assertThat(NyxShopEnchant.roll(new int[] { 15, 20 }, twice::next)).isEqualTo(17);
		assertThat(NyxShopEnchant.roll(new int[] { 8, 11 }, () -> 0)).isEqualTo(11);
	}
}
