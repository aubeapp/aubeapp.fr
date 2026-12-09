#!/usr/bin/env python3
"""Accueil et confidentialité d'aubeapp.fr dans les dix langues de l'app.

    python3 -I tools/build-i18n.py        (depuis aube-site)

- index.html (français) est le modèle : le script y remplit les liens hreflang et la liste des langues, puis
  écrit <dossier>/index.html pour chaque autre langue en remplaçant les textes français.
- Les pages de confidentialité (privacy/ et <dossier>/privacy/) sont entièrement écrites par ce script.
- Les versets sont ceux de l'app, copiés de VersetDuJour/App/Resources/Verses/<langue>.lproj/Verses.json :
  aucun verset n'est traduit ici.
- Les captures assets/ecran-2-verset-<langue>.jpg viennent de VersetDuJour/aso/raw/<langue>/store-verset.png
  (sips -z 1565 720, JPEG 82).
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://aubeapp.fr/"
STORE_FR = "https://apps.apple.com/fr/app/aube-verset-du-jour/id6824431832?ct=site-accueil"
STORE = "https://apps.apple.com/app/id6824431832?ct=site-{dir}"  # sans pays : l'App Store ouvre celui du visiteur
MAIL = '<a href="mailto:contact@aubeapp.fr">contact@aubeapp.fr</a>'

# (dossier, attribut lang, nom de la langue dans sa langue, og:locale)
LANGS = [("", "fr", "Français", "fr_FR"), ("en", "en", "English", "en_US"), ("es", "es", "Español", "es_ES"),
         ("pt", "pt-BR", "Português", "pt_BR"), ("de", "de", "Deutsch", "de_DE"), ("it", "it", "Italiano", "it_IT"),
         ("ja", "ja", "日本語", "ja_JP"), ("ko", "ko", "한국어", "ko_KR"), ("zh", "zh-Hans", "中文", "zh_CN"),
         ("ru", "ru", "Русский", "ru_RU")]

# Polices de titre pour le japonais, le coréen et le chinois (Cormorant Garamond n'a pas ces écritures).
CJK_SERIF = {"ja": '"Hiragino Mincho ProN", "Yu Mincho", "Noto Serif JP"',
             "ko": '"AppleMyungjo", "Nanum Myeongjo", "Noto Serif KR"',
             "zh-Hans": '"Songti SC", "STSong", "Noto Serif SC"'}

# Versets de l'accueil : Genèse 1:3, Matthieu 11:28, Philippiens 4:13, Genèse 1:1, 1 Jean 4:8, Jean 11:35.
FR_VERSES = [("Dieu dit : Que la lumière soit ! Et la lumière fut.", "Genèse 1:3"),
             ("Venez à moi, vous tous qui êtes fatigués et chargés, et je vous donnerai du repos.", "Matthieu 11:28"),
             ("Je puis tout par celui qui me fortifie.", "Philippiens 4:13"),
             ("Au commencement, Dieu créa les cieux et la terre.", "Genèse 1:1"),
             ("Celui qui n’aime pas n’a pas connu Dieu, car Dieu est amour.", "1 Jean 4:8"),
             ("Jésus pleura.", "Jean 11:35")]
VERSES = {
 "en": [("God said, “Let there be light,” and there was light.", "Genesis 1:3"),
        ("Come to me, all you who labor and are heavily burdened, and I will give you rest.", "Matthew 11:28"),
        ("I can do all things through Christ who strengthens me.", "Philippians 4:13"),
        ("In the beginning, God created the heavens and the earth.", "Genesis 1:1"),
        ("He who doesn’t love doesn’t know God, for God is love.", "1 John 4:8"),
        ("Jesus wept.", "John 11:35")],
 "es": [("Dios dijo: «Hágase la luz», y la luz se hizo.", "Génesis 1:3"),
        ("Venid a mí todos los que estáis fatigados y agobiados, y yo os haré descansar.", "Mateo 11:28"),
        ("Todo lo puedo en Cristo que me fortalece.", "Filipenses 4:13"),
        ("En el principio, Dios creó los cielos y la tierra.", "Génesis 1:1"),
        ("El que no ama no conoce a Dios, porque Dios es amor.", "1 Juan 4:8"),
        ("Jesús lloró.", "Juan 11:35")],
 "pt-BR": [("Disse Deus: “Haja luz”, e houve luz.", "Gênesis 1:3"),
           ("Venham a mim, todos vocês que estão cansados e sobrecarregados, e eu lhes darei descanso.", "Mateus 11:28"),
           ("Posso todas as coisas por meio de Cristo que me fortalece.", "Filipenses 4:13"),
           ("No princípio, Deus criou os céus e a terra.", "Gênesis 1:1"),
           ("Aquele que não ama não conhece a Deus, porque Deus é amor.", "1 João 4:8"),
           ("Jesus chorou.", "João 11:35")],
 "de": [("Und Gott sprach: Es werde Licht! und es ward Licht.", "Genesis 1,3"),
        ("Kommet her zu mir alle, die ihr mühselig und beladen seid; ich will euch erquicken.", "Matthäus 11,28"),
        ("Ich vermag alles durch den, der mich mächtig macht, Christus.", "Philipper 4,13"),
        ("Am Anfang schuf Gott Himmel und Erde.", "Genesis 1,1"),
        ("Wer nicht liebhat, der kennt Gott nicht; denn Gott ist Liebe.", "1. Johannes 4,8"),
        ("Und Jesus gingen die Augen über.", "Johannes 11,35")],
 "it": [("“Sia la luce!” E la luce fu.", "Genesi 1,3"),
        ("Venite a me, voi tutti che siete travagliati ed aggravati, e io vi darò riposo.", "Matteo 11,28"),
        ("Io posso ogni cosa in Colui che mi fortifica.", "Filippesi 4,13"),
        ("Nel principio Iddio creò i cieli e la terra.", "Genesi 1,1"),
        ("Chi non ama non ha conosciuto Iddio; perché Dio è amore.", "1 Giovanni 4,8"),
        ("Gesù pianse.", "Giovanni 11,35")],
 "ja": [("神は言われた。「光があれ。」すると、光があった。", "創世記1:3"),
        ("疲れ果て、重荷を負っている人はみな、私のもとに来なさい。私があなたがたを休ませよう。", "マタイによる福音書11:28"),
        ("私を強くしてくださるキリストによって、私はどんなことでもできます。", "フィリピの信徒への手紙4:13"),
        ("初めに、神は天と地を創造された。", "創世記1:1"),
        ("愛さない人は神を知りません。神は愛だからです。", "ヨハネの手紙一4:8"),
        ("イエスは涙を流された。", "ヨハネによる福音書11:35")],
 "ko": [("하나님이 가라사대 빛이 있으라 하시매 빛이 있었고", "창세기 1:3"),
        ("수고하고 무거운 짐진 자들아 다 내게로 오라 내가 너희를 쉬게 하리라", "마태복음 11:28"),
        ("내게 능력 주시는 자 안에서 내가 모든 것을 할 수 있느니라", "빌립보서 4:13"),
        ("태초에 하나님이 천지를 창조하시니라", "창세기 1:1"),
        ("사랑하지 아니하는 자는 하나님을 알지 못하나니 이는 하나님은 사랑이심이라", "요한일서 4:8"),
        ("예수께서 눈물을 흘리시더라", "요한복음 11:35")],
 "zh-Hans": [("神说：「要有光」，就有了光。", "创世记1:3"),
             ("凡劳苦担重担的人可以到我这里来，我就使你们得安息。", "马太福音11:28"),
             ("我靠着那加给我力量的，凡事都能做。", "腓立比书4:13"),
             ("起初，神创造天地。", "创世记1:1"),
             ("没有爱心的，就不认识神，因为神就是爱。", "约翰一书4:8"),
             ("耶稣哭了。", "约翰福音11:35")],
 "ru": [("И сказал Бог: да будет свет. И стал свет.", "Бытие 1:3"),
        ("Придите ко Мне все труждающиеся и обремененные, и Я успокою вас;", "От Матфея 11:28"),
        ("Все могу в укрепляющем меня Иисусе Христе.", "Филиппийцам 4:13"),
        ("В начале сотворил Бог небо и землю.", "Бытие 1:1"),
        ("Кто не любит, тот не познал Бога, потому что Бог есть любовь.", "1 Иоанна 4:8"),
        ("Иисус прослезился.", "От Иоанна 11:35")],
}

# Textes de l'accueil. Les clés suivent l'ordre de la page.
HOME = {
 "en": dict(
  title="Aube: Daily Bible Verse, one verse every morning | Free iPhone app",
  desc="Aube, the free iPhone app for a daily Bible verse: every morning, at the time you choose, one verse from the World English Bible to begin the day with the Word of God. No account, no ads.",
  og_title="Aube: Daily Bible Verse", og_desc="One Bible verse every morning. Free, no account, no ads.",
  nav="Navigation", brand="Aube, back to top", tagline="One verse, every morning.",
  hint="Scroll down, the day is breaking", clock="6:00",
  h_morning="Before the rest of the day, a verse is waiting for you.",
  lede_morning="Aube sends you a single verse a day, early in the morning. You open it, you read it, and the day begins.",
  alt="The Aube screen: today’s date, the verse in large type, and buttons to share it or save it.",
  h_year="A year of mornings.",
  lede_year="365 verses, one a day. Nothing to choose, nothing to catch up on: just today’s.",
  today="Today is <b>{date}</b>.",
  h_keep="Keep the ones that speak to you. Give them to someone.",
  lede_keep="One tap to save a verse to your favorites. Another to send it as an image, ready to share.",
  favs="My Favorites", h_plain="Nothing but the verse.",
  plain=[("No account", "Open the app and it works. No sign-up, no password."),
         ("No data collected", "Aube never connects to the Internet. Your favorites stay on your iPhone."),
         ("Free", "No ads and no in-app purchases.")],
  h_tomorrow="See you tomorrow morning.", lede_tomorrow="Aube is on iPhone, for free.",
  store="Download on the App Store", privacy="Privacy", langs="Languages"),
 "es": dict(
  title="Aube: Versículo del día, un versículo de la Biblia cada mañana | App gratis para iPhone",
  desc="Aube, la app gratuita para iPhone del versículo del día: cada mañana, a la hora que elijas, un versículo de la Biblia para empezar el día con la Palabra de Dios. Sin cuenta, sin anuncios.",
  og_title="Aube: Versículo del día", og_desc="Un versículo de la Biblia cada mañana. Gratis, sin cuenta, sin anuncios.",
  nav="Navegación", brand="Aube, volver arriba", tagline="Un versículo, cada mañana.",
  hint="Desliza hacia abajo, amanece", clock="6:00",
  h_morning="Antes que el resto del día, un versículo te espera.",
  lede_morning="Aube te envía un solo versículo al día, temprano por la mañana. Lo abres, lo lees y el día empieza.",
  alt="La pantalla de Aube: la fecha de hoy, el versículo en letra grande y los botones para compartirlo o guardarlo.",
  h_year="Un año de mañanas.",
  lede_year="365 versículos, uno al día. Nada que elegir, nada que recuperar: solo el de hoy.",
  today="Hoy es <b>{date}</b>.",
  h_keep="Guarda los que te hablan. Regálalos a alguien.",
  lede_keep="Un toque para guardar un versículo en tus favoritos. Otro para enviarlo como una imagen lista para compartir.",
  favs="Mis favoritos", h_plain="Nada más que el versículo.",
  plain=[("Sin cuenta", "Abres la app y funciona. Sin registro, sin contraseña."),
         ("Ningún dato recopilado", "Aube nunca se conecta a Internet. Tus favoritos se quedan en tu iPhone."),
         ("Gratis", "Sin anuncios y sin compras dentro de la app.")],
  h_tomorrow="Hasta mañana.", lede_tomorrow="Aube está en iPhone, gratis.",
  store="Descargar en el App Store", privacy="Privacidad", langs="Idiomas"),
 "pt-BR": dict(
  title="Aube: Versículo do Dia, um versículo da Bíblia toda manhã | App grátis para iPhone",
  desc="Aube, o app gratuito de versículo do dia para iPhone: toda manhã, no horário que você escolher, um versículo da Bíblia para começar o dia com a Palavra de Deus. Sem conta, sem anúncios.",
  og_title="Aube: Versículo do Dia", og_desc="Um versículo da Bíblia toda manhã. Grátis, sem conta, sem anúncios.",
  nav="Navegação", brand="Aube, voltar ao topo", tagline="Um versículo, toda manhã.",
  hint="Role a página, o dia está nascendo", clock="6:00",
  h_morning="Antes do resto do dia, um versículo espera por você.",
  lede_morning="O Aube envia um único versículo por dia, cedo de manhã. Você abre, lê, e o dia começa.",
  alt="A tela do Aube: a data de hoje, o versículo em letras grandes e os botões para compartilhá-lo ou salvá-lo.",
  h_year="Um ano de manhãs.",
  lede_year="365 versículos, um por dia. Nada para escolher, nada para pôr em dia: só o de hoje.",
  today="Hoje é <b>{date}</b>.",
  h_keep="Guarde os que falam com você. Ofereça-os a alguém.",
  lede_keep="Um toque para salvar um versículo nos favoritos. Outro para enviá-lo como uma imagem pronta para compartilhar.",
  favs="Meus favoritos", h_plain="Nada além do versículo.",
  plain=[("Sem conta", "Você abre o app e ele funciona. Sem cadastro, sem senha."),
         ("Nenhum dado coletado", "O Aube nunca se conecta à internet. Seus favoritos ficam no seu iPhone."),
         ("Grátis", "Sem anúncios e sem compras dentro do app.")],
  h_tomorrow="Até amanhã de manhã.", lede_tomorrow="O Aube está no iPhone, de graça.",
  store="Baixar na App Store", privacy="Privacidade", langs="Idiomas"),
 "de": dict(
  title="Aube: Bibelvers des Tages, jeden Morgen ein Vers aus der Bibel | Kostenlose iPhone-App",
  desc="Aube, die kostenlose iPhone-App für den Bibelvers des Tages: jeden Morgen zur Uhrzeit deiner Wahl ein Vers aus der Lutherbibel 1912, um den Tag mit Gottes Wort zu beginnen. Ohne Konto, ohne Werbung.",
  og_title="Aube: Bibelvers des Tages", og_desc="Jeden Morgen ein Vers aus der Bibel. Kostenlos, ohne Konto, ohne Werbung.",
  nav="Navigation", brand="Aube, nach oben", tagline="Ein Vers, jeden Morgen.",
  hint="Scroll weiter, der Tag bricht an", clock="6:00",
  h_morning="Noch vor allem anderen wartet ein Vers auf dich.",
  lede_morning="Aube schickt dir einen einzigen Vers am Tag, früh am Morgen. Du öffnest ihn, du liest ihn, und der Tag beginnt.",
  alt="Der Bildschirm von Aube: das heutige Datum, der Vers in großer Schrift und die Tasten zum Teilen und Merken.",
  h_year="Ein Jahr voller Morgen.",
  lede_year="365 Verse, einer pro Tag. Nichts auszuwählen, nichts nachzuholen: nur der von heute.",
  today="Heute ist <b>{date}</b>.",
  h_keep="Behalte die, die dich ansprechen. Schenk sie jemandem.",
  lede_keep="Ein Tippen, und der Vers ist in deinen Favoriten. Noch eins, und du verschickst ihn als fertiges Bild.",
  favs="Meine Favoriten", h_plain="Nichts als der Vers.",
  plain=[("Kein Konto", "App öffnen, fertig. Keine Anmeldung, kein Passwort."),
         ("Keine Datenerfassung", "Aube verbindet sich nie mit dem Internet. Deine Favoriten bleiben auf deinem iPhone."),
         ("Kostenlos", "Ohne Werbung und ohne In-App-Käufe.")],
  h_tomorrow="Bis morgen früh.", lede_tomorrow="Aube gibt es kostenlos für das iPhone.",
  store="Laden im App Store", privacy="Datenschutz", langs="Sprachen"),
 "it": dict(
  title="Aube: Versetto del giorno, un versetto della Bibbia ogni mattina | App gratuita per iPhone",
  desc="Aube, l’app gratuita per iPhone del versetto del giorno: ogni mattina, all’ora che scegli, un versetto della Bibbia per iniziare la giornata con la Parola di Dio. Senza account, senza pubblicità.",
  og_title="Aube: Versetto del giorno", og_desc="Un versetto della Bibbia ogni mattina. Gratis, senza account, senza pubblicità.",
  nav="Navigazione", brand="Aube, torna su", tagline="Un versetto, ogni mattina.",
  hint="Scorri, sta sorgendo il giorno", clock="6:00",
  h_morning="Prima del resto della giornata, un versetto ti aspetta.",
  lede_morning="Aube ti manda un solo versetto al giorno, di buon mattino. Lo apri, lo leggi, e la giornata comincia.",
  alt="La schermata di Aube: la data di oggi, il versetto a caratteri grandi e i pulsanti per condividerlo o salvarlo.",
  h_year="Un anno di mattine.",
  lede_year="365 versetti, uno al giorno. Niente da scegliere, niente da recuperare: solo quello di oggi.",
  today="Oggi è <b>{date}</b>.",
  h_keep="Conserva quelli che ti parlano. Regalali a qualcuno.",
  lede_keep="Un tocco per salvare un versetto tra i preferiti. Un altro per inviarlo come immagine pronta da condividere.",
  favs="I miei preferiti", h_plain="Nient’altro che il versetto.",
  plain=[("Nessun account", "Apri l’app e funziona. Nessuna registrazione, nessuna password."),
         ("Nessun dato raccolto", "Aube non si connette mai a Internet. I tuoi preferiti restano sul tuo iPhone."),
         ("Gratuita", "Senza pubblicità e senza acquisti in-app.")],
  h_tomorrow="A domani mattina.", lede_tomorrow="Aube è su iPhone, gratis.",
  store="Scarica su App Store", privacy="Privacy", langs="Lingue"),
 "ja": dict(
  title="Aube - 今日の聖句｜毎朝ひとつ、聖書のことば｜無料iPhoneアプリ",
  desc="Aubeは、毎朝あなたが選んだ時間に聖書の一節を届ける無料のiPhoneアプリです。神のみことばで一日を始めましょう。アカウント不要、広告なし。",
  og_title="Aube - 今日の聖句", og_desc="毎朝ひとつ、聖書のことば。無料、アカウント不要、広告なし。",
  nav="ナビゲーション", brand="Aube、ページの先頭へ", tagline="毎朝、ひとつの聖句。",
  hint="スクロールすると、夜が明けます", clock="6:00",
  h_morning="一日が動き出す前に、聖句があなたを待っています。",
  lede_morning="Aubeが届けるのは、一日にひとつの聖句だけ。朝早く開いて、読んで、一日が始まります。",
  alt="Aubeの画面：今日の日付、大きな文字の聖句、そして共有と保存のボタン。",
  h_year="一年分の朝。",
  lede_year="365の聖句を、一日にひとつ。選ぶ必要も、追いつく必要もありません。今日の一節だけです。",
  today="今日は<b>{date}</b>です。",
  h_keep="心に響いた聖句は保存して、大切な人に贈りましょう。",
  lede_keep="ワンタップでお気に入りに保存。もうワンタップで、すぐに送れる画像として共有できます。",
  favs="お気に入り", h_plain="聖句のほかには、何もありません。",
  plain=[("アカウント不要", "アプリを開けば、すぐに使えます。登録もパスワードも要りません。"),
         ("データ収集なし", "Aubeはインターネットに接続しません。お気に入りはあなたのiPhoneの中だけに残ります。"),
         ("無料", "広告もアプリ内課金もありません。")],
  h_tomorrow="また明日の朝に。", lede_tomorrow="AubeはiPhoneで無料でご利用いただけます。",
  store="App Storeからダウンロード", privacy="プライバシー", langs="言語"),
 "ko": dict(
  title="Aube - 오늘의 말씀 | 매일 아침 성경 한 구절 | 무료 iPhone 앱",
  desc="Aube는 매일 아침 원하는 시간에 성경 한 구절을 보내 주는 무료 iPhone 앱입니다. 하나님의 말씀으로 하루를 시작하세요. 계정도 광고도 없습니다.",
  og_title="Aube - 오늘의 말씀", og_desc="매일 아침 성경 한 구절. 무료, 계정 없음, 광고 없음.",
  nav="탐색", brand="Aube, 맨 위로", tagline="매일 아침, 말씀 한 구절.",
  hint="스크롤하면 날이 밝아요", clock="6:00",
  h_morning="하루가 시작되기 전, 말씀 한 구절이 기다리고 있어요.",
  lede_morning="Aube는 하루에 단 한 구절을 이른 아침에 보내 드려요. 열어서 읽으면, 하루가 시작됩니다.",
  alt="Aube 화면: 오늘 날짜, 큰 글씨의 말씀, 그리고 공유와 저장 버튼.",
  h_year="일 년의 아침.",
  lede_year="365개의 말씀, 하루에 하나. 고를 것도, 밀린 것도 없어요. 오늘의 말씀만 있습니다.",
  today="오늘은 <b>{date}</b>입니다.",
  h_keep="마음에 닿은 말씀은 간직하고, 누군가에게 선물하세요.",
  lede_keep="한 번 누르면 즐겨찾기에 저장되고, 한 번 더 누르면 바로 보낼 수 있는 이미지로 공유돼요.",
  favs="즐겨찾기", h_plain="말씀 외에는 아무것도 없어요.",
  plain=[("계정 없음", "앱을 열면 바로 사용할 수 있어요. 가입도 비밀번호도 필요 없습니다."),
         ("데이터 수집 없음", "Aube는 인터넷에 연결하지 않아요. 즐겨찾기는 내 iPhone에만 남습니다."),
         ("무료", "광고도 앱 내 구입도 없습니다.")],
  h_tomorrow="내일 아침에 만나요.", lede_tomorrow="Aube는 iPhone에서 무료로 만나실 수 있어요.",
  store="App Store에서 다운로드", privacy="개인정보 처리방침", langs="언어"),
 "zh-Hans": dict(
  title="Aube - 每日经文｜每天清晨一节圣经｜免费 iPhone 应用",
  desc="Aube 是一款免费的 iPhone 应用：每天清晨，在你选择的时间，送上一节圣经经文（和合本），让你以神的话语开始新的一天。无需账户，没有广告。",
  og_title="Aube - 每日经文", og_desc="每天清晨一节圣经经文。免费，无需账户，没有广告。",
  nav="导航", brand="Aube，返回顶部", tagline="每天清晨，一节经文。",
  hint="向下滚动，天就亮了", clock="6:00",
  h_morning="在一天开始之前，一节经文正等着你。",
  lede_morning="Aube 每天只给你一节经文，在清晨送达。打开，读一读，新的一天就开始了。",
  alt="Aube 的界面：今天的日期、大字显示的经文，以及分享和收藏按钮。",
  h_year="一年的清晨。",
  lede_year="365 节经文，每天一节。无需挑选，也不必补读：只有今天的这一节。",
  today="今天是<b>{date}</b>。",
  h_keep="收藏打动你的经文，也把它送给别人。",
  lede_keep="轻点一下，经文就存进收藏；再点一下，就能以一张现成的图片分享出去。",
  favs="我的收藏", h_plain="除了经文，别无他物。",
  plain=[("无需账户", "打开应用就能使用。无需注册，无需密码。"),
         ("不收集任何数据", "Aube 从不连接互联网。你的收藏只保存在你的 iPhone 上。"),
         ("免费", "没有广告，也没有应用内购买。")],
  h_tomorrow="明天早上见。", lede_tomorrow="Aube 现已登陆 iPhone，免费使用。",
  store="在 App Store 下载", privacy="隐私政策", langs="语言"),
 "ru": dict(
  title="Aube: Библия, стих дня — стих из Библии каждое утро | Бесплатное приложение для iPhone",
  desc="Aube — бесплатное приложение для iPhone: каждое утро, в выбранное вами время, стих из Библии (Синодальный перевод), чтобы начать день со Слова Божьего. Без аккаунта, без рекламы.",
  og_title="Aube: Библия, стих дня", og_desc="Стих из Библии каждое утро. Бесплатно, без аккаунта, без рекламы.",
  nav="Навигация", brand="Aube, наверх", tagline="Один стих каждое утро.",
  hint="Прокрутите вниз — наступает рассвет", clock="6:00",
  h_morning="Прежде всех дел дня вас ждёт стих.",
  lede_morning="Aube присылает всего один стих в день, рано утром. Вы открываете его, читаете — и день начинается.",
  alt="Экран Aube: сегодняшняя дата, стих крупным шрифтом и кнопки, чтобы поделиться им или сохранить его.",
  h_year="Год рассветов.",
  lede_year="365 стихов, по одному в день. Ничего не нужно выбирать и наверстывать: только сегодняшний.",
  today="Сегодня <b>{date}</b>.",
  h_keep="Сохраняйте стихи, которые говорят с вами. Дарите их близким.",
  lede_keep="Одно касание — и стих в избранном. Ещё одно — и вы отправляете его готовой картинкой.",
  favs="Избранное", h_plain="Ничего, кроме стиха.",
  plain=[("Без аккаунта", "Откройте приложение — и оно работает. Без регистрации и паролей."),
         ("Никаких данных", "Aube никогда не подключается к интернету. Избранное остаётся на вашем iPhone."),
         ("Бесплатно", "Без рекламы и встроенных покупок.")],
  h_tomorrow="До завтрашнего утра.", lede_tomorrow="Aube для iPhone — бесплатно.",
  store="Загрузите в App Store", privacy="Конфиденциальность", langs="Языки"),
}

# Les textes français que l'accueil remplace (tels qu'ils sont dans index.html).
FR_HOME = dict(
  nav='aria-label="Navigation"', brand='aria-label="Aube, haut de page"', tagline="<p>Un verset, chaque matin.</p>",
  hint="Faites défiler, le jour se lève", clock=">6 h 00<",
  h_morning="Avant le reste de la journée, un verset vous attend.",
  lede_morning="Aube vous envoie un seul verset par jour, tôt le matin. Vous l’ouvrez, vous le lisez, et la journée commence.",
  alt="L’écran d’Aube : la date du jour, le verset en grands caractères, puis les boutons Partager, Garder et Mes favoris.",
  h_year="Un an de matins.",
  lede_year="365 versets, un par jour. Rien à choisir, rien à rattraper : seulement celui d’aujourd’hui.",
  today="Aujourd’hui, <b>{date}</b>.",
  h_keep="Gardez ceux qui vous parlent. Offrez-les à quelqu’un.",
  lede_keep="Un geste pour ranger un verset dans vos favoris. Un autre pour l’envoyer, sous la forme d’une image prête à partager.",
  favs="<h3>Mes favoris</h3>", h_plain="Rien d’autre que le verset.",
  plain=[("Pas de compte", "Vous ouvrez l’app, elle fonctionne. Aucune inscription, aucun mot de passe."),
         ("Aucune donnée collectée", "Aube ne se connecte jamais à Internet. Vos favoris restent sur votre iPhone."),
         ("Gratuite", "Sans publicité et sans achat intégré.")],
  h_tomorrow="À demain matin.", lede_tomorrow="Aube est sur iPhone, gratuitement.",
  store="Télécharger dans l’App Store", privacy='<a href="privacy/">Confidentialité</a>', langs="Langues")

# Confidentialité, dans les dix langues.
PRIVACY = {
 "fr": dict(
  title="Aube · Confidentialité", meta="Politique de confidentialité · mise à jour le 26 novembre 2026",
  summary="Aube ne collecte aucune donnée. L’application fonctionne entièrement sur votre téléphone, iPhone ou Android : elle n’a pas de compte, pas de publicité, pas d’outil de mesure, et elle n’envoie rien sur Internet.",
  h_keep="Ce que l’application garde sur votre téléphone",
  keep=[("Vos favoris.", "Les versets que vous gardez."),
        ("Vos réglages.", "L’heure de votre verset du matin, et quelques repères : si l’écran de bienvenue vous a déjà été présenté, si l’application vous a déjà demandé une note."),
        ("Le calendrier de l’Avent.", "Les jours que vous avez déjà ouverts.")],
  device="Ces informations ne quittent pas votre appareil et l’éditeur d’Aube n’y a pas accès. Elles sont effacées quand vous supprimez l’application. Si vous sauvegardez votre téléphone (avec iCloud ou sur un ordinateur pour l’iPhone, avec la sauvegarde Google pour Android), elles peuvent faire partie de votre sauvegarde, qui est gérée par Apple ou Google et par vous.",
  h_widget="Widget", widget="Le widget d’Aube affiche le verset du jour à partir des données de l’application, sur votre téléphone. Il n’envoie rien.",
  h_notif="Notifications", notif="Si vous les autorisez, Aube vous envoie le verset du jour à l’heure que vous choisissez (6 h 00 par défaut) ; pendant le temps de l’Avent, la notification annonce aussi la case du jour. Ces notifications sont préparées par l’application sur votre téléphone : aucun serveur n’intervient. Vous pouvez les désactiver à tout moment dans les réglages de votre téléphone.",
  h_share="Partage", share="Quand vous touchez « Partager », Aube prépare une image du verset et ouvre le menu de partage de votre téléphone. C’est vous qui choisissez où l’envoyer ; l’application elle-même n’envoie rien.",
  h_kids="Enfants", kids="Aube ne collecte de données auprès de personne, quel que soit l’âge.",
  h_changes="Modifications", changes="Si cette politique change, la nouvelle version sera publiée sur cette page avec sa date.",
  h_contact="Contact", contact="Pour toute question, écrivez à {mail}.", back="Retour à l’accueil"),
 "en": dict(
  title="Aube · Privacy", meta="Privacy policy · updated November 26, 2026",
  summary="Aube collects no data. The app works entirely on your phone, iPhone or Android: there is no account, no advertising, no analytics, and it sends nothing over the Internet.",
  h_keep="What the app keeps on your phone",
  keep=[("Your favorites.", "The verses you save."),
        ("Your settings.", "The time of your morning verse, and a few markers: whether the welcome screen has been shown and whether the app has already asked you for a rating."),
        ("The Advent Calendar.", "The days you have already opened.")],
  device="This information never leaves your device and the publisher of Aube has no access to it. It is deleted when you delete the app. If you back up your phone (with iCloud or on a computer for iPhone, with Google backup for Android), it may be part of your backup, which is managed by Apple or Google and by you.",
  h_widget="Widget", widget="The Aube widget shows the verse of the day using the app’s data, on your phone. It sends nothing.",
  h_notif="Notifications", notif="If you allow them, Aube sends you the verse of the day at the time you choose (6:00 a.m. by default); during Advent, the notification also announces that day’s card. These notifications are prepared by the app on your phone: no server is involved. You can turn them off at any time in your phone’s settings.",
  h_share="Sharing", share="When you tap “Share”, Aube prepares an image of the verse and opens your phone’s share menu. You choose where it goes; the app itself sends nothing.",
  h_kids="Children", kids="Aube collects no data from anyone, regardless of age.",
  h_changes="Changes", changes="If this policy changes, the new version will be published on this page with its date.",
  h_contact="Contact", contact="For any question, write to {mail}.", back="Back to home"),
 "es": dict(
  title="Aube · Privacidad", meta="Política de privacidad · actualizada el 26 de noviembre de 2026",
  summary="Aube no recopila ningún dato. La app funciona por completo en tu teléfono, iPhone o Android: no tiene cuenta, ni publicidad, ni herramientas de medición, y no envía nada por Internet.",
  h_keep="Lo que la app guarda en tu teléfono",
  keep=[("Tus favoritos.", "Los versículos que guardas."),
        ("Tus ajustes.", "La hora de tu versículo de la mañana y algunas marcas: si ya se mostró la pantalla de bienvenida y si la app ya te pidió una valoración."),
        ("El Calendario de Adviento.", "Los días que ya has abierto.")],
  device="Esta información no sale de tu dispositivo y el editor de Aube no tiene acceso a ella. Se borra cuando eliminas la app. Si haces copias de seguridad de tu teléfono (con iCloud o en un ordenador en el iPhone, con la copia de seguridad de Google en Android), puede formar parte de esa copia, que gestionan Apple o Google y tú.",
  h_widget="Widget", widget="El widget de Aube muestra el versículo del día a partir de los datos de la app, en tu teléfono. No envía nada.",
  h_notif="Notificaciones", notif="Si las permites, Aube te envía el versículo del día a la hora que elijas (6:00 por defecto); durante el Adviento, la notificación también anuncia la tarjeta del día. Estas notificaciones las prepara la app en tu teléfono: no interviene ningún servidor. Puedes desactivarlas en cualquier momento en los ajustes de tu teléfono.",
  h_share="Compartir", share="Cuando tocas «Compartir», Aube prepara una imagen del versículo y abre el menú para compartir de tu teléfono. Tú eliges adónde enviarla; la app en sí no envía nada.",
  h_kids="Niños", kids="Aube no recopila datos de nadie, sea cual sea su edad.",
  h_changes="Cambios", changes="Si esta política cambia, la nueva versión se publicará en esta página con su fecha.",
  h_contact="Contacto", contact="Para cualquier pregunta, escribe a {mail}.", back="Volver al inicio"),
 "pt-BR": dict(
  title="Aube · Privacidade", meta="Política de privacidade · atualizada em 26 de novembro de 2026",
  summary="O Aube não coleta nenhum dado. O app funciona inteiramente no seu celular, iPhone ou Android: não tem conta, nem publicidade, nem ferramentas de medição, e não envia nada pela internet.",
  h_keep="O que o app guarda no seu celular",
  keep=[("Seus favoritos.", "Os versículos que você salva."),
        ("Suas configurações.", "O horário do seu versículo da manhã e algumas marcações: se a tela de boas-vindas já foi exibida e se o app já pediu sua avaliação."),
        ("O Calendário do Advento.", "Os dias que você já abriu.")],
  device="Essas informações não saem do seu aparelho e o editor do Aube não tem acesso a elas. Elas são apagadas quando você exclui o app. Se você faz backup do celular (no iCloud ou em um computador no iPhone, com o backup do Google no Android), elas podem fazer parte desse backup, que é gerenciado pela Apple ou pelo Google e por você.",
  h_widget="Widget", widget="O widget do Aube mostra o versículo do dia a partir dos dados do app, no seu celular. Ele não envia nada.",
  h_notif="Notificações", notif="Se você permitir, o Aube envia o versículo do dia no horário que você escolher (6:00 por padrão); durante o Advento, a notificação também anuncia o cartão do dia. Essas notificações são preparadas pelo app no seu celular: nenhum servidor participa. Você pode desativá-las a qualquer momento nas configurações do celular.",
  h_share="Compartilhamento", share="Quando você toca em “Compartilhar”, o Aube prepara uma imagem do versículo e abre o menu de compartilhamento do celular. Você escolhe para onde enviar; o próprio app não envia nada.",
  h_kids="Crianças", kids="O Aube não coleta dados de ninguém, seja qual for a idade.",
  h_changes="Alterações", changes="Se esta política mudar, a nova versão será publicada nesta página com a data.",
  h_contact="Contato", contact="Para qualquer dúvida, escreva para {mail}.", back="Voltar ao início"),
 "de": dict(
  title="Aube · Datenschutz", meta="Datenschutzerklärung · aktualisiert am 26. November 2026",
  summary="Aube erhebt keinerlei Daten. Die App läuft vollständig auf deinem Handy, iPhone oder Android: kein Konto, keine Werbung, keine Analysewerkzeuge, und sie sendet nichts ins Internet.",
  h_keep="Was die App auf deinem Handy speichert",
  keep=[("Deine Favoriten.", "Die Verse, die du dir merkst."),
        ("Deine Einstellungen.", "Die Uhrzeit deines Morgenverses und ein paar Merker: ob der Willkommensbildschirm schon gezeigt wurde und ob die App dich schon um eine Bewertung gebeten hat."),
        ("Der Adventskalender.", "Die Tage, die du schon geöffnet hast.")],
  device="Diese Informationen verlassen dein Gerät nicht, und der Herausgeber von Aube hat keinen Zugriff darauf. Sie werden gelöscht, wenn du die App löschst. Wenn du dein Handy sicherst (mit iCloud oder auf einem Computer beim iPhone, mit der Google-Sicherung bei Android), können sie Teil dieser Sicherung sein, die von Apple oder Google und dir verwaltet wird.",
  h_widget="Widget", widget="Das Aube-Widget zeigt den Vers des Tages anhand der Daten der App auf deinem Handy an. Es sendet nichts.",
  h_notif="Mitteilungen", notif="Wenn du sie erlaubst, schickt dir Aube den Vers des Tages zur Uhrzeit deiner Wahl (standardmäßig 6:00 Uhr); im Advent kündigt die Mitteilung auch das Türchen des Tages an. Diese Mitteilungen werden von der App auf deinem Handy vorbereitet: Kein Server ist beteiligt. Du kannst sie jederzeit in den Einstellungen deines Handys ausschalten.",
  h_share="Teilen", share="Wenn du auf „Teilen“ tippst, erstellt Aube ein Bild des Verses und öffnet das Teilen-Menü deines Handys. Du entscheidest, wohin es geht; die App selbst sendet nichts.",
  h_kids="Kinder", kids="Aube erhebt von niemandem Daten, unabhängig vom Alter.",
  h_changes="Änderungen", changes="Wenn sich diese Erklärung ändert, wird die neue Fassung mit Datum auf dieser Seite veröffentlicht.",
  h_contact="Kontakt", contact="Bei Fragen schreib an {mail}.", back="Zurück zur Startseite"),
 "it": dict(
  title="Aube · Privacy", meta="Informativa sulla privacy · aggiornata il 26 novembre 2026",
  summary="Aube non raccoglie alcun dato. L’app funziona interamente sul tuo telefono, iPhone o Android: niente account, niente pubblicità, nessuno strumento di analisi, e non invia nulla su Internet.",
  h_keep="Cosa conserva l’app sul tuo telefono",
  keep=[("I tuoi preferiti.", "I versetti che salvi."),
        ("Le tue impostazioni.", "L’ora del tuo versetto del mattino e alcuni riferimenti: se la schermata di benvenuto è già stata mostrata e se l’app ti ha già chiesto una valutazione."),
        ("Il Calendario dell’Avvento.", "I giorni che hai già aperto.")],
  device="Queste informazioni non lasciano il tuo dispositivo e l’editore di Aube non vi ha accesso. Vengono cancellate quando elimini l’app. Se fai il backup del telefono (su iCloud o su un computer per iPhone, con il backup di Google per Android), possono far parte di quel backup, gestito da Apple o Google e da te.",
  h_widget="Widget", widget="Il widget di Aube mostra il versetto del giorno usando i dati dell’app, sul tuo telefono. Non invia nulla.",
  h_notif="Notifiche", notif="Se le autorizzi, Aube ti invia il versetto del giorno all’ora che scegli (alle 6:00 per impostazione predefinita); durante l’Avvento, la notifica annuncia anche la casella del giorno. Queste notifiche sono preparate dall’app sul tuo telefono: non interviene alcun server. Puoi disattivarle in qualsiasi momento nelle impostazioni del telefono.",
  h_share="Condivisione", share="Quando tocchi «Condividi», Aube prepara un’immagine del versetto e apre il menu di condivisione del telefono. Sei tu a scegliere dove inviarla; l’app di per sé non invia nulla.",
  h_kids="Bambini", kids="Aube non raccoglie dati da nessuno, di qualsiasi età.",
  h_changes="Modifiche", changes="Se questa informativa cambia, la nuova versione sarà pubblicata su questa pagina con la sua data.",
  h_contact="Contatti", contact="Per qualsiasi domanda, scrivi a {mail}.", back="Torna alla home"),
 "ja": dict(
  title="Aube · プライバシー", meta="プライバシーポリシー · 2026年11月26日更新",
  summary="Aubeはデータを一切収集しません。アプリはすべてあなたのスマートフォン（iPhoneまたはAndroid）上で動作し、アカウントも広告も分析ツールもなく、インターネットに何も送信しません。",
  h_keep="アプリがスマートフォンに保存するもの",
  keep=[("お気に入り。", "あなたが保存した聖句。"),
        ("設定。", "朝の聖句の時刻と、いくつかの目印（ようこそ画面を表示したかどうか、アプリが評価をお願いしたかどうか）。"),
        ("アドベントカレンダー。", "すでに開いた日。")],
  device="これらの情報はあなたのデバイスの外に出ることはなく、Aubeの提供者もアクセスできません。アプリを削除すると消去されます。スマートフォンをバックアップしている場合（iPhoneはiCloudやコンピュータ、AndroidはGoogleのバックアップ）、そのバックアップに含まれることがあります。バックアップはAppleまたはGoogleとあなたが管理するものです。",
  h_widget="ウィジェット", widget="Aubeのウィジェットは、スマートフォン上のアプリのデータを使って今日の聖句を表示します。何も送信しません。",
  h_notif="通知", notif="通知を許可すると、Aubeはあなたが選んだ時刻（初期設定は午前6時）に今日の聖句をお届けします。待降節の期間中は、その日のカードもお知らせします。通知はスマートフォン上のアプリが準備するもので、サーバーは一切関わりません。スマートフォンの設定からいつでもオフにできます。",
  h_share="共有", share="「共有」をタップすると、Aubeは聖句の画像を作成し、スマートフォンの共有メニューを開きます。送り先を選ぶのはあなたです。アプリ自体は何も送信しません。",
  h_kids="お子さま", kids="Aubeは年齢にかかわらず、誰からもデータを収集しません。",
  h_changes="変更", changes="このポリシーを変更する場合は、新しい版を日付とともにこのページに掲載します。",
  h_contact="お問い合わせ", contact="ご質問は {mail} までお寄せください。", back="ホームに戻る"),
 "ko": dict(
  title="Aube · 개인정보 처리방침", meta="개인정보 처리방침 · 2026년 11월 26일 업데이트",
  summary="Aube는 어떤 데이터도 수집하지 않습니다. 앱은 전적으로 사용자의 휴대전화(iPhone 또는 Android)에서 작동하며, 계정도 광고도 분석 도구도 없고, 인터넷으로 아무것도 보내지 않습니다.",
  h_keep="앱이 휴대전화에 저장하는 정보",
  keep=[("즐겨찾기.", "저장한 말씀."),
        ("설정.", "아침 말씀을 받을 시간과 몇 가지 표시(환영 화면을 이미 보았는지, 앱이 이미 평가를 요청했는지)."),
        ("대림절 달력.", "이미 열어 본 날.")],
  device="이 정보는 기기 밖으로 나가지 않으며 Aube 제공자도 접근할 수 없습니다. 앱을 삭제하면 함께 지워집니다. 휴대전화를 백업하는 경우(iPhone은 iCloud나 컴퓨터, Android는 Google 백업) 백업에 포함될 수 있으며, 백업은 Apple 또는 Google과 사용자가 관리합니다.",
  h_widget="위젯", widget="Aube 위젯은 휴대전화에 있는 앱 데이터로 오늘의 말씀을 보여 줍니다. 아무것도 보내지 않습니다.",
  h_notif="알림", notif="알림을 허용하면 Aube가 선택한 시간(기본값 오전 6시)에 오늘의 말씀을 보내 드립니다. 대림 시기에는 그날의 카드도 알려 드립니다. 알림은 휴대전화에서 앱이 직접 준비하며 서버를 거치지 않습니다. 언제든지 휴대전화 설정에서 끌 수 있습니다.",
  h_share="공유", share="‘공유’를 누르면 Aube가 말씀 이미지를 만들고 휴대전화의 공유 메뉴를 엽니다. 보낼 곳은 사용자가 선택하며, 앱 자체는 아무것도 보내지 않습니다.",
  h_kids="어린이", kids="Aube는 나이와 관계없이 누구에게서도 데이터를 수집하지 않습니다.",
  h_changes="변경", changes="이 방침이 변경되면 새 버전을 날짜와 함께 이 페이지에 게시합니다.",
  h_contact="문의", contact="궁금한 점은 {mail}로 보내 주세요.", back="홈으로 돌아가기"),
 "zh-Hans": dict(
  title="Aube · 隐私政策", meta="隐私政策 · 更新于 2026 年 11 月 26 日",
  summary="Aube 不收集任何数据。应用完全在你的手机（iPhone 或 Android）上运行：没有账户，没有广告，没有统计工具，也不会通过互联网发送任何内容。",
  h_keep="应用在你的手机上保存的内容",
  keep=[("你的收藏。", "你收藏的经文。"),
        ("你的设置。", "晨间经文的时间，以及几个标记：是否已显示欢迎页面、应用是否已请你评分。"),
        ("降临节日历。", "你已经打开的日子。")],
  device="这些信息不会离开你的设备，Aube 的发布者也无法访问。删除应用时它们会被一并清除。如果你备份手机（iPhone 通过 iCloud 或电脑，Android 通过 Google 备份），它们可能包含在备份中，备份由 Apple 或 Google 和你管理。",
  h_widget="小组件", widget="Aube 小组件使用你手机上的应用数据显示每日经文，不会发送任何内容。",
  h_notif="通知", notif="如果你允许通知，Aube 会在你选择的时间（默认早上 6:00）发送每日经文；将临期期间，通知还会提醒当天的卡片。这些通知由你手机上的应用准备，不经过任何服务器。你可以随时在手机的设置中关闭。",
  h_share="分享", share="当你轻点“分享”时，Aube 会生成一张经文图片并打开手机的分享菜单。发送到哪里由你决定；应用本身不会发送任何内容。",
  h_kids="儿童", kids="无论年龄，Aube 都不会收集任何人的数据。",
  h_changes="变更", changes="如果本政策有变更，新版本将连同日期发布在此页面。",
  h_contact="联系我们", contact="如有任何问题，请写信至 {mail}。", back="返回首页"),
 "ru": dict(
  title="Aube · Конфиденциальность", meta="Политика конфиденциальности · обновлено 26 ноября 2026 г.",
  summary="Aube не собирает никаких данных. Приложение полностью работает на вашем телефоне — iPhone или Android: без аккаунта, без рекламы, без инструментов аналитики, и оно ничего не отправляет в интернет.",
  h_keep="Что приложение хранит на вашем телефоне",
  keep=[("Избранное.", "Стихи, которые вы сохранили."),
        ("Настройки.", "Время утреннего стиха и несколько отметок: был ли уже показан экран приветствия и просило ли приложение уже оценить его."),
        ("Адвент-календарь.", "Дни, которые вы уже открыли.")],
  device="Эти данные не покидают ваше устройство, и у издателя Aube нет к ним доступа. Они удаляются вместе с приложением. Если вы делаете резервную копию телефона (в iCloud или на компьютере для iPhone, через резервное копирование Google для Android), они могут войти в эту копию, которой управляете вы и Apple или Google.",
  h_widget="Виджет", widget="Виджет Aube показывает стих дня по данным приложения на вашем телефоне. Он ничего не отправляет.",
  h_notif="Уведомления", notif="Если вы их разрешите, Aube будет присылать стих дня в выбранное вами время (по умолчанию в 6:00); во время Адвента уведомление также сообщает о карточке дня. Уведомления готовит само приложение на вашем телефоне: сервер не участвует. Их можно отключить в любой момент в настройках телефона.",
  h_share="Поделиться", share="Когда вы нажимаете «Поделиться», Aube создаёт изображение стиха и открывает меню «Поделиться» вашего телефона. Куда его отправить, решаете вы; само приложение ничего не отправляет.",
  h_kids="Дети", kids="Aube не собирает данные ни у кого, независимо от возраста.",
  h_changes="Изменения", changes="Если политика изменится, новая версия будет опубликована на этой странице с датой.",
  h_contact="Контакты", contact="По любым вопросам пишите на {mail}.", back="На главную"),
}

PRIVACY_PAGE = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="canonical" href="{canonical}">
{hreflang}
<style>
  :root {{ --paper: #FBF6EE; --peach: #F3D9C8; --earth: #9A4A30; --ink: #2B2420; --ink-soft: #6E5A50; --line: #D9C6B4; }}
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: linear-gradient(180deg, var(--peach) 0, var(--paper) 320px) var(--paper); color: var(--ink);
         font: 17px/1.6 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
  main {{ max-width: 680px; margin: 0 auto; padding: 56px 20px 72px; }}
  h1, h2 {{ font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, {serif}serif; font-weight: 600; line-height: 1.2; }}
  h1 {{ font-size: 40px; margin: 0 0 4px; }}
  h2 {{ font-size: 24px; margin: 40px 0 8px; }}
  p, li {{ color: var(--ink); }}
  .meta {{ color: var(--ink-soft); font-size: 15px; margin: 0 0 28px; }}
  .summary {{ border: 1px solid var(--line); border-radius: 16px; padding: 18px 20px; background: var(--paper); }}
  ul {{ padding-left: 22px; }}
  hr {{ border: 0; border-top: 1px solid var(--line); margin: 56px 0 24px; }}
  a {{ color: var(--earth); }}
  .langs {{ display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: 15px; }}
  .langs a {{ text-decoration: none; }}
  .langs a[aria-current] {{ color: var(--ink); font-weight: 600; }}
</style>
</head>
<body>
<main>
  <h1>Aube</h1>
  <p class="meta">{meta}</p>

  <p class="summary">{summary}</p>

  <h2>{h_keep}</h2>
  <ul>
{keep}
  </ul>
  <p>{device}</p>

  <h2>{h_widget}</h2>
  <p>{widget}</p>

  <h2>{h_notif}</h2>
  <p>{notif}</p>

  <h2>{h_share}</h2>
  <p>{share}</p>

  <h2>{h_kids}</h2>
  <p>{kids}</p>

  <h2>{h_changes}</h2>
  <p>{changes}</p>

  <h2>{h_contact}</h2>
  <p>{contact}</p>

  <hr>
  <p><a href="../">{back}</a></p>
  {langs}
</main>
</body>
</html>
"""


def esc(text):
    return html.escape(text, quote=False)


def page_url(dir, privacy=False):
    return SITE + (dir + "/" if dir else "") + ("privacy/" if privacy else "")


def hreflang(privacy=False):
    links = [f'<link rel="alternate" hreflang="{lang}" href="{page_url(d, privacy)}">' for d, lang, _, _ in LANGS]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{page_url("", privacy)}">')
    return "\n".join(links)


def langs_nav(current, label, depth, privacy=False):
    """La liste des langues. depth = nombre de dossiers entre la page et la racine du site."""
    up = "../" * depth
    items = []
    for d, lang, name, _ in LANGS:
        href = up + (d + "/" if d else "") + ("privacy/" if privacy else "")
        cur = ' aria-current="page"' if lang == current else ""
        items.append(f'<a href="{href or "./"}" hreflang="{lang}" lang="{lang}"{cur}>{name}</a>')
    return f'<nav class="langs" aria-label="{esc(label)}">' + "".join(items) + "</nav>"


def fill(text, name, content):
    """Remplace le contenu entre <!--NAME--> et <!--/NAME--> (ou après un <!--NAME--> seul)."""
    pattern = re.compile(rf"<!--{name}-->(?:.*?<!--/{name}-->)?", re.S)
    assert len(pattern.findall(text)) == 1, name
    return pattern.sub(lambda _: f"<!--{name}-->{content}<!--/{name}-->", text)


def swap(text, old, new, count=1):
    found = text.count(old)
    assert found == count, f"{old[:50]!r} : {found} au lieu de {count}"
    return text.replace(old, new)


def home(src, d, lang, og_locale):
    t, fr = HOME[lang], FR_HOME
    s = src
    s = swap(s, '<html lang="fr">', f'<html lang="{lang}">')
    s = swap(s, '<title>Aube : Bible &amp; Verset du jour, un verset chaque matin | App iPhone gratuite</title>', f"<title>{esc(t['title'])}</title>")
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{html.escape(t["desc"])}">', s, count=1)
    s = swap(s, '<link rel="canonical" href="https://aubeapp.fr/">', f'<link rel="canonical" href="{page_url(d)}">')
    s = swap(s, '<meta property="og:locale" content="fr_FR">', f'<meta property="og:locale" content="{og_locale}">')
    s = swap(s, '<meta property="og:title" content="Aube : Bible &amp; Verset du jour">', f'<meta property="og:title" content="{html.escape(t["og_title"])}">')
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{html.escape(t["og_desc"])}">', s, count=1)
    s = swap(s, '<meta property="og:url" content="https://aubeapp.fr/">', f'<meta property="og:url" content="{page_url(d)}">')
    ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": t["og_title"], "operatingSystem": "iOS",
          "applicationCategory": "LifestyleApplication", "inLanguage": lang, "url": page_url(d),
          "downloadUrl": STORE.format(dir=d), "image": SITE + "assets/icon-180.png", "description": t["og_desc"],
          "offers": {"@type": "Offer", "price": "0"}}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               lambda _: '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False, separators=(",", ":")) + "</script>", s, count=1)
    # Chemins des fichiers : la page est un dossier plus bas.
    s = re.sub(r'(["(])assets/', r'\1../assets/', s)
    s = swap(s, 'src="../assets/ecran-2-verset.jpg"', f'src="../assets/ecran-2-verset-{lang.lower()}.jpg"')
    if lang in CJK_SERIF:
        keep_all = " body { word-break: keep-all; }" if lang == "ko" else ""  # le coréen se coupe aux espaces
        s = swap(s, "</style>\n</head>", f':root {{ --serif: "Cormorant Garamond", {CJK_SERIF[lang]}, serif; }}{keep_all}\n</style>\n</head>')
    # Les pages « Verset du jour » n'existent qu'en français.
    s = swap(s, '      <a class="quiet" href="verset-du-jour/">Verset du jour</a>\n', "")
    s = swap(s, '        <a href="verset-du-jour/">Verset du jour</a>\n', "")
    # Textes
    s = swap(s, fr["nav"], f'aria-label="{esc(t["nav"])}"')
    s = swap(s, fr["brand"], f'aria-label="{esc(t["brand"])}"')
    s = swap(s, fr["tagline"], f"<p>{esc(t['tagline'])}</p>")
    for key in ("hint", "h_morning", "lede_morning", "h_year", "lede_year", "h_keep", "lede_keep", "h_plain", "h_tomorrow", "lede_tomorrow", "store"):
        s = swap(s, fr[key], esc(t[key]))
    s = swap(s, fr["clock"], f">{t['clock']}<")
    s = swap(s, f'alt="{fr["alt"]}"', f'alt="{html.escape(t["alt"])}"')
    s = swap(s, f'data-today="{fr["today"]}"', f'data-today="{html.escape(t["today"])}"')
    s = swap(s, fr["favs"], f"<h3>{esc(t['favs'])}</h3>")
    for (fdt, fdd), (dt, dd) in zip(fr["plain"], t["plain"]):
        s = swap(s, f"<dt>{fdt}</dt><dd>{fdd}</dd>", f"<dt>{esc(dt)}</dt><dd>{esc(dd)}</dd>")
    s = swap(s, fr["privacy"], f'<a href="privacy/">{esc(t["privacy"])}</a>')
    s = swap(s, STORE_FR, STORE.format(dir=d))
    # Versets (Genèse 1:3 et Philippiens 4:13 apparaissent deux fois)
    for (ftext, fref), (text, ref) in zip(FR_VERSES, VERSES[lang]):
        n = 2 if fref in ("Genèse 1:3", "Philippiens 4:13") else 1
        s = swap(s, ftext, esc(text), n)
        s = swap(s, fref, esc(ref), 2 if fref == "Philippiens 4:13" else n)
    s = fill(s, "HREFLANG", "\n" + hreflang() + "\n")
    s = fill(s, "LANGS", langs_nav(lang, t["langs"], 1))
    visible = re.sub(r"<script>.*?</script>|/\*.*?\*/|ecran-2-verset|<!--.*?-->|Français", "", s, flags=re.S)
    leftover = re.findall(r"\b(?:verset|matin|aujourd|genèse|confidentialité|gardez)\b", visible, re.I)
    assert not leftover, f"{lang} : texte français restant {leftover}"
    return s


def privacy(d, lang, label):
    t = PRIVACY[lang]
    keep = "\n".join(f"    <li><strong>{esc(a)}</strong> {esc(b)}</li>" for a, b in t["keep"])
    fields = {k: esc(v) for k, v in t.items() if isinstance(v, str)}
    fields["contact"] = esc(t["contact"]).replace("{mail}", MAIL)
    return PRIVACY_PAGE.format(lang=lang, canonical=page_url(d, True), hreflang=hreflang(True), keep=keep,
                               serif=(CJK_SERIF[lang] + ", ") if lang in CJK_SERIF else "",
                               langs=langs_nav(lang, label, 2 if d else 1, privacy=True), **{k: v for k, v in fields.items() if k != "title"},
                               title=fields["title"])


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)
    print("écrit", path)


def main():
    src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    src = fill(src, "HREFLANG", "\n" + hreflang() + "\n")
    src = fill(src, "LANGS", langs_nav("fr", FR_HOME["langs"], 0))
    write("index.html", src)
    write("privacy/index.html", privacy("", "fr", FR_HOME["langs"]))
    for d, lang, _, og_locale in LANGS[1:]:
        write(f"{d}/index.html", home(src, d, lang, og_locale))
        write(f"{d}/privacy/index.html", privacy(d, lang, HOME[lang]["langs"]))


if __name__ == "__main__":
    main()
