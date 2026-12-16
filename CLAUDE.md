# Fischer City — istruzioni per Claude Code

Videogioco 3D dimostrativo in stile GTA Vice City ambientato nella sede fischer Italia (Padova).
Personaggio con abbigliamento fischer, interazioni simpatiche e **mai violente** (anche con gli NPC).
Lingua dell'interfaccia e dei testi: **italiano**.
Marchi nelle scritte visibili (sicurezza legale): **Fiscer** (non Fischer), concorrenti **Ilti**, **Firulsider**, **ITW** (arancione)
in `BRANDS`. Restano invariati solo gli identificativi interni (`polo_fischer`, `gilet_fischer`, canale `fischer-city`).

## Struttura
- `src/game.src.html` — TUTTO il gioco: HTML + CSS + un unico `<script type="module">` (three.js 0.160 da cdn.jsdelivr).
  Contiene il segnaposto `__MAP__` che la build sostituisce con la mappa.
- `data/map.json` — mappa OSM convertita in metri locali (lat0 45.3916577, lon0 11.9464961). Rigenerabile con
  `python3 tools/parse.py map.osm 45.3916577 11.9464961 data/map.json`.
- `tools/build.py` — build → `dist/index.html` (file unico, da pubblicare).
- `tests/` — test Playwright headless (vedi sotto). Screenshot in `shots/`.

## Regole di lavoro
- Modifica solo `src/game.src.html`, poi `python3 tools/build.py`. Non modificare `dist/` a mano.
- Il file è grande (~3000 righe): cerca per ancore (`grep -n`) invece di leggerlo tutto.
- Dopo ogni modifica: build + `python3 tests/fuzz.py` (nessun errore JS) + uno screenshot mirato. Controlla anche mobile
  verticale e orizzontale (`tests/mob*.py`): popup, pulsanti, pannelli non devono coprire il personaggio.
- Nessuna violenza: i mezzi non investono, gli NPC schivano; trapano e calci non hanno effetto sulle persone.

## Sezioni principali del sorgente (cerca questi commenti)
- `/* ---------- personaggio` — modello del personaggio `makeWorker(outfit, look)`, guardaroba `GARB`, `bendLimbs`, `mergeRig` (NPC leggeri).
- `fischer Store` — negozio vestiario (`setOutfit`, `shopRender`), salvato in localStorage `fc_wardrobe`.
- Vestiti strani (`ODD`, `ODD_IDS`, `ODD_POS`, `oddUpdate`): 12 capi/accessori ispirati al fissaggio in `GARB` con `found: true`
  e `fx` (maglia rete, polo fascette, cartucciera di tasselli, mantello di cartongesso, cappello/ciabatte tassello, corona di
  viti, casco punta da trapano, pantaloni metro, slot `acc`: valigetta, livella, collana di rondelle). Non si comprano: sono
  sparsi in città (puntini viola sul radar, in negozio "In città"), si raccolgono passandoci sopra e si indossano subito.
  Disegnati da `oddTop`, `oddLayer`, `oddCap`, `oddShoe`, `oddMetro`, `oddAcc`; tutti e 12 = bonus $1500.
- `furgone stile Fiat Ducato` — `ducatoBody`, `cartBody`, `steeringWheel`, `riderUpdate` (pilota visibile in `SEATS`: cart, trenino,
  muletto, monster truck, decappottabile).
- `mezzi da magazzino più realistici` — `tugBody` (trattore elettrico con tettuccio, sedile, gancio), `forkBody` (muletto con
  contrappeso, montante, carrello `userData.forks` mobile, griglia reggicarico), `monsterBody` + `monsterWheel` (telaio tubolare,
  ammortizzatori con molle, cabina con vetri trasparenti). Kit comune `vxKit` (`S`, `TB` tubo tra due punti, `fender`, `lamp`).
  Monster truck con sospensioni vere: 2 ponti rigidi mobili (`userData.axles`, ruote figlie del ponte) che seguono il terreno sotto
  ogni ruota (`monsterGround`, `MT_W`), bracci e ammortizzatori a molla ricalcolati ogni frame (`userData.links`, `monsterLinks`),
  cassa su molla con beccheggio/rollio (`monsterSusp`: `v.sb`, `v.sp`, `v.sr`). Sale sui tetti di auto e pulmini (`CAR_TOP`,
  `climbH`: bordo a scivolo, niente urto con quei mezzi; anche furgoni e furgoni della concorrenza), atterraggi duri assorbiti.
- Macchinetta rossa Fiscer accanto all'edificio della pausa: E apre il pannello `#vend` (`VEND`, `vendOpen`, `vendPick`; tasti 1-2-3,
  Esc/Q chiude, su mobile pulsanti in alto). **Caffè** = `coffee()` (+45% velocità 25 s), **Peperoncino** = `player.fire` 14 s di
  fiammate dalla bocca (o dal muso del mezzo), **Fagioli** = `player.beans` 30 s di scoregge (`fartT`): ogni scoreggia dà
  `player.gas` (a piedi ×1,6, in auto spinta in avanti). Effetti in `snackFx` con pool di sprite `PUFFS`/`puff()`; fuoco e puzza
  non fanno nulla alle persone, i colleghi commentano (`HOT_LINES`, `SNIFF_LINES`).
- `missions logic` — `M_DEF`, `startMission`, `endMission`, `missionsUpdate`; etichette dei cerchi in `CIRCLE_INFO` e `SHORT`
  (ogni nuova missione va aggiunta in **tutti e tre**).
- `Allestimento Fiera` — `FAIRS` (fiere → prodotti fischer), baia FIERE accanto ai camion, scatole da caricare. Su mobile il
  prompt è nascosto: etichetta 3D col prodotto sopra la scatola più vicina (`fieraTag`), pulsante Prendi/Carica/Posa
  (`actionLabel`) e "In mano: …" nella riga `#count` (in verticale `#count` sta in alto a sinistra, aiuto/avvisi più sotto).
- `colleghi (NPC)` e `mensa aziendale` — NPC (`NPCS`, `npcUpdate`) e missione a sorpresa "Corsa in mensa" (`MENSA`).
- `5 posti riservati alla direzione` — missione a sorpresa lavaggio auto dei dirigenti (`exec`, popup `#alert` riducibile).
- Missioni a sorpresa (mensa e lavaggio): il popup `execAlert(title, text, onAccept)` ha il pulsante **Accetta** (o Invio,
  `alertAcc`); la freccia `navTarget` compare solo dopo l'accettazione (`MENSA.acc`, `exec.acc`; il lavaggio si accetta anche
  raggiungendo l'auto). Finché non sono accettate non bloccano le altre missioni: entrando in un altro cerchio `surpriseDecline()`
  le lascia perdere senza penalità (tornano più avanti); una volta accettate, invece, le altre missioni aspettano.
- `classifica condivisa` (LB) e `multiplayer` (MP) — usano le capability degli artifact Claude: `claude.use('db')`,
  `claude.use('user')`, `claude.use('room')`. Fuori da claude.ai passano a **Supabase** (`SUPA`, `supaClient()` condiviso):
  classifica = `lbSupa()` sulla tabella `scores` (schema e regole RLS in `supabase/scores.sql`, un utente anonimo per browser),
  multiplayer = `supaRoom()`, adattatore Realtime con la stessa interfaccia di `room` (canale `fischer-city`, broadcast
  `pos`/`ev` + presence per le uscite). Il salvataggio passa sempre da `LB.put`. Lasciando `SUPA.url` vuoto si disattiva.
- `Padovaland: steccato` — steccato sul confine OSM del parco (`STECC`, spostato verso l'interno lontano dalle strade,
  ingresso libero sotto l'arco), rampe (fuori/dentro e sopra le piscine), trampolini e micromobilità sparsa nel parco +
  punto NOLEGGIO all'ingresso. Da chiuso la recinzione rosa è invalicabile (collisione alta).
- Noleggio (nel blocco Padovaland): 4 pedane `PADS` (una per tipo, altezza in `groundH`, mezzi con `padY`) con
  cartellone gigante `rentIcon(kind)`, a sud dell'ingresso.
- `Gommista Brumasarello` — officina `GOM` dove sta la vera "Brusamarello Gomme" su OSM (Viale della Regione Veneto 21, ~330 m a
  nord di Padovaland): disegnata in coordinate locali (x 302–336, z 22–48) e piazzata con `GW()`/`gomLocal()` (`GA`, `GO`);
  `inGom` tiene fuori alberi e palme. Tetto nascosto quando sei dentro, mezzi sul piazzale da prendere,
  monster truck (`VT.monster`, `monsterBody`) sui cavalletti: entra in `vehicles` solo dopo aver montato le 4 ruote
  (scaffale → `gomRack`, mozzi → `gomMount`; con la gomma in mano non si sale sui mezzi).
- `Viale della Regione Veneto: le attività vere` — dagli elenchi pubblici, nomi storpiati come per i marchi: **Rarì** (Riri, cerniere
  lampo, n. 3, edificio OSM 108, cerniera gigante in facciata), **Fop Articoli Tecnici** (Fip, n. 9, OSM 61, pallet di ricambi),
  **B&M Bauer & Mikels** (Baier & Michels, viti, n. 17, OSM 6 "b&m srl"), **F.lli Rigatto** (Rigato, veicoli industriali e officina
  camion, n. 10, OSM 256 + 255, trattori stradali `truckBody` nel piazzale), **4Pi** (4P, macchine per ufficio, n. 26, OSM 103) e il
  gommista. `VRV.biz` (insegna + sottotitolo sulla facciata verso la via, porta, totem sul ciglio), colori in `VRV_COL`, targhe
  della via alle estremità; `VRV.road` (tratto nord della via), `VRV.at(s)`, `VRV.near(x, z)`.
  Tre missioni (`VRV_IDS`, logica in `vrvStart`/`vrvUpdate`/`vrvEnd`/`vrvNav`): **Gran Premio del Viale** (`viale`, 8 porte
  `VRV_GATES` in ordine con un mezzo qualsiasi, 75 s), **Ricambi per il Rigatto** (`ricambi`, a piedi, 3 scatole dal pallet Fop
  all'officina, `VRV.carry` blocca i mezzi), **Giro clienti del Viale** (`clienti`, catalogo alle 6 attività fermandosi nei cerchi
  gialli, battute in `VRV.biz[].line`).
- `Via Belgio: le attività vere` — stesso schema (`roadKit` per la polilinea della via, `bizDress` per insegna/porta/totem,
  `streetPlates` per le targhe): **E.R.I. Ricambi Auto** (E.R.A., n. 3, OSM 190), **Carrozzeria Nova Pastora** (Nova Pastore, n. 6,
  OSM 22), **Cucco Serramenti** (Cacco, n. 7, OSM 153, cavalletti con finestre), **Beton Venetta** (Beton Veneta, n. 13, OSM 79 +
  impianto di betonaggio: silos, torre, nastro, cumuli di inerti), **Soll Gas Tecnici** (SOL/Vivisol, n. 16, OSM 219 + serbatoi
  criogenici recintati), **Rotafilo** (Rotafil, n. 20, OSM 114), **Mantovano Costruzioni** (Mantovani, n. 26, OSM 194 + cantiere
  recintato con palazzina in costruzione e gru a torre che ruota, `BEL.jib`). Posizioni libere con `BEL.yard(s, v, w, d)` nel
  sistema strada (`BEL.frame(s, v)`: v > 0 lato sud). Mezzi: **betoniera** guidabile (`VT.mixer`, `mixerBody`, tamburo che gira
  in `belTick`) e l'auto riverniciata `BEL.car`. Missioni (`BEL_IDS`, `belStart`/`belUpdate`/`belEnd`/`belNav`): **Betoniera Express**
  (`beton`, consegna al cantiere, ogni atterraggio da un salto rovescia il 25%), **Palloncini in fuga** (`palloncini`, 8 palloncini
  all'elio `BEL.balloons` che volano lungo la via e salgono), **Collaudo in carrozzeria** (`collaudo`, andata e ritorno senza
  graffi: `v.bumps` conta urti contro muri/auto e atterraggi duri).
- `Via Lisbona: le attività vere` — stesso schema (`kitTools` aggiunge `frame`/`yard`/`place`/`col` alla via): **Cinetics Software**
  (Cinetix, n. 1, OSM 44), **Studio di osteopatia** e **Bistrot Venti21** (Venti20, entrambi al n. 7 = OSM 207 secondo il nodo
  indirizzo OSM; senza nomi di persona; due insegne sulla stessa facciata con `b.u` = posizione lungo il lato in `bizDress`),
  **Snack Bar Lisbonetta** (Snack Bar Lisbona, n. 12, OSM 109: bancone all'aperto con dehors, `LIS.barP`), **Ristobar Intermesso**
  (Intermezzo, n. 28/A = OSM 222 secondo OSM, vetrina all'estremità della facciata, `LIS.interP`), espresso con `coffee(where)`;
  tavolini `cafeTable`, bar piccoli `lisCafe(e, u, colori, where)`. **Centro direzionale Lisbona 28** (OSM 198, 3 piani / 11 m in
  `TALLER` come dalle ombre della foto aerea, insegna in alto `top`, targa delle aziende ospitate), **Flodraulik** (Flodraulic, OSM 65,
  tubi), **C.L.M.D. Centro logistico** (Centro Logistico Distribuzione Merci, OSM 222: 3 baie di carico `LIS.bays`, furgoni elettrici
  con livrea `LIS_VAN_B`, guidabile `LIS.van`; sul tetto corpo tecnico e parcheggio con auto). Tetti verificati sulla foto aerea in
  `ROOF_FIX` (`sol` fotovoltaico, `green` lamiera verde, `park` parcheggio `T.roofPark`). La banca del n. 6 è già nel palazzo Banca Adria (OSM 196). Missioni (`LIS_IDS`,
  `lisStart`/`lisUpdate`/`lisEnd`/`lisNav`): **Giro del caffè** (`caffe`, vassoio con 5 espressi `lisTray` in `VRV.carry` /
  `VRV.carryWhat`, 4 uffici a piedi, ogni salto rovescia una tazzina), **Manovra in baia** (`baia`, furgone in retromarcia nelle
  3 baie, muso verso la strada, fermo 2 s), **Perdite idrauliche** (`perdite`, 5 getti `fountains` da chiudere con E).
  Finendo una missione dentro il cerchio di un'altra, quella resta disarmata (`armed = false`) finché non esci dal cerchio.
- `Corso Stati Uniti: le attività vere` — stesso schema (`CSU`, polilinea dalle vie OSM 82/70/124/50; `CSU.side` = ramo secondario
  verso l'officina; `CSU.front(i, off)` = punto davanti a un edificio OSM): **Tulipan Inn** (Tulip Inn, hotel 3 stelle, n. 54, OSM 220,
  5 piani: pensilina, bandiere, divanetto della hall che ricarica l'energia, `CSU.hotelP`), palazzina **Corso Stati Uniti 56** (OSM 135,
  4 piani, Sistenne E.S.Co., lucernario), **Serenissimo Service** (Serenissima Service, officina, n. 19, OSM 131: gomme, ponte
  sollevatore, auto quasi a secco `CSU.car`), armadietto **InPosta** (InPost, accanto al distributore, `CSU.lockerP`), cartello del
  mercato agroalimentare (n. 50, fuori mappa). Già presenti: Banca Adria/All'Olmo (n. 23), fiscer, Eni (n. 29), Centro Porsche
  (n. 35, tetto fotovoltaico). Tesla in realtà è in via Portogallo 11. Altezze e tetti dalla foto aerea (`TALLER`, `ROOF_FIX`).
  Missioni (`CSU_IDS`, `csuStart`/`csuUpdate`/`csuEnd`/`csuNav`): **Navetta del Tulipan** (`navetta`, pulmino dell'hotel `CSU.shuttle`
  parcheggiato davanti al Tulipan Inn, obbligatorio: 3 ospiti col trolley `csuGuest` da prendere, poi alla reception), **Pacchi InPosta** (`pacchi`, a piedi, pila di 4 pacchi `csuParcels` in `VRV.carry`),
  **A secco fino all'Eni** (`secco`, benzina al 10% e consumo extra col quadrato della velocità: oltre ~70 km/h non si arriva alle
  `pumps`).
- `Via Portogallo: le attività vere` — il civico 11 è il centro all'ingrosso dei grossisti (`VPO`, polilinea vie OSM 43/88/129/99).
  Capannoni mancanti su OSM ricalcati dalla foto aerea sulla griglia delle strade di servizio (ruotata ~20°): aggiunti a `MAP.b`
  subito dopo `const MAP` (da `MAP.bx` in poi, `aerial: true`, `roof`), filari di alberi lungo la via e tra i capannoni. Negozi
  (nomi storpiati, più insegne per capannone con `b.u` / `b.at` = punto noto, `b.long` = facciata più lunga): **Brevis Cash & Carry**
  (Brevi, int. 59), **Gaben Tessuti** (Gabem), **Servallo Tessuti** (Servalli, punto OSM sul capannone 5), **Shopper Central**
  (Shopper Center), **Computer Grosso** (Computer Gross), **Cortivi Mercerie** (Cortivo), **Fiori all'Ingrosso**, **Pavone Import
  Export** (Pavan, Natale), **Centro Grossisti** (uffici e cassa), pronto moda nel capannone ricalcato, **snack bar** nel chiosco
  OSM 200 (`VPO.barP`), totem all'imbocco, albero di Natale gigante (`VPO.treeP`, `vpoTreeLit`), furgone `VPO.van` con livrea
  `FIORI_B`. Missioni (`VPO_IDS`, `vpoStart`/`vpoUpdate`/`vpoEnd`/`vpoNav`): **La lista dei grossisti** (`spesa`, 5 articoli
  `item` a caso dai negozi, a piedi, pila in `VRV.carry`, con ≥3 scatole un salto ne fa cadere una, poi la cassa), **Addobbi in fuga**
  (`addobbi`, 6 palline giganti che rotolano e rimbalzano, poi E all'albero = `vpoLight`), **Fiori freschi** (`fiori`, freschezza
  −0,8%/s e −12% per urto `v.bumps`, consegne a Tulipan Inn, Bar all'Olmo, reception fiscer).
- Pulsanti mobile (`BTN` in `#btns`, `left: true` → `#btnsL` sopra il joystick): a piedi il pulsante grande rosso è l'azione (E:
  Calcia/Usa/Sali…); in auto il pulsante grande rosso è **Freno** (Space) e **Scendi** sta a sinistra sopra il joystick
  (`body.incar` alza anche `#gps`).
- Mobile: testi più grandi (aiuto 14 px, messaggi `#sub` 16 px, riga missione 14-15 px) e più lunghi: `help` 7-14 s (`t × 1,6`),
  `say` almeno 4,5 s (`t × 1,7`), `big` × 1,4, suggerimenti 8 s. In verticale `#sub` sta sopra la testa del personaggio (top 262 px);
  in orizzontale l'aiuto parte sotto la riga della missione e la radio sta sopra `#sub`. I popup nascosti escono di `-50% - 100vw`; la riga della missione `#count` (max 2 righe in verticale, con ⓘ) al tocco
  riapre l'ultima istruzione (`lastHelp`), da tastiera I.
- `Spazio 21: campi da padel` — `COURTS` (2 padel + 1 beach volley accanto alla cupola), minigioco `SPORT` contro un NPC:
  `sportStart`, `sportHit`, `ballStep`, `sportPredict`, `sportUpdate`, `sportEnd`. Si inizia **guardando l'avversario** e premendo
  E (`sportLook`: direzione del personaggio o della telecamera, fino a 24 m). In partita E = colpisci (mobile "Colpo"), Q = esci.
- Pulmino 9 posti stile T6 (`VT.t6`, `t6Body(color, livery)`: muso corto inclinato, fascia vetrata continua, porta scorrevole,
  barre sul tetto; `livery` = texture sulla fiancata sotto i finestrini). Nel traffico (~5 su 34, colori `T6COL`) e catturabile.
- Pose con IK a due ossa (`limbIK`, `riderIK`, `placeRider`, prima di `seatPose`): mani sulle manopole e piedi su pedane/pedali
  calcolati nel sistema del mezzo. Bici: pedali che seguono la pedivella (`userData.crank`, stesso verso delle ruote). Moto da
  cross: da ferma seduta, in corsa in piedi sulle pedane (`U.mxSt`). Mezzi col volante (`steerWheel`): `wheelHands` mette le
  mani sul bordo del volante e le fa ruotare con lo sterzo.
- Salita dei mezzi limitata (`climb` ≤ 0,9 × velocità + 1,5, max 18 m/s): un gradino del terreno non lancia più in cielo.
- `micromobilità` — tipi `scooter`/`bike`/`skate`/`skates`/`uni` (monociclo elettrico) in `VT` (`micro: true`): `microBody`, pose `microPose`,
  pattini spostati sulle ginocchia con `microWear`/`microUnwear`; in piscina il mezzo torna a casa e tu nuoti.
- Traffico: **tutte le auto si catturano** (ti metti davanti, si fermano, E): `borrowCar` le trasforma in veicoli guidabili, chi
  guidava scende, viene sommerso da una doccia di scatoline DuoPower (`duoShower`, `DUO_BOX`, mucchio ai piedi), esulta
  saltellando e ringrazia (`DUO_THANKS`), poi se ne va (`WALKERS`); dopo 15 s un'altra auto la rimpiazza. I furgoni della concorrenza restano
  con `stealRival` (rebranding).
- Decappottabili: stile `cabrio` in `CAR_STYLES` (`cabrioCockpit`) con `cabrioDriver` (bionde, biondi, mori e more che salutano);
  guidandola il personaggio si vede al volante (`SEATS.cabrio`);
  auto in più su `PADO_ROADS` (Viale della Regione Veneto, Via delle Gramogne), traffico con `t.pref`.
- Rampe: tutte in `RAMP_SPOTS` ([x, z, angolo, lunghezza, larghezza, altezza], anche quelle di Padovaland), create **prima** di
  alberi, palme, cipressi, lampioni e oggetti. `addRamp` fa un cuneo a trapezio (ingresso largo `w0 = 1,45 × w`, `groundH` segue
  il trapezio), corrimano bianco/rossi e frecce gialle sul corridoio. `inRampLane(x, z, pad, land)` = corridoio d'accesso
  (`RAMP_LANE` = 18 m) e, con `land`, zona d'atterraggio: `nearRamp` lo usa per tenere lontani alberi e palme, `laneFree`
  sposta di lato lampioni e oggetti (`addProp`).
  Oltre a quelle fisse (~40 in tutto) se ne generano altre: **rotonde** (vie OSM `junction=roundabout/circular`, in `RB_JUMPS`):
  rampa esterna rivolta al centro per saltare l'anello e, sulle rotonde grandi (Corso), seconda rampa sull'isola per ripartire
  oltre; **strade** (`DRIVE`, non svincoli/autostrade): una ogni ~160 m a lato della carreggiata, lati e versi alternati, ≥70 m
  fra rampe. Ogni posizione passa da `rampFree` (impronta fuori da carreggiata, acqua, edifici, muri `wallNear`, zone `noGo`:
  sede fischer, Padovaland, gommista; rincorsa e atterraggio liberi).
- Oggetti fissi abbattibili con un mezzo (come i lampioni, `kind: 'lamp'`, `heavy`): `addTopple(obj, x, z, yaw, o)` (pivot alla base,
  il contenuto `inner` conserva l'orientamento cadendo). Totem delle attività (`bizDress` → `b.totem`), cartello del mercato,
  totem del Centro Grossisti (`VPO.totem`), totem prezzi Eni, pali delle tettoie delle aziende (vie OSM `roof`, `CANOPY_SPEC` →
  `CANOPIES`) e della pensilina del Tulipan Inn: abbattuta metà dei pali la tettoia crolla a terra (`canopiesUpdate`, non quelle
  dell'autolavaggio e del distributore Eni) e cadono anche gli altri pali.
- Mezzi parcheggiati guidabili (niente più mesh statiche con `addBoxCol`): furgoni dell'isola Eni (`ENI_VANS`), trattori
  stradali del F.lli Rigatto (`RIG_TRUCKS`, tipo `VT.truck`, `truckBody` con `userData.wheels` a 6 ruote), auto degli ospiti
  del Tulipan (`TULIP_CARS`), furgone C.L.M.D. di via Lisbona. Restano decorative solo le auto sui ponti sollevatori e sul
  tetto del C.L.M.D. Un nuovo mezzo parcheggiato va creato con `addVehicle`.
- Semirimorchi (`TRAILERS`, `addTrailer`, `trailerBody`, costanti `TRL`: perno `KP`, assale `AX`, ralla del trattore `FW`): 3 nel
  piazzale del Rigatto (posizioni scelte da `trlFree`: impronta e 24 m davanti al perno liberi) e 2 alla baia Fiscer (porte verso
  la baia). Solo `VT.truck` li aggancia: retromarcia con la ralla sotto il perno (aggancio automatico) o G / pulsante mobile
  "Aggancia"; G / "Sgancia" da fermi. `trailersUpdate` fa seguire il rimorchio (assale trascinato, max ~80° di sforbiciata, scivola
  lungo i muri); collisione solo sulla parte posteriore del rimorchio parcheggiato (`trailerCol`/`trailerUncol`), così il trattore
  ci passa sotto. Agganciato: trattore più lento, telecamera a 19 m. Non sincronizzati in multiplayer.
- Palme del Corso: una sola fila al centro dello spartitraffico (`palms` nel ciclo di `MEDIAN`).
- Spartitraffico del Corso (`MEDIAN`): ogni aiuola passa da `medianOk` (centro, angoli e lati fuori da `onCarriageway`), altrimenti
  si restringe o si scarta: niente erba sull'asfalto vicino a incroci e svincoli.
- Tetti degli edifici (`roofIdx`, `roofsAt`, `roofH`): i poligoni di collisione alti ≥ 2,5 m e "pieni" (spessore medio
  2·area/perimetro ≥ 2,4 m, quindi non muri o recinzioni) sono tetti. `groundH(x, z, y)` con la quota attuale li conta se
  `y ≥ h - 0,6`: mezzi (anche il monster truck, `monsterGround`) e personaggio che arrivano dall'alto restano sul tetto, ci corrono e
  cadono giù dal bordo; scendendo dall'auto sul tetto si resta lassù. Sotto il bordo il muro respinge: in volo (o a terra oltre
  15 m/s) il mezzo rimbalza e fa una capriola (`v.rollV`/`v.rollA`, `rollStep`, atterra dritto). `unstuckBld` riporta fuori dal
  lato più vicino un mezzo finito dentro un edificio. Banca Adria: due tetti (basamento + torre con collisione propria).
- `pista da motocross` — nel campo OSM `greenfield` tra l'Eni e il Centro Porsche (`MX`, costruito subito dopo `SITE`; centro del
  rettangolo del campo, assi `U`/`V`). Tracciato a serpentina che riempie il campo (~607 m): rettilineo lungo sul lato `v = 31`
  e 8 tratti su e giù (`X`, fra `VB` e `VT`) collegati da 7 tornanti (`HP`), punti `UV` → Catmull-Rom ricampionata ogni metro in
  `MX.S` con tangente e curvatura `ks`. Terreno vero: `MX.hAt(s, lat)` = profilo lungo la pista (whoops, tabletop `MX.tab`, doppio
  salto `MX.dbl`, salto finale in `FEAT`, posizionati con `sAt(u, v)`) + berm sul lato esterno delle curve, spalle in pendenza `SH`;
  `MX.h(x, z)` entra in `groundH` (vale per mezzi,
  monster truck, personaggio). Nastro di fango che segue il terreno, pozzanghere `MX.PUD` (frenano, sporcano `v.dirt`, schizzi
  `puff(..., mud)`), arco "MOTOCROSS FISCER" alla partenza a scacchi, balle di fieno (`MX.bales`, props) nelle curve, bandierine,
  cartello abbattibile, pista marrone sul radar. Moto da cross (`VT.moto`, micromobilità con pilota in piedi sulle pedane,
  `microBody`/`microPose`) in `MX.motos`. `mxUpdate`: cronometro a 4 settori in ordine (partenza sotto l'arco, solo con un mezzo e
  fuori missione), record in localStorage `fc_mx_best` (+$150). Alberi, palme e rampe stanno fuori (`nearRamp`, `noGo`).
- Marmittassello (`MARM`, `marmMesh`, `marmFit`, `marmUpdate`, dopo `mxUpdate`): power-up sulla pista da cross (tassello grigio
  rotante con anello giallo ed etichetta, sul tratto `u = -47`, `MX.sAt`). Solo le moto da cross lo prendono passandoci sopra
  (+$100): marmitta a forma di tassello montata sulla moto (`v.marm`, `userData.marm`), accelerazione ×2 (sgommata con fango/fumo
  e ritorni di fiamma), stacco ×√2 nella salita (salti alti il doppio). Resta per sempre su quella moto (localStorage `fc_marm`
  con gli indici di `MX.motos`); il power-up ricompare dopo 25 s per le altre moto.
- `BauBot: il robot da foratura` — il BauBot vero di fischer (carro cingolato bianco con fascia rossa a frecce, 4 stabilizzatori
  neri a fascia gialla, braccio robotico bianco, testa di foratura) che si comporta da cagnolino: `bbMake` (gruppi `tilt`/`body`,
  `neck`/`elbow`/`head` = braccio come collo, orecchie nere da bracchetto `ears`, coda = tubo nero `tail`, piedi `legs`), stato in
  `BB` (`st`: wander/beg/cuddle/eat/pee/fetch/return/sit/whine), `bbUpdate` dopo `marmUpdate`. Gira solo dentro `BOUND` (fuori dagli
  edifici, `bbFree`), schiva i mezzi e gira attorno a quelli fermi (`bbMove` guarda avanti 2,6 m con `bbCarAt` e tiene la
  deviazione `BB.detour` dallo stesso lato `BB.side` finché la via diretta è libera), il giocatore non lo attraversa. Nasce a 30-45 m dallo spawn con `BB.love` alto e la palla in
  bocca: non disturba subito. Con poco affetto chiede coccole (cuori) solo se sei entro 7 m;
  E vicino = coccola (`bbCuddle`, voce `interact` con `bb: true`, mobile "Coccola"); R = tassello (`bbFeed`, mobile "Tassello"):
  dopo 3 tasselli (o ogni 55-90 s) fa la pipì di tasselli alzando il cingolo sinistro (`tilt.rotation.z`, pool `BB_TAS`);
  palla rossa `BB.ball` (`st`: hand/air/ground/mouth): quando ha voglia di giocare (`BB.play` scaduto, ogni 30-50 s) e sei entro
  15 m te la porta lui ai piedi (`BB.offer`); si raccoglie passandoci sopra, T / mobile "Lancia" la lancia (`bbThrow`), lui la riporta
  ai piedi; una palla lasciata a terra se la va a riprendere; se finisce oltre il recinto si lamenta e dopo 12 s ne compare un'altra. Non sincronizzato in multiplayer.
- `Modalità caos` (easter egg nascosto, il gioco non lo suggerisce mai): si accende e si spegne **solo** lanciando la palla del
  BauBot (T) contro la macchinetta rossa Fiscer (`caosVendHit`: palla in volo/a terra, veloce, entro 1,05 m da `VEND_M`). La
  macchinetta trema e sputa un peperoncino gigante (spegnendo: una bottiglia d'acqua), il BauBot va a mangiarlo e sputa fuoco
  (`CAOS.unl`, `caosUnlockStep`). Stato in `CAOS` (contatore `#caos`, `body.caos` satura i colori, stazione `Radio Kaboom`).
  Violenza **solo da cartone animato**, nessuno si fa male: calci e auto lanciano i colleghi in aria (`caosLaunch`, `caosNpcStep`:
  volo, stelline, si rialzano e protestano `CAOS_OUCH`), macchie di ketchup e senape (`caosSplat`, `puff` con `mud` 2/3), le auto
  si prendono con le cattive (`caosEject`), schianti forti = `caosBoom` (KABOOM!), il BauBot col tassello esplosivo si gonfia,
  scoppia e si rimonta (`bbBoom`). Fuori dalla modalità caos valgono le regole di non violenza.
- Distanza visibile (`CULL`, `cullScan`, `cullUpdate`, prima di `frame`): gli oggetti con raggio ≤ 45 m oltre `cullCut(r)` =
  150 + 13·r metri (×0,75 su mobile) passano al layer 1 e non si disegnano (né ombre); edifici grandi, `InstancedMesh` e oggetti
  con `frustumCulled = false` restano sempre. Unità = figli della scena (scende nei gruppi più grandi di 45 m), centro seguito
  con `matrixWorld` (anche i mezzi in movimento), nuova scansione quando cambia il numero di figli della scena. I raggi
  `aimRay`/`paintRay` vedono tutti i layer. Da fuori città: ~4300 → ~250 draw call.
- Movimento a piedi e veicoli a sotto-passi (`collide` ogni ≤25 cm): niente attraversamento dei muri sottili a basso fps.
- Bloccati dentro un edificio: se il personaggio a piedi è dentro un poligono con tetto (`roofsAt`) sotto il bordo, `playerUpdate`
  salta `collide` (`p.trapped`, messaggio una volta): esce camminando in qualsiasi direzione; da fuori i muri bloccano come prima.
  Portico, bar, gommista e cerchi delle missioni non sono poligoni con tetto. I mezzi hanno già `unstuckBld`.
- `Dipingi di rosso il Rosso` — palazzo rosso con texture sbiadita `T.redCorFaded`; sopra ogni parete una lastra di vernice
  (`PAINT.walls`: `T.redCor` vivo + `alphaMap` su canvas della copertura, griglia 1 m in `cells`). Missione `paint`: zaino
  `paintPack` + pistolone `paintGun` (mano destra), V / tasto sinistro / mobile "Spruzza" tenuti premuti; `paintAt` dipinge con
  raggio `PAINT.R`, completata al 90% (`PAINT.GOAL`). Mira lungo il pitch completo (la telecamera si ferma prima, il mirino sale
  sullo schermo). Collega colpito dallo spruzzo: -$40 di lavanderia (`PAINT.fines`), fumetto e macchia; niente trapano né mezzi.
  Abbandono: Q (mobile "Abbandona" → "Conferma") due volte entro 3 s reali (`paintQuit`, `PAINT.quitAt`): vernice azzerata,
  cerchio di nuovo visibile ma `d.armed = false` finché non esci dal cerchio.
- Palazzo principale (`palazzo principale, blocco d'ingresso`): `CW.entr` con piano terra arretrato (`PORTICO.core`), piano
  superiore a sbalzo su pilastri tondi (`PORT_H`, `PORT_D`), parete rossa con porta girevole a vetri, insegna fischer sulla
  fascia bianca; `briseSoleil()` e `roofFascia()` anche sugli uffici. `CW.office` è ritagliato attorno all'ingresso per
  lasciare il portico passante.
- Confine con il distributore Eni: lati `IVY` di `BOUND` = muro rivestito d'edera (3,1 m) e pino marittimo `PINE` sul confine.
- Concessionari (`dealers`, `chargers`): Tesla parcheggiate davanti alla vetrina con l'insegna (`edgeToward` + `onEdge`, 4,6 m dal
  muro) e colonnine fra le auto; davanti al Centro Porsche la giostra più due sportive. Stili in `CAR_STYLES`: `sports` = profilo
  911 (fari tondi, parafanghi, fascia posteriore: `P911`), `ev` = berlina stile Model 3 (tetto in vetro, fari sottili: `TES`).
  Le elettriche ogni tanto si scaricano di colpo (`evGlitch`, `v.evNext`; non in missione né sull'auto dei dirigenti): errore nel
  riquadro, fumetto `myBubble` e imprecazione contro "Ilon Maschio" (`EV_CURSES`, `EV_ERRORS`).
- `Eni: distributore` — stazione **Enilive** (dalle foto Street View): pensilina con fascia blu e colonne bianche tonde, pompe
  grigie/blu (`pumps`), totem bianco alto con prezzi e "wash", chiosco bianco con fascia blu (OSM 58), cabina gas recintata.
  Autolavaggio nella tettoia OSM 85 (riferimento `WB.at(t, d)`: t lungo la tettoia, d<0 dentro): 6 box self-service con lance,
  portale automatico con spazzole (`washC` = `WASH_PORTAL`), cassa, aspiratori, scritte a terra (`eniDecal`: LAVAGGIO/USCITA,
  frecce), siepi su ghiaia lungo il Corso, isola semicircolare con furgoni parcheggiati, sbarre e divieto d'accesso.
- Pensilina rossa tra palazzo principale e produzione: niente auto parcheggiate; a metà pensilina il parcheggio `MPARK`
  (area verde, rastrelliere, cartello) con bici, monopattini e monocicli elettrici guidabili.
- `navTarget` — freccia/GPS per ogni missione.
- Scritte di insegne e cartelli: `ctex` passa il contesto a `fitText`, che rimpicciolisce il carattere se un testo non entra
  (secondo `textAlign` e posizione; le scritte ridotte finiscono in `FIT_LOG`). `signAspectFix()` (alla fine del caricamento) ridisegna
  le texture con testo sui pannelli con proporzioni diverse dal canvas (niente scritte schiacciate o stirate; sui pannelli larghi il
  carattere cresce fino al 62% dell'altezza). `textSprite` (fumetti ed etichette) si allarga col testo e va a capo fino a 3 righe.
- `trapano sempre in mano` — `handDrill` nella mano **destra** (`elbows[0]`/`armL` = lato destro del personaggio). Fora solo dove
  la punta tocca davvero: `aimHit()` lancia un raggio lungo l'asse del trapano fino alla punta contro `DRILLABLE` (tutto il mondo
  statico: muri, colonne, alberi e palme istanziati con `userData.wall = 'legno'`; esclusi persone, mezzi, oggetti mobili).
  `tipMark` è il cerchio sulla punta. In "Buca e Fissa" (`labUpdate`) la punta del trapano sta dove punti e si fora lì
  (il mirino resta solo per i tasselli).
- Debug: aprire con `#debug` espone `window.__g` (player, vehicles, missions, NPCS, MENSA, FIERA, startMission, ecc.).

## Test
```
pip install playwright && python3 -m playwright install chromium
python3 tools/build.py
python3 tests/fuzz.py          # input casuali, deve stampare [] (nessun errore)
python3 tests/mp_test.py       # multiplayer con stanza finta
python3 tests/supa_test.py     # Supabase finto: due pagine, multiplayer + classifica
python3 tests/lb_test.py       # classifica con database finto
python3 tests/pado_test.py     # Padovaland: steccato, rampe, trampolini, micromobilità, decappottabili
python3 tests/spazio21_test.py  # noleggio su pedane, gommista + monster truck, padel e beach volley
python3 tests/traffic_test.py   # cattura di auto e decappottabili, guidatori vari
python3 tests/duo_test.py       # doccia di DuoPower sul proprietario dell'auto catturata, che esulta e ringrazia
python3 tests/drill_test.py     # trapano nella destra, fori dove tocca la punta (muro, albero, Buca e Fissa)
python3 tests/paint_test.py    # Dipingi di rosso il Rosso: spruzzo, lavanderia colleghi, completamento
python3 tests/paint_quit_test.py  # abbandono della missione Dipingi il Rosso (PC e mobile)
python3 tests/mob_paint.py     # mobile verticale/orizzontale con pistolone e pulsante Spruzza
python3 tests/accept_test.py    # mensa/lavaggio: niente freccia finché non si accetta (anche mobile); se non accettate non bloccano le altre missioni
python3 tests/mob_micro.py     # mobile verticale/orizzontale in sella al monopattino
python3 tests/mob_fiera.py     # mobile: prodotto delle scatole leggibile nell'Allestimento Fiera
python3 tests/veh_test.py      # trenino, muletto e monster truck con il pilota visibile
python3 tests/monster_test.py  # monster truck: sospensioni, salita sul tetto di un'auto e di un furgone, atterraggio morbido
python3 tests/snack_test.py    # macchinetta Fiscer: caffè, peperoncino (fuoco), fagioli (scoregge); PC e mobile
python3 tests/parked_test.py   # furgoni Eni, camion del Rigatto, auto del Tulipan; aggancio/traino/sgancio dei semirimorchi (anche mobile)
python3 tests/roof_test.py     # salto sul tetto di un capannone, corsa e caduta dal bordo, urto in volo con capriola, mai dentro gli edifici
python3 tests/stuck_test.py    # dentro un edificio per sbaglio: si esce camminando; da fuori il muro blocca
python3 tests/mx_test.py       # pista da cross: dentro il campo, salti con moto/monster/auto, giro veloce senza lanci, Marmittassello, pozzanghere, giro cronometrato, mobile
python3 tests/cull_test.py     # distanza visibile: meno draw call da fuori città, mezzo e oggetti vicini sempre visibili
python3 tests/baubot_test.py   # BauBot: resta nel recinto, coccole, tasselli e pipì col cingolo alzato, riporta la palla, schiva i mezzi, mobile
python3 tests/caos_test.py     # modalità caos: sblocco con la palla sulla macchinetta, colleghi in volo, BauBot che scoppia, spegnimento, mobile
python3 tests/topple_test.py   # totem, cartelli e pali delle tettoie abbattibili (crollo della tettoia), palme del Corso in una fila
python3 tests/ramps_test.py    # rampe lungo le strade e salto della rotonda del Corso
python3 tests/viale_test.py    # Viale della Regione Veneto: attività vere e le 3 missioni della via
python3 tests/belgio_test.py   # via Belgio: attività vere, betoniera, palloncini, collaudo
python3 tests/lisbona_test.py  # via Lisbona: attività vere, giro del caffè, baie di carico, perdite idrauliche
python3 tests/corso_test.py    # Corso Stati Uniti: hotel, uffici, officina, InPosta; navetta, pacchi, a secco fino all'Eni
python3 tests/portogallo_test.py  # via Portogallo: centro all'ingrosso, capannoni ricalcati; lista dei grossisti, addobbi, fiori
python3 tests/shot.py '[{"js":"document.getElementById(\"nick\").value=\"Tester\";__g.start()","wait":1500,"shot":"shots/a.png"}]'
```
Facoltativo, per lavorare offline: copia three.js 0.160 (`build/three.module.js`) in `vendor/three.module.js`.
Con una variabile `CHROME=/percorso/chrome` i test usano quel browser invece del Chromium di Playwright.

## Pubblicazione
Il gioco gira come artifact su claude.ai (capability dichiarate: db con regole
`scores` read:view write:owner, `scores/{self}` read:view write:interact; room con topics `emote`/`horn` = interact; user).
Si pubblica caricando `dist/index.html` sull'artifact (le pagine pubbliche vanno aggiornate dal proprietario).
Su GitHub Pages (https://blackpope83.github.io/f-city/) lo pubblica `.github/workflows/pages.yml` a ogni push su `main`;
lì classifica e multiplayer usano Supabase (serve aver eseguito `supabase/scores.sql` e attivato gli accessi anonimi).
