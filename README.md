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
