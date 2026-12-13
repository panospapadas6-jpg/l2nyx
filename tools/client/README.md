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

## L2Nyx icons (`icons/`)

Own icons for the Titanium (blue) and Dread (red) items, in our own texture package `SysTextures/L2NyxIcon.utx`.

1. `make_icons.py`: recolors the retail base icons (exported to `base/*.png` from a decrypted `Icon.utx`) into
   `new/*.png` and writes `plan.json` (item id -> icon slot -> new texture name).
2. `build_pkg.py`: packs `new/*.png` as 32x32 DXT1 textures into `L2NyxIcon.utx` (Lineage2Ver121), using one
   retail icon texture as the layout template.
3. `apply_icons.py plan.json`: points the Weapongrp/Armorgrp records at `L2NyxIcon.<name>`; then encode with
   `l2encdec -c encode -p 413`.

`ue2.py`/`tex.py`/`dxt.py`: Unreal 2 package reader, texture properties, DXT1 decoder and encoder.

## L2Nyx weapon looks (`icons/wtex_build.py`)

Titanium weapons keep the Vesper shapes, Dread weapons use the Dynasty shapes (`equip_map.json`); both get our
Armor: Dread armor uses the darker `dreadarmor` scheme, Titanium armor `titanium`, built per race texture package (`L2NyxArm<Race>.utx`, `apply_armor_materials.py`).
own recolored materials in `SysTextures/L2NyxWeaponTex.utx` (Titanium silver-blue, Dread black-crimson).

1. `wtex_build.py <decoded LineageWeaponsTex.utx> jobs.json L2NyxWeaponTex.utx`: clones each listed retail material
   (FinalBlend/Shader/TexEnvMap...) into our package; the diffuse textures are recolored (`dxtnp.py`: DXT1/3/5
   decoder and encoder), every other texture stays an import of LineageWeaponsTex. Writes `<out>.map.json`.
2. `apply_shapes.py` (after build_nyx_system): Dread records are cloned from Dynasty (enchant glow, grade) and
   get the Infinity meshes/textures/icons, so they look like Infinity without the hero aura.
3. `apply_materials.py L2NyxWeaponTex.utx.map.json`: points the Titanium/Dread Weapongrp records at the new materials.

### Farm-zone crash (Dec 2026): a damaged Sounds/ItemSound2.uax
The client closed near the Cemetery and outside Giran, always in Engine.dll at FWaveModInfo::ReadWaveInfo
(offset 0x2ffc6b): a 124 KB block of zeros in ItemSound2.uax (memorial_1, castle_wall_falldown_4), made
when the client was copied. The intact file from the Gracia Final download fixed it; our weapon/armor
materials were not the cause. To check a client for this: look for long runs of 0x00 in the (XOR-encoded)
packages, which never happen in an intact one.
