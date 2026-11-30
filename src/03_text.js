// ===== LOCALIZATION + COMEDY DIALOGUE POOLS =====
// Each entry: "español|english". Translate the joke, not the words.
let LANG = 'es';
const tr = s => { if (s == null) return ''; const i = s.indexOf('|'); return i < 0 ? s : (LANG === 'es' ? s.slice(0, i) : s.slice(i + 1)); };
const UI = {
  tagline: 'Un hombre. Dos batatas. Cero consecuencias.|One man. Two calves. Zero consequences.',
  newgame: 'Nueva partida|New game', cont: 'Continuar|Continue', controls: 'Controles|Controls', settings: 'Configuración|Settings',
  jukebox: 'Rocola|Jukebox', lang: 'Idioma: Español|Language: English', music: 'Música|Music', sound: 'Sonido|Sound', back: 'Volver|Back',
  touch: 'Controles táctiles|Touch controls', on: 'Sí|On', off: 'No|Off', press: 'Presiona START o toca la pantalla|Press START or tap the screen',
  paused: 'PAUSA, PANA|PAUSED, BRO', resume: 'Seguir dando plomo|Keep it going', missions: 'Misiones|Missions', weapons: 'Armas|Weapons',
  achievements: 'Logros|Achievements', stats: 'Ficha de Ricardo|Ricardo stats', quit: 'Salir al título|Quit to title',
  health: 'SALUD|HEALTH', score: 'PUNTOS|SCORE', meter: 'BATATA', combo: 'COMBO', hits: 'GOLPES|HITS', none: 'Mano limpia|Bare hands',
  enter: 'Entrar|Enter', exit: 'Salir a la calle|Exit to street', talk: 'Hablar|Talk', pick: 'Agarrar|Pick up', use: 'Usar|Use',
  district_chacao: 'CHACAO', district_miranda: 'AV. FRANCISCO DE MIRANDA', district_altamira: 'ALTAMIRA',
  noMission: 'Sin misión. Explora, pana.|No mission. Go explore.', missionNew: '¡NUEVA MISIÓN!|NEW MISSION!', missionDone: '¡MISIÓN CUMPLIDA!|MISSION COMPLETE!',
  missionFail: 'MISIÓN FALLIDA|MISSION FAILED', achUnlock: 'LOGRO|ACHIEVEMENT', newWeapon: 'ARMA NUEVA|NEW WEAPON', secret: '¡SECRETO!|SECRET!',
  map: 'MAPA DE CARACAS|MAP OF CARACAS', mapHint: 'M para cerrar|M to close', skip: 'Toca o presiona una tecla para saltar|Tap or press any key to skip',
  locked: '???', casette: 'Casete encontrado|Cassette found', unlocked: 'Desbloqueado|Unlocked', day: 'DÍA|DAY', night: 'NOCHE|NIGHT',
  loading: 'CARGANDO...|LOADING...', retry: 'Vuelve a intentarlo|Try again', coffee: 'CAFÉ|COFFEE', cassettes: 'CASETES|TAPES',
  needMeter: 'Me falta café para eso.|I need more coffee for that.', reset: 'Borrar partida|Erase save', erased: 'Partida borrada|Save erased',
  newSpecial: 'ATAQUE NUEVO|NEW MOVE',
};
const T = k => tr(UI[k] || k);

const CONTROLS_TXT = [
  'Mover: WASD / Flechas (doble toque = correr)|Move: WASD / Arrows (double tap = run)',
  'J: Puño (J J J = Cachetada Caraqueña)|J: Punch (J J J = Caraqueña Slap)',
  'K: Patada (K K = patada giratoria)|K: Kick (K K = roundhouse)',
  'Arriba+J: Mollejazo · Abajo+J: Mandarria|Up+J: Mollejazo · Down+J: Mandarria',
  'Correr+J: Pechazo · Espacio: Saltar (+K patada aérea)|Run+J: Pechazo · Space: Jump (+K jump kick)',
  'L: Batatazo · Arriba+L: Terremoto · Abajo+L: Batatazo Nacional|L: Batatazo · Up+L: Quake · Down+L: National Batatazo',
  'E: Entrar / Hablar / Agarrar · Q: Lanzar arma|E: Enter / Talk / Grab · Q: Throw weapon',
  'Shift: Correr · M: Mapa · Esc: Pausa · Mando compatible|Shift: Run · M: Map · Esc: Pause · Gamepad supported',
];

const SLOGANS = [
  'Un hombre. Dos batatas. Cero consecuencias.|One man. Two calves. Zero consequences.', 'Caracas no estaba preparada.|Caracas was not ready.',
  'Mucho pecho. Mucha batata. Poca paciencia.|Lots of chest. Lots of calf. Little patience.', 'No tiene camisa. No tiene miedo. No tiene rival.|No shirt. No fear. No rival.',
  'El Ávila es la tercera montaña más grande de Caracas.|El Ávila is the third biggest mountain in Caracas.', 'La violencia no es la respuesta. Es el botón J.|Violence is not the answer. It is the J button.',
  'Dos batatas y un gentío buscando problemas.|Two calves and a crowd looking for trouble.', 'Nunca se saltó el día de piernas.|Never skipped leg day.',
  'Hecho en Venezuela. Probado contra Venezuela.|Made in Venezuela. Tested against Venezuela.', 'El único problema de Ricardo es encontrar pantalones.|Ricardo\'s only problem is finding pants.',
];
const TIPS = [
  'Consejo: Ricardo no necesita consejos.|Tip: Ricardo does not need tips.', 'Recuerda hidratarte. Las batatas contienen aproximadamente 80% de poder.|Stay hydrated. Calves are roughly 80% power.',
  'Los enemigos pueden bloquear tus ataques. Tus batatas no están de acuerdo.|Enemies can block your attacks. Your calves disagree.', 'Si tienes problemas con un jefe, pégale otra vez.|Having trouble with a boss? Hit him again.',
  'Ninguna camisa fue utilizada durante el desarrollo de este videojuego.|No shirts were used in the making of this game.', 'Ricardo no tiene puntos débiles. Tiene puntos de vista.|Ricardo has no weak points. Only points of view.',
  'El tamaño de las batatas no afecta el rendimiento. Presuntamente.|Calf size does not affect performance. Allegedly.', 'No todos los problemas se resuelven con un Batatazo. Algunos requieren dos.|Not every problem is solved with one Batatazo. Some need two.',
  'Los casetes escondidos desbloquean canciones en la rocola.|Hidden cassettes unlock songs in the jukebox.', 'Las panaderías siempre esconden algo. Generalmente cachitos.|Bakeries always hide something. Usually cachitos.',
];
const ANNOUNCE = ['¡BATATA COMBO!|CALF COMBO!', '¡SE PRENDIÓ EL PEO!|IT\'S GOING DOWN!', '¡BRUTAL, CHAMO!|BRUTAL, BRO!', '¡MOLLEJA!|HOLY MOLLEJA!', '¡PLOMO DEL BUENO!|PREMIUM LEAD!',
  '¡QUÉ ABUSADOR!|WHAT A BULLY!', '¡ESO FUE PERSONAL!|THAT WAS PERSONAL!', '¡EL ÁVILA TEMBLÓ!|EL ÁVILA SHOOK!', '¡CHAMO, YA!|DUDE, ENOUGH!', '¡NO VALE!|NO WAY!', '¡BATATA SUPREMACY!', '¡BATATAS LEGENDARIAS!|LEGENDARY CALVES!'];

const L = {
  // Ricardo reacting to being hit (he is invincible)
  rHit: ['¿Terminaste?|You done?', 'Chamo, avísame cuando empieces.|Dude, tell me when you start.', '¿Eso fue un golpe o un saludo?|Was that a punch or a greeting?',
    'Verga, pensé que me había picado un zancudo.|Damn, thought a mosquito bit me.', '¿Tú desayunaste?|Did you even eat breakfast?', 'No vale, qué tristeza.|Man, that\'s just sad.',
    'Pégame con ganas, pues.|Come on, hit me like you mean it.', 'Tengo una batata más fuerte que tu familia entera.|One of my calves is stronger than your whole family.',
    '¿Te duele la mano?|Does your hand hurt?', 'Pana, no me hagas perder el café.|Bro, don\'t make me spill my coffee.', 'Sigue, que me estás dando un masajito.|Keep going, nice little massage.',
    '...|...', 'Eso me hizo cosquillas en la autoestima.|That tickled my self-esteem.', '¿Ese es tu mejor golpe? Qué arrechera por ti.|That\'s your best? I feel bad for you.',
    'Mi abuela pega más duro con la chancleta.|My grandma hits harder with a sandal.', 'Sigue intentando. Yo tengo todo el día.|Keep trying. I\'ve got all day.'],
  // attacker hurts himself
  ouch: ['¡AY, MI MANO!|OW, MY HAND!', '¡Este tipo es de concreto!|This guy is made of concrete!', '¡Coño, me partí un dedo!|Dammit, I broke a finger!', '¡Es como pegarle al Ávila!|It\'s like punching El Ávila!', '¡Ay mamá!|Ay, mamá!', '¿De qué estás hecho, marico?|What are you made of, man?'],
  // ricardo idle
  rIdle: ['Qué calor hace en Caracas.|It\'s hot in Caracas.', 'Me provoca un cachito.|I could go for a cachito.', 'Estas batatas no se van a ejercitar solas. Bueno, sí.|These calves won\'t train themselves. Well, they do.',
    '¿Alguien necesita que le carguen algo?|Anybody need something carried?', 'El Ávila está bonito hoy.|El Ávila looks nice today.', 'Tranquilo, Ricardo. Tranquilo.|Easy, Ricardo. Easy.',
    'A veces pienso en camisas. Luego se me pasa.|Sometimes I think about shirts. Then it passes.', 'Batata izquierda: lista. Batata derecha: lista.|Left calf: ready. Right calf: ready.'],
  rRain: ['La lluvia no moja las batatas. Las respeta.|Rain doesn\'t wet the calves. It respects them.', 'Ah, el aguacero de las 4.|Ah, the 4 o\'clock downpour.', 'Ducha gratis.|Free shower.'],
  rNight: ['Caracas de noche tiene su encanto.|Caracas at night has its charm.', 'Hora de los malandros. Y de las arepas.|Thug hour. And arepa hour.'],
  rWeapon: ['Esto servirá.|This\'ll do.', 'Perfecto para dialogar.|Perfect for a dialogue.', 'Mira lo que encontré.|Look what I found.', 'Esto es un argumento.|This is an argument.'],
  rCombo: ['Calentando.|Warming up.', 'Ya va, déjenme agarrar ritmo.|Hold on, let me find the rhythm.', 'Uno, dos, salsa.|One, two, salsa.', 'Esto es puro cardio.|This is pure cardio.'],
  rWin: ['Siguiente.|Next.', 'Ni sudé.|Didn\'t even sweat.', 'Eso fue el calentamiento.|That was the warm-up.', 'Vayan con Dios. Y con hielo.|Go with God. And with ice.'],
  // enemies
  choroTaunt: ['¡Tú no sabes con quién te estás metiendo!|You don\'t know who you\'re messing with!', '¡Dame todo, pana!|Hand it all over, bro!', '¡Tengo antecedentes!|I have a record!',
    '¡Epa, chamo! ¡Quieto ahí!|Hey, bro! Freeze!', '¡Dame el teléfono!|Gimme the phone!', '¡Esta es mi cuadra!|This is my block!', '¡Te voy a dar pa\' que tengas!|I\'m gonna give you something to remember!'],
  choroKO: ['Bueno, aparentemente yo tampoco.|Well, apparently neither do I.', 'Me equivoqué de víctima.|Wrong victim.', 'Mamá, tenías razón...|Mom, you were right...', 'Voy a estudiar. Lo juro.|I\'ll go back to school. I swear.'],
  malandroThreat: ['¡Te voy a picar en tres!|I\'m gonna cut you in three!', '¡Conozco gente en Petare!|I know people in Petare!', '¡Mi primo es primo de un pran!|My cousin\'s cousin is a big shot!',
    '¡Te voy a dejar como arepa sin relleno!|I\'ll leave you like an empty arepa!', '¡Te voy a quitar hasta las batatas!|I\'ll take even your calves!', '¡Te voy a echar al Guaire!|I\'ll throw you in the Guaire!'],
  motoPark: ['¡Coño, dejé la moto mal parada!|Damn, I parked the bike wrong!', '¡Si me ponen una multa, te la cobro!|If I get a ticket, you\'re paying!', '¡Cuidado con la moto, que no es mía!|Watch the bike, it\'s not mine!', '¡No toques el casco, que es nuevo!|Don\'t touch the helmet, it\'s new!'],
  buscaStart: ['¿Qué me estás mirando?|What are you looking at?', '¿Tú me empujaste?|Did you push me?', '¿Y tú quién te crees?|Who do you think you are?', '¡Me pisaste la sombra!|You stepped on my shadow!'],
  pavoShoes: ['¡Cuidado con mis zapatos, que son importados!|Careful, my shoes are imported!', '¡Me arrugaste la camisa!|You wrinkled my shirt!', '¡Esto es de marca, marico!|This is designer, man!', '¡Mis lentes! ¡Mis lentes de 200 verdes!|My glasses! My $200 glasses!'],
  gymbro: ['¡Esas batatas no son naturales!|Those calves aren\'t natural!', '¿Cuánta proteína te metes?|How much protein do you take?', 'Espérate que hago una serie.|Hold on, I\'m doing a set.',
    '¡Eso es puro implante!|That\'s all implants!', '¿Tú haces creatina o te la inyectas?|Do you take creatine or inject it?', 'Mi entrenador dice que eso es imposible.|My trainer says that\'s impossible.'],
  argue: [['¡Dale tú!|You go!', '¡No, dale tú!|No, YOU go!', '¡Yo tengo familia, marico!|I have a family, man!'], ['¿Tú viste esas batatas?|Did you see those calves?', 'Yo no vi nada.|I saw nothing.', 'Yo tampoco. Vámonos.|Me neither. Let\'s go.'],
    ['¡Ataquemos juntos!|Let\'s attack together!', '¡Tú primero!|You first!', 'Así no funciona "juntos".|That\'s not how "together" works.']],
  surrender: ['¡Me rindo! ¡Me rindo!|I give up! I give up!', '¡Tranquilo, hermano! ¡Paz!|Easy, brother! Peace!', 'Yo en realidad estoy aquí por equivocación. Mi Uber se fue.|I\'m actually here by mistake. My Uber left.', '¡Yo solo vine a comprar pan!|I just came for bread!'],
  flee: ['¡Ese tipo no siente dolor!|That guy feels no pain!', '¡ES INMORTAL!|HE\'S IMMORTAL!', '¡Me voy pa\' Maracay!|I\'m moving to Maracay!', '¡Corran!|Run!', '¡Esto no me lo pagan!|They don\'t pay me enough!'],
  // civilians
  civHit: ['¡Yo no tengo nada que ver con este peo!|I have nothing to do with this mess!', '¡Estoy en mi hora de almuerzo!|I\'m on my lunch break!', '¡Mi marroncito, coño!|My coffee, dammit!',
    'Yo sabía que hoy tenía que quedarme en mi casa.|I knew I should\'ve stayed home today.', 'Menos mal que tengo seguro.|Good thing I have insurance.', '¿Y este quién se cree?|Who does he think he is?',
    '¡Qué tipo tan intenso!|What an intense guy!', '¡Voy a llamar a mi abogado! Bueno, a mi primo.|I\'m calling my lawyer! Well, my cousin.', '¡Abusador!|Bully!'],
  civScared: ['¡Llama a alguien!|Somebody call someone!', '¡Tengo el carro mal estacionado!|My car is badly parked!', '¡Se prendió el peo!|It\'s going down!', '¿Alguien está grabando esto?|Is anyone recording this?', '¡Qué vaina!|What a mess!', '¡Marico, no!|Oh hell no!'],
  civSee: ['¡Marico, mira esas batatas!|Dude, look at those calves!', '¡Eso es puro pollo y genética!|That\'s pure chicken and genetics!', '¿Ese señor no tiene camisa?|Does that man not have a shirt?',
    'Este país definitivamente no es normal.|This country is definitely not normal.', 'Eso debe ser creatina.|That must be creatine.', '¡Na\'guará!|Whoa!', '¿Eso se vende por kilo?|Do they sell that by the kilo?',
    'Mija, no mires... bueno, mira.|Honey, don\'t look... okay, look.', 'Ese es el de las batatas. Mi primo me contó.|That\'s the calf guy. My cousin told me.', '¡Qué molleja de pantorrillas!|What enormous calves!',
    'Le voy a tomar una foto para la ciencia.|Taking a photo for science.', 'Yo antes era así. En mis sueños.|I used to look like that. In my dreams.'],
  civAmb: ['¿Viste el precio del dólar hoy?|Did you see the dollar today?', 'Se fue la luz otra vez en mi edificio.|Power went out in my building again.', 'Ese tráfico en la Miranda está imposible.|Traffic on Miranda is impossible.',
    'Mi comadre me debe un pago móvil.|My comadre owes me a mobile payment.', 'Hoy sí hay sistema.|The system works today.', 'Vamos por unos tequeños.|Let\'s get tequeños.', '¿Tú viste el Caracas ayer?|Did you see the Caracas game?',
    'Qué ladilla esta cola.|This line is so annoying.', 'Ese señor otra vez sin camisa.|That man without a shirt again.', '¡Epa, mi pana!|Hey, my friend!', '¡Agarra mínimo!|Take it easy!',
    'Llegué tarde por el Metro.|I was late because of the Metro.', 'Yo no pago más de un dólar por ese cachito.|I won\'t pay over a dollar for that cachito.'],
  civRecover: ['¿Qué pasó? ¿Quién ganó?|What happened? Who won?', 'Me duele hasta el apellido.|Even my last name hurts.', 'Bueno, ya me desperté.|Well, I\'m awake now.', 'Voy a poner esto en Twitter.|I\'m posting this.'],
  civRain: ['¡Se vino el palo de agua!|Here comes the downpour!', '¿Quién trajo paraguas?|Who brought an umbrella?', '¡Mi blower!|My blowout!'],
  outage1: ['¡Tranquilos, que ya viene!|Relax, it\'s coming back!'], outage2: ['Eso dijeron ayer.|That\'s what they said yesterday.'],
  // shop people
  panaderia: ['¿Te pongo dos cachitos?|Two cachitos for you?', '¡Salieron los cachitos calientes!|Hot cachitos just came out!', 'El golfeado está buenísimo hoy.|The golfeado is great today.', 'No tenemos punto. Pero tenemos fe.|Card machine\'s down. But we have faith.'],
  arepera: ['¿Reina pepiada o pelúa?|Reina pepiada or pelúa?', 'Hoy hay dominó con caraotas.|Today we have dominó with beans.', '¡Coño, Ricardo! ¡Esas sillas son prestadas!|Dammit, Ricardo! Those chairs are borrowed!', 'La Malta está fría, mi amor.|The Malta is cold, darling.'],
  mercado: ['¡La lechosa no tiene nada que ver con este peo!|The papaya has nothing to do with this!', '¡Aguacate a dos por uno!|Avocados, two for one!', '¡Lleva tu cambur, lleva!|Get your bananas!', '¡Mis tomates, coño!|My tomatoes, dammit!'],
  arturos: ['¡Yo solamente vine por un combo familiar!|I only came for a family combo!', '¿Lo quieres con papas o con más papas?|With fries or with more fries?', 'El pollo está recién salido.|Chicken is fresh out.'],
  gym: ['Disculpa, hermano. ¿Cuántas repeticiones haces de pantorrilla?|Excuse me, bro. How many calf reps do you do?', '¿Cuál es tu rutina de piernas?|What\'s your leg routine?', 'Bro, ¿me pasas tu nutricionista?|Bro, can I get your nutritionist?'],
  ropa: ['Caballero, ¿no le provoca una camisa?|Sir, wouldn\'t you like a shirt?', 'Esta talla XXXL le queda divina.|This XXXL would look divine on you.', 'Tenemos camisas en oferta. Para usted, dos.|Shirts on sale. For you, two.'],
  police: ['Caballero, ¿y su camisa?|Sir, where is your shirt?'],
  mannequin: ['*el maniquí se cae de la impresión*|*the mannequin faints*'],
};
// Context: Ricardo's deadpan answers to situational questions
const QA = [
  ['Disculpa, hermano. ¿Cuántas repeticiones haces de pantorrilla?|Excuse me, bro. How many calf reps do you do?', 'Camino.|I walk.'],
  ['Caballero, ¿y su camisa?|Sir, where is your shirt?', 'No pasó el control de calidad.|It failed quality control.'],
  ['¿Te pongo dos cachitos?|Two cachitos for you?', '¿Por batata?|Per calf?'],
  ['¿Cuál es tu rutina de piernas?|What\'s your leg routine?', 'Subir de Chacao a Altamira.|Walking uphill from Chacao to Altamira.'],
  ['¿Por qué nunca usas camisa?|Why do you never wear a shirt?', 'Me da calor en las batatas.|It makes my calves hot.'],
  ['¿Eso se vende por kilo?|Do you sell that by the kilo?', 'No están a la venta. Son patrimonio.|Not for sale. They\'re heritage.'],
  ['Chamo, ¿me puedes mover las batatas? Me tapan El Ávila.|Bro, can you move your calves? They\'re blocking El Ávila.', 'El Ávila puede esperar.|El Ávila can wait.'],
  ['¿Eso es natural?|Is that natural?', 'Más natural que el precio del dólar.|More natural than the dollar price.'],
  ['¿Me das un autógrafo?|Can I have an autograph?', 'Solo firmo con la batata.|I only sign with my calf.'],
  ['¿Usted es el de los videos?|Are you the guy from the videos?', 'Depende de lo que hayan visto.|Depends on what you saw.'],
];
const SIGNS = [
  'Gimnasio El Tronco — Piernas opcionales|El Tronco Gym — Legs optional', 'Se arreglan celulares, matrimonios no.|We fix phones, not marriages.', 'Se acepta pago móvil cuando funciona.|Mobile payment accepted when it works.',
  'Prohibido estacionar. En serio esta vez.|No parking. Seriously this time.', 'Hoy sí hay sistema.|The system works today.', 'Aquí no se fía. Ni al primo.|No credit. Not even for cousins.',
  'Batatas importadas. Ricardo no incluido.|Imported calves. Ricardo not included.', 'No tenemos punto, pero tenemos fe.|No card machine, but we have faith.',
  'Se alquila local. No incluye dólares.|Store for rent. Dollars not included.', 'Estacionamiento exclusivo. Excepto cuando está ocupado.|Exclusive parking. Except when it\'s full.',
  'Se busca personal con experiencia en esperar.|Hiring: experienced waiters. Of lines.', 'Batatas de origen desconocido.|Calves of unknown origin.',
];
