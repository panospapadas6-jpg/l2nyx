package com.l2jfree.gameserver.model.nyx;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

@DisplayName("Shift+click drop window")
class NyxDropViewTest
{
	@Test
	@DisplayName("chances are written like on Morpheus")
	void percent()
	{
		assertThat(NyxDropView.percent(100)).isEqualTo("100%");
		assertThat(NyxDropView.percent(7.5)).isEqualTo("7%");
		assertThat(NyxDropView.percent(0.5)).isEqualTo("0.5%");
		assertThat(NyxDropView.percent(0.04)).isEqualTo("0.04%");
	}

	@Test
	@DisplayName("sure drops are green and rare drops grey")
	void color()
	{
		assertThat(NyxDropView.color(100)).isEqualTo("55DD55");
		assertThat(NyxDropView.color(2)).isEqualTo("FF6666");
		assertThat(NyxDropView.color(0.1)).isEqualTo("999999");
	}

	@Test
	@DisplayName("big numbers are short")
	void shortNumber()
	{
		assertThat(NyxDropView.shortNumber(950)).isEqualTo("950");
		assertThat(NyxDropView.shortNumber(300000)).isEqualTo("300.0k");
		assertThat(NyxDropView.shortNumber(3000000)).isEqualTo("3.0kk");
	}
}
