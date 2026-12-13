# L2Nyx

Lineage 2 **Gracia Final (CT2.3)** PvP server, σε στυλ «Pride» (σαν τον L2Morpheus).

## Πώς είναι στημένο

- **Βάση:** L2JFree 3.3.2, Gracia Final, protocol 83–87, Java 25, PostgreSQL. Η πηγή και το commit της είναι στο αρχείο `UPSTREAM`.
- **Build:** κάθε push στο `main` κάνει compile και tests στο GitHub Actions και βγάζει Docker image στο `ghcr.io/panospapadas6-jpg/l2nyx:edge`.
- **Εκκίνηση:** `cd deploy` και μετά `docker compose up -d --wait` (login 2106, game 7777).

## Πλάνο

| # | Στάδιο | Κατάσταση |
|---|--------|-----------|
| 1 | Βάση: επιλογή και τεστ ενός Gracia Final source | ✅ L2JFree 3.3.2 ([l2go/l2jfree](https://github.com/l2go/l2jfree)), build και εκκίνηση πέτυχαν |
| 2 | Test server στο PC (Docker Desktop + PostgreSQL), login με τον client | ✅ ο server τρέχει στο PC και ο πρώτος παίκτης μπήκε (10/12/2026) |
| 3 | Βασικά: rates, level cap, buffer με schemes, shops, Community Board | ⏳ επόμενο |
| 4 | Progression: Advanced Items merchant (upgrade), custom set Nyx, instances με PvP requirement | ⬜ |
| 5 | Extras: Dress Me, events, ranking, donation coins, account lock | ⬜ |
| 6 | Client patch: system, custom items στα .dat, login screen / logo L2Nyx | ⬜ |
| 7 | Άνοιγμα: VPS, website, Discord, anti-bot | ⬜ |

## Features-στόχος (από ανάλυση του L2Morpheus)

### Γενικά
- PvP server, Gracia Final
- Level cap πάνω από 85 (Morpheus: 91), ενισχυμένα stats
- Max 2 παράθυρα ανά παίκτη (box limit)
- Account lock (κλείδωμα λογαριασμού για ασφάλεια)
- Items που λήγουν (limited-time items)

### Community Board (Alt+B)
- Dress Me (αλλαγή εμφάνισης χωρίς αλλαγή stats)
- Raid Info (status των bosses)
- Clan Info
- User Commands
- Donation Coins
- Auction Seller
- Class Path
- Events

### NPC
- **Buffer (Cat Prophet):** Heal, Dispel, General Buffs 1/2, Dances, Songs, Resists, Summon Buffs, Special, προσωπικά schemes, έτοιμα πακέτα Fighter / Evasion / Shield / Mage, όριο buffs ανά class
- **Advanced Items merchant (Mysterious Merchant):**
  - ✅ **Στο L2Nyx (11/12):** NPC 90003 στο Giran. Αγορά Dynasty όπλων/πανοπλιών/κοσμημάτων με Silver και Blue Eva. Upgrade Dynasty → Vesper με το μισό enchant (`L2NyxHalfEnchantMultisells`), Scrolls, όλα τα Forgotten Scrolls (5000 Silver + 2000 Blue Eva + 1 PvP Token) και Misc (Fenrir, Dragon Bugle, Formal Wear)
  - ✅ **Titanium και Dread (11/12, μόνο για δοκιμή):** όπλα Titanium (80175–80190, Shield 80232, Sigil 80230), όπλα Dread (90000–90017), πανοπλία Titanium = Vesper Noble (13435…), πανοπλία Dread (71000–71024) με set bonus. Upgrade Vesper → Titanium → Dread στον Mysterious Merchant με το μισό enchant. Accessory: 61 face/hair items
  - ⚠️ **Πριν το δημόσιο άνοιγμα:** τα IDs και η εμφάνιση των Titanium/Dread είναι αυτά του client του Morpheus (δική τους δουλειά). Πρέπει να μπουν δικά μας μοντέλα και ονόματα στον δικό μας client
  - Τιμές του Morpheus (screenshots 11/12): Dynasty όπλο 400 Silver + 3 Silver Bar, Vesper όπλο 4000 Silver + 2000 Blue Eva + 1 Vesper Essence + 5 Iron Bar, Dynasty κομμάτι πανοπλίας 200 Silver + 1–2 Silver Bar, Forgotten Scroll 5000 Silver + 2000 Blue Eva + 1 Gold, Face/Hair accessories 50000 Silver + 3 Gold + μετάλλια
  - Weapons / Armors / Jewelry / Accessory / Bracer-Belt / Scrolls / Consumables / Misc / Forgotten Books
  - Σειρά: Dynasty → Vesper → Titanium → Dread → custom set (Morpheus: «Morpheus»)
  - Upgrade σε καλύτερο item κρατώντας το 1/2 του enchant
  - Πώληση πίσω για το 1/3 των υλικών
  - Epic items μόνο από drop, ξεχωριστά PvE όπλα
- Special Craft Blacksmith, Magic Trader, Transformation Wizard, Wedding Manager, Grand Olympiad Manager

### Οικονομία και items (από τα screenshots του Morpheus, 10/12)
- Νομίσματα πέρα από adena: PvP tokens και «Glits» (αναφέρονται στο trade chat)
- **FvP / Rare Items Merchant**: shop με items που αγοράζονται με PvP νομίσματα
- **Special Craft Blacksmith**: shop/craft με 7 ειδικά υλικά (μέταλλα, κρύσταλλοι, gem)
- Augmentation με level (π.χ. «+17 lv4 +24 P.Atk», «+1 STR»), πουλιούνται μεταξύ παικτών
- Inventory 170 θέσεων, πολλά εκατομμύρια adena στους παίκτες (υψηλά adena rates)
- Custom εφέ πάνω από τα NPC με το logo του server (αετός «L2MORPHEUS»), για το L2Nyx θα γίνει δικό μας logo

### Απόφαση του Panos (11/12)
- Κανένα τέρας δεν ρίχνει Adena (βγήκαν όλα τα Adena από τα drops)
- Όλοι ξεκινούν στο level 85, και οι subclasses επίσης· το max level είναι 95
- Class Path: 2 πόντοι για κάθε level μετά το 85 (20 πόντοι στο 95)
- Τέρατα μόνο σε 3 farm ζώνες: Cemetery (Nyx Horror Knight 92, Headless Rider 90, Guardian Angel 94), Ruins of Despair (Doom Wraith 86, Ritual Muertos 87, Doll Blader 88) και Cave of Trials = Cruma Tower 2ος όροφος (Forsaken Doll 89, Doomed Servant 90, Alligator 91, Vile Alligator 93). Όλα τα άλλα τέρατα του κόσμου βγήκαν από το spawn (37222), τα raid και grand bosses έμειναν

### Farm mobs του Morpheus (screenshots Shot429–459)
- Δύο ζώνες: Cemetery (Mantalisk, Cadaverus Image, Pus Boomer, Gloom Wraith, Zerg Infester, Dread Knight, Roaming Guardian, Ritual Muertos, Carbuncle) και σπηλιά (Forsaken Doll, Doomed Servant, Alligator, Slither, Vile Alligator)
- Respawn 100–250 sec (Vile Alligator 6.7 λεπτά), HP 10k–377k, όλα χωρίς Adena
- Drops: Silver και Blue Eva (100%), ores (Iron, Silver, Damascus, Meteoric, Chrysolite, Titanium), Festival Adena 6–10%, Farm Chest Box 1–2%, Gold 1–2%, Crystal Scroll S 50%, Top LS 84 20%, Blessed Scroll S 4%, Elemental Stones 4%, Forgotten Skills 3%, Dynasty/Vesper όπλα +14..+25 ~1%, Essence of Pride, Vesper Essence, σπάνια (0.1%): Rare Jewels, Relic Boss Jewels, Titanium Armors, Dread Bane

### Νέα screenshots του Morpheus (11/12, Shot338–425)
- **Rates του Morpheus** (Community Board → Region): XP 9300, SP 3000, Adena 5500, Drop 1, Spoil 1, Party XP 1.75. 221 παίκτες online
- **Community Board (Alt+B):** καρτέλες Top, Favorite, Region (rates, λίστα online παικτών με σελίδες), Clan, Events, Auction Seller, Class Path
- **Events tab:** ζωντανό σκορ (Red vs Blue), κατάταξη kills/deaths και πρόγραμμα: Capture The Flag, Domination, Deathmatch, Team VS Team, Hunting Grounds, περίπου κάθε 1.5 ώρα
- **Class Path:** 2 πόντοι ανά level, 4 δέντρα (Offense, Magic, Defense, Utility). Κάθε δέντρο έχει κόμβους 0/3 (π.χ. P.Atk +100, R.Crit +10, Dmg +1%, Crit Dmg +5%, Atk Speed +10, Acc +1, P.Reuse -2%) και 8 «Ultimate» 0/1 (π.χ. Heavy Blows, Vital Blows, Party Flash Heal, Mana Zone, Skill Evader, Ghost Moving). Δεν μπορείς να πάρεις και τα δύο κλαδιά (αριστερό/δεξί) του ίδιου δέντρου
- **Special Craft Blacksmith:** μετατροπές υλικών: Ore x100 → Bar (Iron, Silver, Damascus, Meteoric, Chrysolite), Titanium Bar (100 Titanium Ore + 50 Meteoric Ore), Dread Alloy Bar (100 Dread Shard + 50 Titanium Ore), Titanium/Unique Rune (Fame + μετάλλια + Gold ή Bars), 1 δισ. Adena ↔ Festival Adena, Glittering Medal ↔ 20 Event Medal, Medal of Victory = 2 Event Token, Essence of Kamaloka
- **FvP Merchant:** κατηγορίες Consumables, S Rare Weapons, S80 Rare Weapons, Cloaks, Tattoos, Talismans. Νομίσματα: PvP Token, Event Kill Token, Fame
  - Consumables: αλλαγή φυλής (40 PvP + 40 Event Kill + 3 Medal), αλλαγή φύλου, αλλαγή main class με subclass, εισιτήριο χρώματος ονόματος, Blessed Enchant Weapon/Armor, Weapon Exchanger (αλλάζει όπλο στην ίδια κατηγορία κρατώντας enchant/augment/element), Item Unbinder, Clan Skill Acquisition, Titanium Armor Set Exchanger
  - Rare όπλα: +12 S Rare (100 PvP + 100 Event Kill + 5 Medal), +11 S80 Rare (200 + 200 + 5), Ancient Cloak

### All-In-One Panel και farm (από τα screenshots του Morpheus, 10/12)
- **Magic Book** (item στο inventory) που ανοίγει το «All-In-One Panel»: Stats, Custom Panel, Teleport, Shop,
  Skill Enchant, Auto Enchant, Augment, Symbol, Class Upgrade, Pass Change, Name/Title Color (και αφαίρεση), Auto Farm
- **Custom farm zone** (νεκροταφείο) με custom mobs, π.χ. Horror Knight lv92: 579k HP, P.Atk ~50k, respawn 250 s,
  ~92M XP, drop 100% Silver (10–80) και 100% Blue Eva (10–50), πάρτι που φαρμάρουν μαζί
- **Shift+click σε mob**: παράθυρο με stats, rates και drop list του mob

### Auto Farm και events (από τα screenshots του Morpheus, 10/12)
- **Auto farm panel**: Status (Running/Stop/Refresh/Reset, χρόνος που απομένει, π.χ. 16 ώρες), Behavior (Auto Attack,
  Party Target/assist, Movement, Target Filter), AutoPots (CP/HP/R.Cake με %), Targeting (Off/Assist/Close/Near/Far),
  AutoSkill (8 θέσεις για skills)
- **Event Engine**: Team vs Team σε διάφορα μέρη (π.χ. Ruins of Despair), εγγραφή σε NPC στο Hunter's Village,
  **διπλά PvP** όσο τρέχει το event, ανακοινώσεις στο chat και tab Events στο Community Board
- Κι άλλα custom mobs στο farm zone (π.χ. Oblivion Knight lv92)

### Custom instances που κλειδώνουν με PvP
| Instance | Party | Διάρκεια | Reuse | Απαιτήσεις |
|----------|-------|----------|-------|------------|
| Kamaloka (beginner) | 3 | 40 λεπτά | 24 ώρες | Lvl 88 + 200 PvP |
| DVC Invasion | 7 | χωρίς όριο | 36 ώρες | Lvl 91 + 750 PvP |

Η βασική ιδέα: η πρόοδος στο PvE απαιτεί PvP, άρα ο κόσμος πολεμάει συνέχεια.

### Client
- Custom γραφικά από community packs (armors, όπλα, cloaks, costumes, mounts, εφέ)
- Πειραγμένα .dat: armorgrp, weapongrp, etcitemgrp, npcgrp, itemname, skillgrp, skillname
- Custom interface: damage στην οθόνη, radar map, αναλυτικά εικονίδια, extra inventory slots

## Πριν ανοίξει ο server στον κόσμο

- `L2NyxFreeShop = False` στο config/custom.properties (τώρα τα shops είναι δωρεάν για δοκιμές).
- Τα πακέτα Aegis (όπλα, στολή), Amon και Aegis Full Set είναι shares χωρίς δημιουργό· το Aegis Full Set γράφει ότι φτιάχτηκε για τον server GAME LIFE. Πριν το άνοιγμα: μάθε από πού είναι και αν επιτρέπεται η χρήση, αλλιώς αντικατέστησέ τα.
- Βγάλε το NPC Weapon Gallery (90020, spawn 81227, multisell 900060-900072): δίνει κάθε όπλο για 1 adena, μόνο για δοκιμές.
- Δικά μας Titanium/Dread (IDs, μοντέλα) και custom items στη θέση αυτών του Morpheus.
- Έλεγχος του classbalance.properties μετά από δοκιμές PvP.
- Kamaloka: αν θέλουμε όπως Morpheus, 200 PvP kills (NYX_MIN_PVP).
