// ===== V3: connected scenes, new interiors, bosses and missions =====
Object.assign(INAMES, { castellana: 'LA CASTELLANA', sanignacio: 'CENTRO SAN IGNACIO', metro: 'METRO · ESTACIÓN ALTAMIRA', alazan: 'EL ALAZÁN', migas: "MIGA'S" });
Object.assign(IMUSIC, { sanignacio: 'chacao', metro: 'pause', alazan: 'salsa', migas: 'jazz' });
Object.assign(IEXIT, { sanignacio: 24, metro: 24, alazan: 24, migas: 24 });
const IPARENT = { alazan: 'castellana', migas: 'castellana' };
DOORS.push({ x: 2002, to: 'sanignacio' }, { x: 3341, to: 'metro' });
Object.assign(GIVER_SCENE, { operador: 'metro', mototaxista: 'castellana', fiscal: 'street', cajero: 'sanignacio', entrenador: 'gym', w_migas: 'migas', w_arturos: 'arturos', w_tasca: 'tasca' });
// which outdoor scene a place belongs to (for routing objective arrows)
const parentOf = id => (scene(id).outdoor ? id : (scene(id).parent || 'street'));

function newCastellana() {
  const s = { id: 'castellana', w: CAST_W, top: 140, bot: 197, ents: [], props: [], picks: [], proj: [], motos: [], birds: [], carts: [], spots: [], outdoor: true, cv: CAST, cvN: CAST_N, pOff: 2000,
    doors: [{ x: 306, to: 'alazan' }, { x: 1210, to: 'migas' }], exits: [{ x: 6, to: 'street', label: '← ALTAMIRA' }], name: 'LA CASTELLANA' };
  for (const x of [120, 460, 690, 1120, 1480, 1700]) addProp(s, 'trash', x, 146, {});
  for (const x of [760, 1040]) addProp(s, 'pot', x, 145, {}); addProp(s, 'kiosk', 600, 150, {}); addProp(s, 'cone', 1810, 186, {}); addProp(s, 'cone', 1825, 172, {}); addProp(s, 'box', 1400, 172, { drop: 'paraguas' });
  for (let i = 0; i < 14; i++) s.ents.push(mkCiv(rr(60, CAST_W - 80), rr(s.top, s.bot), pick(ROLES)));
  const sp = (x, y, role, o) => { const e = mkCiv(x, y, role, Object.assign({ fixed: true, st: 'idle' }, o)); s.ents.push(e); return e; };
  sp(880, 170, 'worker', { npcId: 'mototaxista', talk: 'giver', giver: 'mototaxi' }); sp(1260, 160, 'business', { talk: 'qa', qa: qi('Ricardo, tienes que bajar') });
  sp(980, 186, 'trendy', { talk: 'qa', qa: qi('¿Usted es el de los videos') });
  for (let i = 0; i < 5; i++) s.birds.push({ x: rr(820, 1060), y: rr(160, 190), z: 0, vz: 0, vx: 0, st: 'peck', t: rr(0, 9) });
  scene('street'); return s;
}
const V3_INTERIORS = {
  sanignacio(s, staff, cust) {
    staff(120, 'business', { npcId: 'cajero', talk: 'giver', giver: 'pagomovil', look: 'business' }); cust(6);
    for (const [x, y] of [[230, 186], [470, 178]]) { addProp(s, 'table', x, y, {}); addProp(s, 'chair', x - 18, y, {}); addProp(s, 'chair', x + 18, y, {}); }
    addProp(s, 'vending', 560, 154, {});
    s.spots.push({ x: 340, y: 152, label: 'Usar la escalera mecánica|Ride the escalator', fn: () => { G.p.react = 'belly'; G.p.reactT = 2; AU.sfx('trombone', 0.6); runTalk([[G.p, tr('La escalera se detuvo.|The escalator stopped.')], [G.p, '...'], [G.p, tr('Dice "capacidad máxima: 2 personas". Somos uno y la lipa.|It says "max 2 people". It\'s me and the belly.')]]); } });
  },
  metro(s, staff, cust) {
    staff(52, 'staff', { talk: 'qa', qa: qi('¿Me dejas medirte'), look: 'staff' });
    staff(150, 'police', { npcId: 'operador', talk: 'giver', giver: 'metromalandro', look: 'police' });
    for (let i = 0; i < 7; i++) s.ents.push(mkCiv(rr(420, 620), rr(160, 200), pick(ROLES), { fixed: true, st: 'idle', phoneIdle: chance(0.5), faceDir: chance(0.5) ? 1 : -1 }));
    s.live = drawMetroLive;
    s.spots.push({ x: 196, y: 152, label: 'Pasar el torniquete|Go through the turnstile', fn: () => { AU.sfx('trombone'); addFloat(G.p.x, G.p.y - 62, tr('ERROR: BATATAS Y LIPA FUERA DE NORMA|ERROR: CALVES & BELLY OUT OF SPEC'), '#ff6040'); unlockAch('metro'); G.sv.metroGag = 1; runTalk([[G.p, tr('Paso de lado.|I\'ll go sideways.')], [G.p, '...'], [G.p, tr('De lado tampoco. La lipa.|Not sideways either. The belly.')], [G.p, tr('Salto el torniquete. Con permiso.|Hopping the turnstile. Excuse me.')]]); } },
      { x: 520, y: 152, pri: 5, label: 'Tomar el tren a Chacao|Take the train to Chacao', fn: () => { if (!G.sc.trainHere) { say(G.p, null, { text: tr('No ha llegado el tren. Típico.|Train\'s not here. Typical.'), force: 1 }); return; } unlockAch('metroviaje'); AU.sfx('door'); enterScene('street', 993); setTimeout(() => announce('METRO CHACAO', '#ffa040'), 400); } });
  },
  alazan(s, staff, cust) {
    staff(330, 'staff', { talk: 'qa', qa: qi('¿Otra Polar'), shopCat: 'arturos' }); cust(5);
    for (const [x, y] of [[110, 180], [200, 192], [380, 176]]) { addProp(s, 'table', x, y, {}); addProp(s, 'chair', x - 18, y, {}); addProp(s, 'chair', x + 18, y, {}); }
    s.spots.push({ x: 300, y: 152, label: 'Pedir una parrilla|Order a mixed grill', fn: () => { runTalk([[G.p, tr('Una parrilla para uno.|A mixed grill for one.')], [s.ents[0], tr('¿Para uno? Eso es para seis.|For one? That serves six.')], [G.p, tr('Para uno.|For one.')]], () => { for (let i = 0; i < 2; i++) dropItem('f_empanada', G.p.x + 10 + i * 8, G.p.y); }); } });
  },
  migas(s, staff, cust) {
    staff(250, 'staff', { talk: 'qa', qa: qi('¿Te despacho'), shopCat: 'panaderia' }); cust(3);
    s.ents.push(mkCiv(56, 186, 'senora', { fixed: true, st: 'idle', npcId: 'w_migas', talk: 'witness', faceDir: 1 }));
    addProp(s, 'table', 120, 190, {}); addProp(s, 'chair', 100, 188, {}); addProp(s, 'table', 330, 180, {}); addProp(s, 'chair', 350, 180, {});
  },
};
// extra witnesses for the Pago Móvil mystery live in existing interiors
const V3_WITNESS = { arturos: [80, 'business', 'w_arturos'], tasca: [180, 'viejo', 'w_tasca'] };
const WITNESS_LINES = {
  w_migas: ['El pago se hizo. Yo vi la pantalla. Decía "procesando".|The payment went through. I saw the screen. It said "processing".', 'Desde el martes dice "procesando".|It\'s said "processing" since Tuesday.'],
  w_arturos: ['Un tipo de traje verde cobraba "comisión de tasa del día".|A guy in a green suit charged a "daily rate fee".', 'Cada vez que le preguntaba, la tasa subía.|Every time I asked, the rate went up.'],
  w_tasca: ['¿Don Dólar? Vive en el San Ignacio. Cobra hasta por respirar.|Don Dólar? Lives in San Ignacio. Charges even for breathing.', 'Si lo ves, no le preguntes la tasa. Duele.|If you see him, don\'t ask the rate. It hurts.'],
};

// ---- new bosses ----
Object.assign(BOSSES, {
  mototaxi: { name: 'EL REY DEL MOTOTAXI|THE MOTOTAXI KING', hp: 300, spd: 46,
    intro: [['b', '¡Epa, gordo! ¿Pa\' dónde vas? ¡Te llevo!|Hey, big guy! Where to? I\'ll take you!'], ['r', 'Camino.|I walk.'], ['b', '¡Hasta Altamira son cinco verdes!|Five bucks to Altamira!'], ['r', 'Altamira queda ahí.|Altamira is right there.'], ['b', '¡Tarifa dinámica, mi pana! ¡Y con esa lipa, recargo por peso!|Surge pricing, bro! And with that belly, there\'s a weight surcharge!']],
    lines: ['¡Te hago precio! ¡Cuatro verdes!|I\'ll give you a deal! Four bucks!', '¡Con recargo nocturno!|Plus night surcharge!', '¡Pago móvil no, que no llega!|No mobile pay, it never arrives!', '¡Tres verdes y te dejo en la puerta!|Three bucks, door to door!'],
    call: '¡MUCHACHOS, CARRERA DOBLE!|BOYS, DOUBLE FARE!', nego: '¡Ya va! ¡Gratis! ¡La carrera es gratis!|Wait! Free! The ride is free!', negoR: 'Sigo caminando.|I\'ll keep walking.',
    defeat: '¡Me quedé sin gasolina y sin clientes!|Out of gas and out of customers!', helpers: ['motorizado', 'motorizado'], charge: '¡ABRAN PASO, QUE VOY CON PASAJERO!|MAKE WAY, I\'VE GOT A FARE!', moto: '#e8c020' },
  trafico: { name: 'EL SEÑOR DEL TRÁFICO|THE LORD OF TRAFFIC', hp: 380, spd: 30,
    intro: [['b', '*PIIIIII* ¡Alto ahí! Esta avenida está cerrada desde 1998.|*WHISTLE* Halt! This avenue has been closed since 1998.'], ['r', '¿Por qué?|Why?'], ['b', 'Porque sí. Y porque hay tráfico.|Because. And because traffic.'], ['r', 'Yo voy a pie.|I\'m on foot.'], ['b', '¡Los peatones también hacen cola!|Pedestrians wait in line too!']],
    lines: ['¡Toque de corneta!|Honk honk!', '¡Hay tráfico hasta en la barra de vida!|There\'s traffic even in my health bar!', '¡Desvío por la Cota Mil!|Detour via the Cota Mil!', '¡Prohibido estacionar la lipa!|No parking that belly!'],
    call: '¡QUE PASEN LOS CARROS!|LET THE CARS THROUGH!', nego: 'Bueno... te dejo pasar por el hombrillo.|Fine... you can use the shoulder.', negoR: 'Prefiero por el medio.|I prefer the middle.',
    defeat: '¡Se despejó la Miranda! ¡Es un milagro!|Miranda is clear! It\'s a miracle!', helpers: ['buscapleitos', 'choro'], charge: '¡CANAL DE CONTRAFLUJO!|CONTRAFLOW LANE!' },
  dolar: { name: 'DON DÓLAR PARALELO|DON PARALLEL DOLLAR', hp: 360, spd: 40,
    intro: [['b', 'Bienvenido, Ricardo. Hoy la tasa está... *revisa el teléfono*... más alta.|Welcome, Ricardo. Today\'s rate is... *checks phone*... higher.'], ['r', 'Vine por el pago móvil de la gente.|I\'m here for people\'s mobile payments.'], ['b', 'Ese pago está "procesando". Como todo en este país.|That payment is "processing". Like everything here.'], ['r', 'Yo proceso rápido.|I process fast.']],
    lines: ['¡Mi tasa subió mientras me pegabas!|My rate went up while you hit me!', '¡Eso te va a costar en divisas!|That\'ll cost you in foreign currency!', '¡Comisión por golpe!|Per-hit fee!', '¡Acepto Zelle!|I take Zelle!'],
    call: '¡ASESORES FINANCIEROS!|FINANCIAL ADVISORS!', nego: 'Hagamos un trato: te pago a tasa oficial.|Let\'s deal: I\'ll pay you at the official rate.', negoR: '¿Cuál de todas?|Which one?',
    defeat: '¡Me devaluaron!|I\'ve been devalued!', helpers: ['pavosaurio', 'pavosaurio'], charge: '¡CORRIDA CAMBIARIA!|CURRENCY RUN!' },
});
const BOSS_LOOKS = {
  mototaxi: { lH: 21, tH: 21, hH: 8, tw: 22, lw: 5, aw: 5, aL: 16, skin: '#a86c3f', hair: '#101010', hs: 'helmet', capC: '#e8c020', glass: null, top: '#f07020', topT: 'vest', acc2: '#f8f8f8', chain: true, bot: '#2a3a6a', botT: 'pants', shoe: '#222', sleeve: false, belly: 6, must: true },
  trafico: { lH: 23, tH: 21, hH: 8, tw: 22, lw: 5, aw: 5, aL: 17, skin: '#c68b5a', hair: '#202020', hs: 'cap', capC: '#f8f8f8', glass: 'sun', top: '#1c3a7a', topT: 'vest', acc2: '#e8f020', bot: '#1c2440', botT: 'pants', shoe: '#111', sleeve: true, belly: 5, must: true, badge: '#e0c040' },
  dolar: { lH: 22, tH: 20, hH: 8, tw: 20, lw: 5, aw: 5, aL: 16, skin: '#e0ac7e', hair: '#e8e8e8', hs: 'hat', capC: '#1a5a2a', glass: 'yes', top: '#1f7a3a', topT: 'jacket', acc2: '#f4f4f0', chain: true, bot: '#1f7a3a', botT: 'pants', shoe: '#2a1a0a', sleeve: true, belly: 4, must: true, badge: '#ffd840' },
};
// boss-specific behaviour hooks (called from updBoss / hitEnt)
const BOSS_HOOKS = {
  mototaxi: { tick(e, dt) { if (e.st === 'charge') e.mount = BOSSES.mototaxi.moto; else e.mount = null; if (e.st === 'approach' && e.sayCD <= 0 && chance(0.01)) { say(e, null, { text: tr(pick(BOSSES.mototaxi.lines)) }); e.sayCD = 4; AU.sfx('horn', 0.5); } } },
  trafico: {
    tick(e, dt) {
      e.jamT = (e.jamT || 6) - dt; if (e.jamT <= 0) { if (e.jam > 0) { e.jam = 0; e.jamT = rr(5, 8); if (e.pend) { e.hp -= e.pend; addFloat(e.x, e.y - 70, '-' + e.pend + tr(' ¡SE DESPEJÓ!| CLEARED!'), '#80ff80'); e.pend = 0; if (e.hp <= 0 && !e.beaten) { e.beaten = 1; bossDefeat(e); } } } else { e.jam = 2.5; e.jamT = 2.5; addFloat(e.x, e.y - 70, tr('¡HAY TRÁFICO!|TRAFFIC JAM!'), '#ffe040'); AU.sfx('horn'); } }
      e.coneT = (e.coneT || 4) - dt; if (e.coneT <= 0) { e.coneT = rr(5, 8); for (let i = 0; i < 3; i++) addProp(G.sc, 'cone', clamp(G.p.x + rr(-60, 60), 20, G.sc.w - 20), clamp(G.p.y + rr(-15, 15), G.sc.top, G.sc.bot), {}); G.sc.carts.push({ x: G.camX - 30, y: clamp(G.p.y + rr(-10, 10), G.sc.top, G.sc.bot), vx: 170, t: 0, car: pick(['#c02828', '#e8c040', '#2850a0']) }); AU.sfx('horn'); say(e, null, { text: tr('¡DESVÍO!|DETOUR!'), force: 1 }); }
    },
    onHit(e, dmg) { if (e.jam > 0) { e.hp += dmg; e.pend = (e.pend || 0) + dmg; } },
  },
  dolar: {
    tick(e, dt) { e.rate = (e.rate || 36) * (1 + rr(-0.004, 0.012)); if (chance(dt * 0.6)) for (let i = 0; i < 4; i++) spawnPart(e.x, e.y, 40, { col: chance(0.5) ? '#5ab05a' : '#9ad09a', vx: rr(-60, 60), vz: rr(20, 90), life: 1.4, sz: 2, grav: 1 }); },
    onHit(e, dmg) { if (chance(0.2)) { e.hp -= dmg; addFloat(e.x, e.y - 72, tr('¡DEVALUACIÓN! x2|DEVALUATION! x2'), '#80ff80'); } },
  },
};

// ---- new missions (each a different kind of objective) ----
Object.assign(MISSIONS, {
  metromalandro: { t: 'Metro Malandro|Metro Malandro', d: 'Protege la torta de tres leches de los malandros del andén.|Protect the tres leches cake from the platform thugs.', giver: 'operador',
    intro: [['g', 'Ciudadano, esa señora lleva una torta de tres leches para un cumpleaños en Propatria.|Citizen, that lady is taking a tres leches cake to a birthday in Propatria.'], ['g', 'Y los malandros del andén huelen el dulce desde Petare.|And the platform thugs can smell sugar from Petare.'], ['r', 'La torta no se toca.|Nobody touches the cake.']],
    steps: [{ k: 'protect', txt: 'Protege la torta de tres leches en el andén (2 oleadas)|Protect the tres leches cake on the platform (2 waves)', at: { sc: 'metro', x: 560 }, waves: [['malandro', 'choro', 'choro'], ['malandro', 'buscapleitos', 'malandro', 'choro']] }],
    end: [['g', '¡La torta llegó intacta! Bueno... casi.|The cake made it! Well... almost.'], ['r', 'Le falta una esquina.|There\'s a corner missing.'], ['g', '...|...'], ['r', 'Control de calidad.|Quality control.']], reward: { ach: ['metromalandro'], track: 'pause', score: 2500 } },
  mototaxi: { t: 'Tarifa Dinámica|Surge Pricing', d: 'Derrota al Rey del Mototaxi antes de que suba la tarifa (90 s).|Beat the Mototaxi King before the fare goes up (90 s).', giver: 'mototaxista',
    intro: [['g', 'Pana, el Rey del Mototaxi nos cobra peaje a todos los mototaxistas.|Bro, the Mototaxi King charges every rider a toll.'], ['g', 'Cada minuto sube la tarifa. Hay que pararlo rápido.|The fare goes up every minute. Stop him fast.'], ['r', 'Rápido es mi segundo nombre. El primero es Ricardo.|Fast is my middle name. First is Ricardo.']],
    steps: [{ k: 'boss', boss: 'mototaxi', timer: 90, txt: 'Derrota al Rey del Mototaxi en la Plaza La Castellana|Beat the Mototaxi King at Plaza La Castellana', at: { sc: 'castellana', x: 900 } }],
    end: [['g', '¡Carreras a precio justo otra vez!|Fair fares again!'], ['g', 'Para ti, gratis. Bueno, cobro la lipa aparte.|Free for you. Well, the belly costs extra.']], reward: { ach: ['mototaxi'], weapon: 'barrera', score: 3500 } },
  trafico: { t: 'La Cola Eterna|The Eternal Jam', d: 'El Señor del Tráfico tiene paralizada la Miranda.|The Lord of Traffic has Miranda gridlocked.', giver: 'fiscal',
    intro: [['g', 'Ricardo, la Miranda lleva tres días trancada. Hay gente que se casó en la cola.|Ricardo, Miranda has been jammed for three days. People got married in line.'], ['g', 'Dicen que el culpable es el Señor del Tráfico.|They say the Lord of Traffic is to blame.'], ['r', 'Voy caminando. Llego antes.|I\'ll walk. I\'ll get there first.']],
    steps: [{ k: 'boss', boss: 'trafico', txt: 'Derrota al Señor del Tráfico en la Av. Miranda (frente al San Ignacio)|Beat the Lord of Traffic on Av. Miranda (by San Ignacio)', at: { sc: 'street', x: 1950 } }],
    end: [['g', '¡Se movió la cola! ¡Lloren, caraqueños!|The line moved! Weep, Caraqueños!']], reward: { ach: ['trafico'], weapon: 'cono', score: 4000 } },
  pagomovil: { t: 'El Peo del Pago Móvil|The Mobile Payment Mess', d: 'Un pago que nadie sabe si llegó. Investiga con tres testigos.|A payment nobody knows arrived. Question three witnesses.', giver: 'cajero',
    intro: [['g', 'Ricardo, mi pago móvil salió hace una semana y nunca llegó.|Ricardo, my mobile payment left a week ago and never arrived.'], ['r', '¿Revisaste el número?|Did you check the number?'], ['g', 'Diecisiete veces. Hay testigos: una señora en Miga\'s, un señor en Arturo\'s y uno en la Tasca.|Seventeen times. There are witnesses: a lady at Miga\'s, a man at Arturo\'s and one at the Tasca.']],
    steps: [{ k: 'clues', need: ['w_migas', 'w_arturos', 'w_tasca'], txt: 'Habla con los testigos: Miga\'s (La Castellana), Arturo\'s y la Tasca|Talk to the witnesses: Miga\'s (La Castellana), Arturo\'s and the Tasca' },
      { k: 'boss', boss: 'dolar', txt: 'Enfrenta a Don Dólar Paralelo en el Centro San Ignacio|Face Don Parallel Dollar at Centro San Ignacio', at: { sc: 'sanignacio' } }],
    end: [['g', '¡LLEGÓ! ¡Me llegó la notificación!|IT ARRIVED! I got the notification!'], ['g', '...|...'], ['g', 'Ah no. Es publicidad.|Oh no. It\'s an ad.'], ['r', 'Vuelve a revisar mañana.|Check again tomorrow.']], reward: { ach: ['pagomovil'], weapon: 'dorada', score: 4500 } },
  reto: { t: 'Reto del Tronco|The Tronco Challenge', d: 'Haz un combo de 15 golpes en 40 segundos contra los sparrings.|Land a 15-hit combo in 40 seconds against the sparring partners.', giver: 'entrenador',
    intro: [['g', 'Bro, si haces un combo de quince en cuarenta segundos, te doy el pase VIP.|Bro, land a fifteen-hit combo in forty seconds and you get the VIP pass.'], ['r', '¿Qué incluye el VIP?|What does VIP include?'], ['g', 'Toallas.|Towels.']],
    steps: [{ k: 'combo', n: 15, time: 40, txt: 'Combo de 15 golpes antes de que acabe el tiempo|15-hit combo before time runs out', at: { sc: 'gym' } }],
    end: [['g', '¡QUINCE! ¡Con barriga y todo!|FIFTEEN! Belly and all!'], ['g', 'Toma tu toalla VIP.|Here\'s your VIP towel.']], reward: { ach: ['reto'], score: 2000 } },
});
MORDER.push('metromalandro', 'mototaxi', 'trafico', 'pagomovil', 'reto');
Object.assign(ACH, { metromalandro: 'La Torta No Se Toca|Hands Off the Cake', mototaxi: 'Tarifa Justa|Fair Fare', trafico: 'Se Movió la Cola|The Line Moved', pagomovil: 'Pago Procesado|Payment Processed', reto: 'Pase VIP con Toalla|VIP Towel Pass', castellana: 'Turista en La Castellana|Castellana Tourist' });
PROPS.torta = { hp: 60, w: 7, protect: 1, draw(c, d) { P(c, -8, -12, 16, 4, '#e8e8f0'); P(c, -7, -18, 14, 7, '#f8f0e0'); P(c, -7, -18, 14, 2, '#ffffff'); P(c, -5, -20, 2, 2, '#e04050'); P(c, 1, -20, 2, 2, '#e04050'); if (d) { P(c, 3, -18, 4, 5, '#d8c890'); } P(c, -9, -8, 18, 8, '#8a6a4a'); }, debris: ['#f8f0e0', '#e04050'] };

// ---- mission hooks for the new step kinds ----
function beginStepV3(s, d) {
  if (s.k === 'combo') { d.timer = s.time; G.combo = 0; }
  if (s.k === 'clues') d.got = d.got || [];
}
function missionTickV3(s, d, dt) {
  const p = G.p, sc = G.sc, inPlace = s.at && sc.id === s.at.sc && (s.at.x == null || Math.abs(p.x - s.at.x) < 200);
  if (s.k === 'protect') {
    if (!d.cake && inPlace) { d.cake = addProp(sc, 'torta', s.at.x, 176, {}); if (d.cakeHp != null) d.cake.hp = d.cakeHp; d.wave = d.wave || 0; d.list = null; }
    if (d.cake && sc.id === s.at.sc) {
      d.cakeHp = d.cake.hp;
      if (!d.list && d.wave < s.waves.length) { d.list = s.waves[d.wave].map((t, i) => { const side = i % 2 ? 1 : -1, e = mkEnemy(t, clamp(d.cake.x + side * rr(140, 200), 16, sc.w - 16), rr(sc.top, sc.bot), 'm'); e.tgt = d.cake; e.dir = -side; sc.ents.push(e); return e; }); announce(tr('¡OLEADA ' + (d.wave + 1) + '!|WAVE ' + (d.wave + 1) + '!'), '#ff8040'); say(d.list[0], null, { text: tr('¡Esa torta es nuestra!|That cake is ours!'), force: 1 }); }
      if (d.list && d.list.every(e => e.counted)) { d.wave++; d.list = null; if (d.wave >= s.waves.length) { d.cake.dead = true; advanceStep(); } }
      if (d.cake.hp <= 0) failMission(tr('¡Se comieron la torta!|They ate the cake!'));
    }
  }
  if (s.k === 'combo' && sc.id === s.at.sc) {
    if (!d.spawned) { d.spawned = 1; d.list = ['gymbro', 'gymbro', 'gymbro'].map((t, i) => { const e = mkEnemy(t, clamp(p.x + (i - 1) * 50 + 40, 20, sc.w - 20), rr(sc.top + 10, sc.bot), 'spar'); e.hp = e.maxhp = 999; e.sparring = 1; sc.ents.push(e); return e; }); }
    d.timer -= dt; if (G.combo >= s.n) { d.list.forEach(e => { e.st = 'flee'; e.defeated = true; e.counted = true; }); advanceStep(); }
    else if (d.timer <= 0) { d.list.forEach(e => { e.st = 'flee'; e.defeated = true; e.counted = true; }); failMission(tr('Se acabó el tiempo. Dice que la toalla será otro día.|Time\'s up. The towel will have to wait.')); }
  }
  if (s.k === 'boss' && s.timer && d.spawned && G.boss) { d.timer = (d.timer == null ? s.timer : d.timer) - dt; if (d.timer <= 0) { const b = G.boss; b.st = 'flee'; b.dead = true; G.boss = null; failMission(tr('¡Subió la tarifa! El Rey del Mototaxi se escapó.|The fare went up! The Mototaxi King got away.')); } }
}
function failMission(why) {
  if (!G.mission) return; const d = G.mission.d;
  if (d.cake) d.cake.dead = true; if (d.list) d.list.forEach(e => { if (!e.counted) { e.st = 'flee'; e.defeated = true; e.counted = true; } });
  G.mission = null; G.carry = null; G.boss = null; announce(T('missionFail'), '#ff4040'); AU.sfx('trombone'); AU.cur = null; updateMusic();
  runTalk([[G.p, why], [G.p, '...'], [G.p, tr('Lo intento otra vez. Con calma.|I\'ll try again. Calmly.')]]);
}
function witnessTalk(e) {
  const s = curStep(); const lines = WITNESS_LINES[e.npcId];
  if (s && s.k === 'clues') { const d = G.mission.d; d.got = d.got || []; if (!d.got.includes(e.npcId)) d.got.push(e.npcId); runTalk([[e, tr(lines[0])], [e, tr(lines[1])], [G.p, tr('Anotado.|Noted.')]], () => { announce(tr('PISTA ' + d.got.length + '/3|CLUE ' + d.got.length + '/3'), '#80ffff'); if (s.need.every(n => d.got.includes(n))) advanceStep(); }); }
  else runTalk([[e, tr(pick(['¿Pago móvil? Ni me hables.|Mobile pay? Don\'t get me started.', 'Aquí todo está "procesando".|Everything here is "processing".']))]]);
}
function cakeHit(att, cake) { cake.hp -= 12; cake.flash = 0.15; cake.shk = 0.3; AU.sfx('splash', 0.6); addFloat(cake.x, cake.y - 26, tr('¡LA TORTA!|THE CAKE!'), '#ff80a0'); for (let i = 0; i < 6; i++) spawnPart(cake.x, cake.y, 14, { col: '#f8f0e0', vx: rr(-60, 60), vz: rr(30, 100), life: 0.8, sz: 2, grav: 1 }); att.st = 'recover'; att.stT = 0; if (chance(0.3)) say(att, null, { text: tr(pick(['¡Qué rica!|Yummy!', '¡Tres leches, mi amor!|Tres leches, baby!'])) }); }
// add witnesses + combo-challenge trainer to existing interiors after they are created
function v3SceneExtras(s) {
  const w = V3_WITNESS[s.id]; if (w) s.ents.push(mkCiv(w[0], 186, w[1], { fixed: true, st: 'idle', npcId: w[2], talk: 'witness', faceDir: 1 }));
  if (s.id === 'gym') { const e = mkCiv(150, 190, 'gym', { fixed: true, st: 'idle', npcId: 'entrenador', talk: 'giver', giver: 'reto', faceDir: 1 }); e.look.capC = '#ffe040'; s.ents.push(e); }
  if (s.id === 'street') { s.ents.push(mkCiv(1900, 150, 'police', { fixed: true, st: 'idle', npcId: 'fiscal', talk: 'giver', giver: 'trafico' })); s.spots = s.spots.filter(sp => sp.x !== 3341); }
}
function routeX(sc, tg) {
  if (tg.sc === sc.id) return tg.x;
  if (!sc.outdoor) return sc.exitX;
  const tp = parentOf(tg.sc);
  if (tp === sc.id) { const d = (sc.doors || []).find(d => d.to === tg.sc); return d ? d.x : null; }
  const ex = (sc.exits || []).find(e => e.to === tp); return ex ? ex.x : null;
}
function signStreetExit() { const c = STREET.getContext('2d'); P(c, 3800, BASE - 44, 2, 46, '#555'); P(c, 3762, BASE - 56, 76, 12, '#1a6a3a'); P(c, 3762, BASE - 56, 76, 1, '#fff'); drawText(c, 'LA CASTELLANA →', 3800, BASE - 53, '#fff', { align: 'c' }); }
