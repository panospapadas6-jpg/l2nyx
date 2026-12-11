package com.l2jfree.gameserver.model.nyx;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.File;
import java.nio.file.Files;
import java.util.Map;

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
	
	@Test
	@DisplayName("item icons are read from the id;icon file")
	void icons() throws Exception
	{
		File f = File.createTempFile("icons", ".csv");
		f.deleteOnExit();
		Files.writeString(f.toPath(), "# comment\n57;icon.etc_adena_i00\nbroken\n4357;icon.etc_magic_coin_silver_i02\n");
		Map<Integer, String> icons = NyxDropView.loadIcons(f);
		assertThat(icons).containsEntry(57, "icon.etc_adena_i00").containsEntry(4357, "icon.etc_magic_coin_silver_i02").hasSize(2);
		assertThat(NyxDropView.loadIcons(new File("no-such-file.csv"))).isEmpty();
	}
}
