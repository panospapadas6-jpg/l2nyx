# L2Nyx client tools (Gracia Final)

Build the L2Nyx `system` files from a retail English Gracia Final system (decoded with
`l2encdec -l -c decode -p 413`) and encode them with `l2encdec -c encode -p 413`.

- `build_nyx_system.py`: ItemName-e, EtcItemgrp, Weapongrp, Armorgrp. Every server item that the retail
  client does not know (ores, bars, runes, chests, tokens, Titanium/Dread) gets a record cloned from a retail
  item with a similar look (`equip_map.json`, `ETC_BASE`) and its server name.
- `build_skills.py`: SkillName-e and Skillgrp with the L2Nyx skills.
- `struct_reader.py`: reads the record layouts of [L2ClientDat](https://github.com/MobiusDevelopment/L2ClientDat)
  (`dist/data/structure/dats`); `weapongrp_gf.xml` and `skillgrp_gf.xml` are its Epilogue layouts fixed for GF.

No client data is kept in this repository: the inputs come from the client.
