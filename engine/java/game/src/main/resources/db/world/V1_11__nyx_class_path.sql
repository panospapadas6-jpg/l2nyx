-- L2Nyx: Class Path, the talent points a player has spent (NyxClassPath).

CREATE TABLE nyx_class_path (
	player_id integer NOT NULL REFERENCES player ON DELETE CASCADE,
	path smallint NOT NULL CHECK (path BETWEEN 0 AND 3),
	node smallint NOT NULL CHECK (node BETWEEN 0 AND 14),
	points smallint NOT NULL CHECK (points BETWEEN 0 AND 3),
	PRIMARY KEY (player_id, path, node)
);
COMMENT ON TABLE nyx_class_path IS 'L2Nyx Class Path: the points a player has put in each talent. A missing row means no points.';
COMMENT ON COLUMN nyx_class_path.player_id IS 'Player who spent the points.';
COMMENT ON COLUMN nyx_class_path.path IS 'Path: 0 Offense, 1 Magic, 2 Defense, 3 Utility (NyxClassPath.PATHS).';
COMMENT ON COLUMN nyx_class_path.node IS 'Talent in the path: 0 root, 1-2 branches, 3-6 lower talents, 7-14 ultimates.';
COMMENT ON COLUMN nyx_class_path.points IS 'Points in the talent: up to 3, ultimates 1.';
