-- L2Nyx: the shipped announcement greets the players of L2Nyx. An announcement the GM already changed stays.

UPDATE announcement SET message = 'Welcome to L2Nyx! Open the L2Nyx Book or type .menu'
	WHERE message = 'Write your announcements here!';
