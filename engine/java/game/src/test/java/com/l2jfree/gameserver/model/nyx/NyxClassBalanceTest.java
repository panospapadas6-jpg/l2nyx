package com.l2jfree.gameserver.model.nyx;

import static org.junit.jupiter.api.Assertions.assertArrayEquals;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import org.junit.jupiter.api.Test;

import com.l2jfree.config.L2Properties;

class NyxClassBalanceTest
{
	@Test
	void parsesSixPositiveNumbers()
	{
		assertArrayEquals(new double[] { 1.0, 1.05, 0.9, 1.0, 0.95, 0.85, 1.0, 1.0, 1.0 },
				NyxClassBalance.parse("1.00, 1.05, 0.90, 1.00, 0.95, 0.85"), 1e-9);
		assertArrayEquals(new double[] { 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.1, 0.95, 1.2 },
				NyxClassBalance.parse("1, 1, 1, 1, 1, 1, 1.10, 0.95, 1.20"), 1e-9);
	}
	
	@Test
	void rejectsBadLines()
	{
		assertNull(NyxClassBalance.parse("1.00, 1.00"));
		assertNull(NyxClassBalance.parse("1, 1, 1, 1, 1, x"));
		assertNull(NyxClassBalance.parse("1, 1, 1, 1, 1, 0"));
		assertNull(NyxClassBalance.parse("1, 1, 1, 1, 1, 50"));
	}
	
	@Test
	void loadsByClassName()
	{
		final L2Properties p = new L2Properties();
		p.setProperty("Adventurer", "1.00, 1.00, 0.90, 1.00, 0.95, 1.00");
		p.setProperty("Duelist", "broken");
		NyxClassBalance.load(p);
		assertEquals(0.90, NyxClassBalance.factor(93, NyxClassBalance.BLOW), 1e-9);
		assertEquals(1.00, NyxClassBalance.factor(88, NyxClassBalance.PHYSICAL), 1e-9);
		assertEquals(1.00, NyxClassBalance.factor(-1, NyxClassBalance.MAGIC), 1e-9);
		NyxClassBalance.load(new L2Properties());
	}
}
