# Standard equipment — reusable Live 003 catalogue

The [single equipment master](data/EQUIPMENT_MASTER.csv) contains **24 stable equipment rows**: ten standard/master-crafted pairs and four shield construction options. It describes reusable physical equipment and craftsmanship, not a new Shaping or magical-identity catalogue. The [complete equipment framework](EQUIPMENT_FRAMEWORK.md) owns manufacturing scope, operation, installed bandwidth and qualitative Genesis Saturation.

## Identity and schema

The CSV has exactly five columns: `id`, `name`, `material`, `family`, `craftsmanship`. The source's 24 `proposed_id` values are adopted unchanged because no prior general equipment owner or colliding equipment ID was found. The [source-ID crosswalk](data/SOURCE_ID_CROSSWALK.csv) maps every supplied ID to its current ID and original source row. These are local equipment identifiers, not Shaping IDs or ranks; no price, currency, rarity, threshold number or energy field is added.

Ten `-MC` records pair with the corresponding unsuffixed equipment, retaining name, material and family while changing craftsmanship to `master-crafted`. The four shield rows are distinct construction options; the artisan master-crafted shield is not assigned a fabricated one-to-one parent among the other shield forms. Repeated names across craftsmanship variants are intentional; IDs are unique.

Standard and master-crafted indicate craftsmanship, not automatic enchantment quality, Shaping rank or guaranteed combat superiority. Precision, balance, materials, geometry, finish and restrained artistry matter where functional sigil surfaces are needed. Material supply and valuation remain downstream choices. The catalogue is extensible without silently redefining existing identifiers.

## Complete catalogue view

| ID | Equipment | Material | Family | Craftsmanship |
| --- | --- | --- | --- | --- |
| EQ-SWORD | Standard sword | metal | standard melee | standard |
| EQ-SWORD-MC | Standard sword | metal | standard melee | master-crafted |
| EQ-WARAXE | Large waraxe | metal | standard melee | standard |
| EQ-WARAXE-MC | Large waraxe | metal | standard melee | master-crafted |
| EQ-WARMAUL | Large warmaul | metal | standard melee | standard |
| EQ-WARMAUL-MC | Large warmaul | metal | standard melee | master-crafted |
| EQ-MASSIVE_SWORD | Massive sword | metal | massive melee | standard |
| EQ-MASSIVE_SWORD-MC | Massive sword | metal | massive melee | master-crafted |
| EQ-MASSIVE_AXE | Massive waraxe | metal | massive melee | standard |
| EQ-MASSIVE_AXE-MC | Massive waraxe | metal | massive melee | master-crafted |
| EQ-MASSIVE_MAUL | Massive warmaul | metal | massive melee | standard |
| EQ-MASSIVE_MAUL-MC | Massive warmaul | metal | massive melee | master-crafted |
| EQ-METAL_STAVE | Metal stave | metal | stave | standard |
| EQ-METAL_STAVE-MC | Metal stave | metal | stave | master-crafted |
| EQ-WOOD_STAVE | Genesis-wood stave | treated Genesis wood | stave | standard |
| EQ-WOOD_STAVE-MC | Genesis-wood stave | treated Genesis wood | stave | master-crafted |
| EQ-METAL_WAND | Metal wand | metal | wand substrate | standard |
| EQ-METAL_WAND-MC | Metal wand | metal | wand substrate | master-crafted |
| EQ-WOOD_WAND | Genesis-wood wand | treated Genesis wood | wand substrate | standard |
| EQ-WOOD_WAND-MC | Genesis-wood wand | treated Genesis wood | wand substrate | master-crafted |
| EQ-SHIELD_SMITH | Conventional blacksmith shield | metal | shield | standard |
| EQ-SHIELD_SIGIL | Sigil-grown shield | metal | shield | engineered geometry |
| EQ-SHIELD_WOOD | Specialized Genesis-wood shield | treated Genesis wood / optional metal | shield | specialized |
| EQ-SHIELD_MASTER | Master-crafted shield | variable | shield | master-crafted |

## Operational distinctions

Swords, large waraxes, large warmauls, their massive variants and both metal/treated-wood staves are conventional melee forms. Staves can be used in melee without magical expression, subject to handling and active dependencies. Wands are substrates generally sold as functional engineered items, not ordinary melee weapons. Melee, ranged and hybrid describe operational configurations rather than mandatory professions.

The four shield options are a conventional blacksmith metal shell, sigil-grown metal with engineered internal geometry, specialized Genesis wood and a master-crafted artisan shield. Simple round or rectangular phase-grown forms can be repeatable; hollow reinforcement is possible, not guaranteed superior. Metal Manipulation and Thermal Manipulation may support conventional fabrication, without a universal time or recipe. The full source distinctions for rods, carved/treated wood and reserved sigil surfaces are preserved in the [framework](EQUIPMENT_FRAMEWORK.md).

Installed bandwidth, operational throughput, energy supply, biological fatigue and equipment saturation remain separate. The selected qualitative threshold order is **massive weapon > stave > other standard weapon > wand**. Shield placement and all quantitative saturation engineering remain OPEN. More energy does not guarantee stable expression under accumulated disturbance, and recovery does not erase inherited identities. This equipment meaning is distinct from the Butterflies application named Saturation.

## Related owners and authority

- [Enchanting](../ENCHANTING/00_READ_FIRST.md): two fabrication methods and four combinable configurations, unchanged.
- [Genesis Coupling](../ENCHANTING/05_GENESIS_COUPLING.md#genesis-coupling): compatible conscious equipment interaction, not a new mandatory identity or the existing biological Coupling Shaping.
- [Enhanced weapons](../TECHNOLOGY/GENESIS_ENHANCED_WEAPONS.md): handling/load/impact separation, recoil and energy/momentum accounting.
- [Shaping master](../../L1/SHAPINGS/README.md): unchanged 423 named rows; equipment does not bypass current basin modes or Card locks.
- [Magical identities](../MAGICAL_IDENTITIES/README.md): unchanged 124 active records and preserved historical sources.
- [Original framework and integration scope](../../provenance/equipment-live-003/sources/AERA/INTEGRATION.md), [exact source catalogue](../../provenance/equipment-live-003/sources/AERA/EQUIPMENT_CATALOGUE.csv), [integration report](../../provenance/equipment-live-003/INTEGRATION_REPORT.md), and [OPEN items](../../provenance/equipment-live-003/OPEN_ITEMS.md).
