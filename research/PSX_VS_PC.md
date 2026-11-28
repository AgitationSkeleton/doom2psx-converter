# PSX Doom and PSX Final Doom vs the PC originals

Measured from the game data with `research/measure.py` (counts and names only). PSX maps are matched to PC maps by geometry: every PSX linedef is looked for in each PC map, allowing for a whole-map translation (found from lines with the same vector). *lines matched* is the share of PSX linedefs found unchanged.

## Aggregate (matched maps)

| measure | PSX / PC, median | range |
|---|---|---|
| linedefs | 0.94 | 0.43 – 1.14 |
| sectors | 0.95 | 0.40 – 1.83 |
| things | 0.97 | 0.45 – 1.10 |
| monster_total | 0.98 | 0.55 – 1.38 |
| wall_textures | 0.45 | 0.16 – 1.06 |
| flats | 0.59 | 0.22 – 1.15 |
| vertexes | 1.05 | 0.45 – 1.35 |

## Monsters in matched maps (things of all skills)

| monster | PC (Doom maps) | PSX Doom | PC (Final Doom maps) | PSX Final Doom |
|---|---|---|---|---|
| imp | 1864 | 1747 | 869 | 983 |
| shotgunner | 959 | 939 | 597 | 613 |
| zombieman | 577 | 525 | 294 | 245 |
| demon | 655 | 490 | 177 | 145 |
| chaingunner | 203 | 215 | 406 | 348 |
| lost soul | 391 | 358 | 132 | 117 |
| spectre | 299 | 331 | 128 | 106 |
| cacodemon | 281 | 296 | 70 | 51 |
| revenant | 60 | 62 | 198 | 168 |
| hell knight | 59 | 107 | 118 | 146 |
| baron | 94 | 47 | 54 | 3 |
| mancubus | 59 | 43 | 57 | 3 |
| pain elemental | 44 | 9 | 42 | 26 |
| arachnotron | 46 | 54 | 35 | 48 |
| arch-vile | 10 | 0 | 46 | 0 |
| cyberdemon | 8 | 2 | 14 | 2 |
| spider mastermind | 4 | 0 | 2 | 0 |

## Texture correspondence

422 PC wall texture names appear on sidedefs that survive unchanged in a PSX map; for half of them at least 72% of those sides use one single PSX texture (`texture_pairs.json`).

## Per map

### PSX Doom

| PSX | name | PC original | lines matched | linedefs PC→PSX | sectors PC→PSX | things PC→PSX | monsters PC→PSX | wall tex PC→PSX | flats PC→PSX | light levels PC→PSX | coloured sectors |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MAP01 | Hangar | DOOM E1M1 | 85% | 486→431 (-11%) | 88→82 (-7%) | 143→93 | 29→31 | 34→17 | 22→14 | 8→8 | 34 of 82 |
| MAP02 | Plant | DOOM E1M2 | 86% | 1033→949 (-8%) | 200→191 (-4%) | 262→218 | 80→87 | 57→18 | 28→16 | 11→9 | 35 of 191 |
| MAP03 | Toxin Refinery | DOOM E1M3 | 70% | 1026→898 (-12%) | 177→160 (-10%) | 380→283 | 131→134 | 58→20 | 23→11 | 11→10 | 74 of 160 |
| MAP04 | Command Control | DOOM E1M4 | 66% | 830→780 (-6%) | 139→121 (-13%) | 254→217 | 88→93 | 51→20 | 27→12 | 10→10 | 31 of 121 |
| MAP05 | Phobos Lab | DOOM E1M5 | 64% | 825→723 (-12%) | 143→126 (-12%) | 293→266 | 131→135 | 39→17 | 29→14 | 9→12 | 30 of 126 |
| MAP06 | Central Processing | DOOM E1M6 | 72% | 1352→994 (-26%) | 250→179 (-28%) | 463→294 | 177→150 | 46→21 | 28→14 | 10→13 | 67 of 179 |
| MAP07 | Computer Station | DOOM E1M7 | 76% | 958→862 (-10%) | 170→149 (-12%) | 358→282 | 150→150 | 40→20 | 22→13 | 10→13 | 44 of 149 |
| MAP08 | Phobos Anomaly | DOOM E1M8 (moved 0,-520) | 31% | 333→379 (+14%) | 74→85 (+15%) | 126→121 | 41→35 | 23→11 | 21→13 | 9→8 | 13 of 85 |
| MAP09 | Deimos Anomaly | DOOM E2M1 | 67% | 415→383 (-8%) | 92→87 (-5%) | 127→115 | 55→57 | 26→19 | 19→13 | 10→8 | 44 of 87 |
| MAP10 | Containment Area | DOOM E2M2 | 61% | 1610→804 (-50%) | 245→127 (-48%) | 311→140 | 115→63 | 88→19 | 49→13 | 10→12 | 45 of 127 |
| MAP11 | Refinery | DOOM E2M3 | 75% | 953→682 (-28%) | 128→101 (-21%) | 229→181 | 91→92 | 52→21 | 38→15 | 11→12 | 26 of 101 |
| MAP12 | Deimos Lab | DOOM E2M4 | 75% | 1117→988 (-12%) | 205→177 (-14%) | 265→212 | 88→90 | 67→18 | 37→14 | 11→13 | 67 of 177 |
| MAP13 | Command Center | DOOM E2M5 | 60% | 1353→693 (-49%) | 241→127 (-47%) | 326→221 | 138→107 | 82→19 | 52→15 | 10→7 | 30 of 127 |
| MAP14 | Halls of the Damned | DOOM E2M6 | 46% | 1094→773 (-29%) | 181→120 (-34%) | 326→201 | 149→103 | 79→21 | 49→11 | 11→17 | 45 of 120 |
| MAP15 | Spawning Vats | DOOM E2M7 | 34% | 1764→757 (-57%) | 323→129 (-60%) | 235→117 | 97→53 | 87→16 | 55→14 | 12→10 | 28 of 129 |
| MAP16 | Hell Gate | *none (PSX-only)* | 2% best | 260 | 43 | 76 | 33 | 10 | 7 | 6 | 5 |
| MAP17 | Hell Keep | *none (PSX-only)* | 2% best | 492 | 108 | 112 | 74 | 16 | 9 | 7 | 44 |
| MAP18 | Pandemonium | DOOM E3M3 | 50% | 1102→598 (-46%) | 192→121 (-37%) | 209→168 | 75→69 | 83→13 | 40→12 | 11→10 | 48 of 121 |
| MAP19 | House of Pain | DOOM E3M4 | 47% | 1099→615 (-44%) | 186→106 (-43%) | 374→293 | 165→130 | 67→14 | 45→11 | 7→9 | 35 of 106 |
| MAP20 | Unholy Cathedral | DOOM E3M5 | 79% | 1416→1168 (-18%) | 268→225 (-16%) | 291→298 | 105→107 | 48→16 | 33→16 | 11→16 | 69 of 225 |
| MAP21 | Mt. Erebus | DOOM E3M6 | 61% | 687→605 (-12%) | 125→112 (-10%) | 335→229 | 132→94 | 51→18 | 30→13 | 5→8 | 41 of 112 |
| MAP22 | Limbo | DOOM E3M7 | 73% | 982→901 (-8%) | 166→155 (-7%) | 154→151 | 50→50 | 23→17 | 17→10 | 9→12 | 101 of 155 |
| MAP23 | Tower Of Babel | DOOM E2M8 | 79% | 218→227 (+4%) | 27→31 (+15%) | 66→72 | 21→29 | 13→13 | 7→7 | 3→5 | 22 of 31 |
| MAP24 | Hell Beneath | DOOM E4M1 | 91% | 471→457 (-3%) | 81→79 (-2%) | 141→147 | 63→58 | 16→16 | 13→12 | 5→10 | 53 of 79 |
| MAP25 | Perfect Hatred | DOOM E4M2 | 65% | 685→551 (-20%) | 122→100 (-18%) | 227→217 | 91→71 | 17→13 | 22→16 | 8→9 | 57 of 100 |
| MAP26 | Sever The Wicked | DOOM E4M3 | 76% | 822→789 (-4%) | 156→139 (-11%) | 384→373 | 164→163 | 14→12 | 14→14 | 7→12 | 107 of 139 |
| MAP27 | Unruly Evil | DOOM E4M4 | 95% | 648→645 (+0%) | 123→125 (+2%) | 153→158 | 62→64 | 18→16 | 15→15 | 5→15 | 40 of 125 |
| MAP28 | Unto The Cruel | DOOM E4M8 | 69% | 1280→1062 (-17%) | 223→192 (-14%) | 315→301 | 143→133 | 16→17 | 13→13 | 9→18 | 125 of 192 |
| MAP29 | Twilight Descends | *none (PSX-only)* | 1% best | 1244 | 243 | 415 | 205 | 20 | 13 | 15 | 171 |
| MAP30 | Threshold of Pain | *none (PSX-only)* | 0% best | 1056 | 252 | 512 | 152 | 19 | 12 | 18 | 96 |
| MAP31 | Entryway | DOOM2 MAP01 (moved -1664,-2368) | 61% | 370→360 (-3%) | 59→52 (-12%) | 69→67 | 29→29 | 39→17 | 31→15 | 10→15 | 36 of 52 |
| MAP32 | Underhalls | DOOM2 MAP02 (moved -1600,-1736) | 92% | 523→523 (+0%) | 97→97 (+0%) | 173→171 | 91→90 | 30→17 | 15→14 | 6→17 | 47 of 97 |
| MAP33 | The Gantlet | DOOM2 MAP03 | 63% | 594→541 (-9%) | 121→106 (-12%) | 148→143 | 80→80 | 24→17 | 14→11 | 4→13 | 44 of 106 |
| MAP34 | The Focus | DOOM2 MAP04 | 98% | 591→583 (-1%) | 122→120 (-2%) | 138→135 | 60→59 | 31→18 | 17→14 | 5→18 | 83 of 120 |
| MAP35 | The Waste Tunnels | DOOM2 MAP05 | 86% | 958→951 (-1%) | 176→177 (+1%) | 217→215 | 130→130 | 22→19 | 15→14 | 5→17 | 59 of 177 |
| MAP36 | The Crusher | DOOM2 MAP06 | 89% | 1011→1023 (+1%) | 183→188 (+3%) | 247→245 | 119→119 | 45→19 | 18→14 | 8→20 | 116 of 188 |
| MAP37 | Dead Simple | DOOM2 MAP07 | 100% | 188→188 (+0%) | 29→29 (+0%) | 98→96 | 19→19 | 12→10 | 8→9 | 2→3 | 29 of 29 |
| MAP38 | Tricks And Traps | DOOM2 MAP08 | 92% | 649→647 (+0%) | 127→127 (+0%) | 242→206 | 145→108 | 66→23 | 40→15 | 8→18 | 100 of 127 |
| MAP39 | The Pit | DOOM2 MAP09 | 92% | 640→649 (+1%) | 131→136 (+4%) | 392→385 | 245→245 | 78→20 | 46→14 | 10→23 | 57 of 136 |
| MAP40 | Refueling Base | DOOM2 MAP10 | 94% | 1054→1074 (+2%) | 186→187 (+1%) | 509→447 | 284→235 | 79→21 | 44→16 | 10→20 | 90 of 187 |
| MAP41 | O of Destruction! | DOOM2 MAP11 | 78% | 850→879 (+3%) | 143→164 (+15%) | 238→239 | 83→86 | 28→17 | 30→16 | 9→20 | 109 of 164 |
| MAP42 | The Factory | DOOM2 MAP12 | 82% | 774→799 (+3%) | 162→163 (+1%) | 195→187 | 110→101 | 64→18 | 41→17 | 7→23 | 39 of 163 |
| MAP43 | The Inmost Dens | DOOM2 MAP14 | 74% | 1681→1432 (-15%) | 348→294 (-16%) | 173→172 | 99→97 | 24→19 | 14→10 | 5→15 | 97 of 294 |
| MAP44 | Suburbs | DOOM2 MAP16 | 97% | 778→783 (+1%) | 142→143 (+1%) | 249→241 | 164→157 | 65→20 | 43→16 | 8→14 | 47 of 143 |
| MAP45 | Tenements | DOOM2 MAP17 | 67% | 1290→1204 (-7%) | 274→253 (-8%) | 421→437 | 127→144 | 52→21 | 30→17 | 11→25 | 101 of 253 |
| MAP46 | The Courtyard | DOOM2 MAP18 | 95% | 774→776 (+0%) | 108→105 (-3%) | 498→497 | 191→192 | 51→20 | 40→16 | 8→17 | 53 of 105 |
| MAP47 | The Citadel | DOOM2 MAP19 | 88% | 1255→1259 (+0%) | 251→255 (+2%) | 437→413 | 209→187 | 72→22 | 50→17 | 9→24 | 74 of 255 |
| MAP48 | Nirvana | DOOM2 MAP21 | 100% | 327→327 (+0%) | 61→60 (-2%) | 217→215 | 128→128 | 28→20 | 21→16 | 9→13 | 34 of 60 |
| MAP49 | The Catacombs | DOOM2 MAP22 | 85% | 657→599 (-9%) | 140→122 (-13%) | 121→118 | 58→57 | 34→21 | 12→10 | 6→13 | 44 of 122 |
| MAP50 | Barrels of Fun | DOOM2 MAP23 | 78% | 391→428 (+9%) | 69→80 (+16%) | 431→438 | 110→125 | 41→20 | 29→15 | 10→17 | 26 of 80 |
| MAP51 | Bloodfalls | DOOM2 MAP25 | 97% | 762→760 (+0%) | 147→138 (-6%) | 276→276 | 107→108 | 25→19 | 19→16 | 11→15 | 71 of 138 |
| MAP52 | The Abandoned Mines | DOOM2 MAP26 | 91% | 850→892 (+5%) | 126→127 (+1%) | 296→292 | 104→103 | 30→20 | 20→16 | 9→16 | 37 of 127 |
| MAP53 | Monster Condo | DOOM2 MAP27 | 99% | 946→936 (-1%) | 187→185 (-1%) | 490→453 | 173→156 | 72→21 | 31→16 | 8→14 | 82 of 185 |
| MAP54 | Redemption Denied | *none (PSX-only)* | 2% best | 359 | 56 | 114 | 14 | 11 | 10 | 10 | 51 |
| MAP55 | Fortress of Mystery | DOOM E2M9 | 59% | 166→165 (-1%) | 19→17 (-11%) | 53→56 | 14→14 | 15→11 | 9→2 | 2→2 | 7 of 17 |
| MAP56 | The Military Base | DOOM E1M9 | 90% | 653→658 (+1%) | 147→147 (+0%) | 237→217 | 103→108 | 20→18 | 15→12 | 9→8 | 42 of 147 |
| MAP57 | The Marshes | *none (PSX-only)* | 2% best | 392 | 47 | 151 | 19 | 17 | 10 | 10 | 43 |
| MAP58 | The Mansion | *none (PSX-only)* | 1% best | 1485 | 306 | 326 | 107 | 20 | 13 | 24 | 170 |
| MAP59 | Club Doom | *none (PSX-only)* | 2% best | 514 | 97 | 107 | 9 | 19 | 15 | 14 | 89 |

### PSX Final Doom

| PSX | name | PC original | lines matched | linedefs PC→PSX | sectors PC→PSX | things PC→PSX | monsters PC→PSX | wall tex PC→PSX | flats PC→PSX | light levels PC→PSX | coloured sectors |
|---|---|---|---|---|---|---|---|---|---|---|---|
| MAP01 | Attack | ATTACK MAP01 | 80% | 1543→1369 (-11%) | 294→278 (-5%) | 254→268 | 87→100 | 53→20 | 24→16 | 12→27 | 206 of 278 |
| MAP02 | Virgil | VIRGIL MAP03 | 90% | 1128→1129 (+0%) | 236→231 (-2%) | 199→198 | 74→70 | 53→22 | 21→17 | 11→29 | 53 of 231 |
| MAP03 | Canyon | CANYON MAP01 | 88% | 1286→1250 (-3%) | 262→264 (+1%) | 398→360 | 145→142 | 64→21 | 29→16 | 14→24 | 145 of 264 |
| MAP04 | Combine | COMBINE MAP01 | 75% | 926→872 (-6%) | 187→188 (+1%) | 195→191 | 71→69 | 48→23 | 22→16 | 12→17 | 100 of 188 |
| MAP05 | Catwalk | CATWALK MAP01 | 83% | 1301→1314 (+1%) | 254→258 (+2%) | 195→214 | 59→71 | 43→21 | 25→15 | 23→27 | 137 of 258 |
| MAP06 | Fistula | FISTULA MAP01 | 70% | 905→885 (-2%) | 172→172 (+0%) | 195→193 | 88→84 | 52→21 | 27→16 | 24→26 | 28 of 172 |
| MAP07 | Geryon | GERYON MAP08 | 81% | 1430→1459 (+2%) | 295→293 (-1%) | 341→357 | 135→137 | 62→20 | 37→17 | 13→34 | 65 of 293 |
| MAP08 | Minos | MINOS MAP05 | 64% | 2537→1512 (-40%) | 544→330 (-39%) | 400→307 | 196→177 | 72→22 | 35→16 | 11→26 | 195 of 330 |
| MAP09 | Nessus | NESSUS MAP07 | 95% | 1110→1088 (-2%) | 229→216 (-6%) | 158→152 | 74→69 | 27→18 | 19→17 | 11→26 | 36 of 216 |
| MAP10 | Paradox | *none (PSX-only)* | 1% best | 1307 | 253 | 305 | 138 | 16 | 15 | 15 | 238 |
| MAP11 | Subspace | SUBSPACE MAP01 | 91% | 918→914 (+0%) | 160→159 (-1%) | 195→194 | 70→70 | 46→22 | 25→15 | 21→30 | 55 of 159 |
| MAP12 | Subterra | SUBTERRA MAP01 | 95% | 1042→1014 (-3%) | 181→181 (+0%) | 200→205 | 83→78 | 35→20 | 21→14 | 12→18 | 122 of 181 |
| MAP13 | Vesperas | VESPERAS MAP09 | 81% | 1678→1527 (-9%) | 353→318 (-10%) | 290→272 | 145→122 | 35→20 | 22→16 | 11→41 | 44 of 318 |
| MAP14 | System Control | TNT MAP01 | 28% | 591→540 (-9%) | 134→109 (-19%) | 84→89 | 39→39 | 33→21 | 16→13 | 11→12 | 77 of 109 |
| MAP15 | Human Barbeque | TNT MAP02 | 11% | 843→748 (-11%) | 155→134 (-14%) | 249→248 | 106→100 | 53→19 | 36→16 | 9→17 | 116 of 134 |
| MAP16 | Wormhole | TNT MAP04 | 85% | 1604→1454 (-9%) | 382→373 (-2%) | 412→349 | 174→150 | 53→23 | 40→16 | 13→24 | 101 of 373 |
| MAP17 | Crater | TNT MAP12 | 73% | 1720→1520 (-12%) | 315→291 (-8%) | 262→289 | 149→152 | 69→22 | 27→17 | 20→29 | 118 of 291 |
| MAP18 | Nukage Processing | TNT MAP13 | 81% | 1581→1256 (-21%) | 260→222 (-15%) | 406→334 | 163→130 | 73→20 | 44→16 | 11→25 | 174 of 222 |
| MAP19 | Deepest Reaches | TNT MAP16 | 45% | 2370→1579 (-33%) | 369→296 (-20%) | 408→340 | 152→114 | 61→20 | 41→15 | 30→25 | 131 of 296 |
| MAP20 | Processing Area | TNT MAP17 | 69% | 1186→996 (-16%) | 295→248 (-16%) | 260→269 | 109→107 | 38→21 | 32→16 | 14→18 | 34 of 248 |
| MAP21 | Lunar Mining Project | TNT MAP23 | 80% | 1897→1603 (-15%) | 304→290 (-5%) | 275→230 | 151→129 | 63→21 | 32→15 | 19→19 | 46 of 290 |
| MAP22 | Quarry | TNT MAP24 | 72% | 961→867 (-10%) | 151→160 (+6%) | 272→275 | 90→87 | 35→19 | 24→15 | 16→20 | 40 of 160 |
| MAP23 | Ballistyx | TNT MAP26 | 85% | 1709→1528 (-11%) | 320→295 (-8%) | 369→338 | 167→159 | 49→24 | 40→16 | 18→31 | 159 of 295 |
| MAP24 | Heck | TNT MAP28 | 61% | 1118→1136 (+2%) | 102→107 (+5%) | 291→298 | 181→162 | 32→21 | 16→16 | 3→8 | 69 of 107 |
| MAP25 | Congo | PLUTONIA MAP01 | 88% | 1130→1148 (+2%) | 133→199 (+50%) | 165→161 | 74→72 | 28→18 | 13→14 | 7→13 | 88 of 199 |
| MAP26 | Aztec | PLUTONIA MAP03 | 70% | 1241→1230 (-1%) | 133→207 (+56%) | 214→198 | 64→68 | 34→20 | 13→15 | 19→25 | 40 of 207 |
| MAP27 | Ghost Town | PLUTONIA MAP05 | 85% | 1069→1015 (-5%) | 108→198 (+83%) | 241→215 | 94→75 | 40→19 | 17→15 | 10→16 | 52 of 198 |
| MAP28 | Baron's Lair | PLUTONIA MAP06 | 86% | 1402→1296 (-8%) | 225→282 (+25%) | 344→273 | 86→78 | 55→21 | 27→16 | 15→15 | 18 of 282 |
| MAP29 | The Death Domain | PLUTONIA MAP20 | 84% | 1157→1041 (-10%) | 192→188 (-2%) | 270→264 | 102→101 | 65→19 | 24→17 | 17→15 | 48 of 188 |
| MAP30 | Onslaught | PLUTONIA MAP10 | 96% | 1066→1023 (-4%) | 158→194 (+23%) | 229→210 | 111→92 | 59→20 | 28→16 | 14→15 | 18 of 194 |
