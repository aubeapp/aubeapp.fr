#!/usr/bin/env python3
"""Accueil et confidentialité d'aubeapp.fr dans les dix langues de l'app.

    python3 -I tools/build-i18n.py        (depuis aube-site)

- L'accueil : la page est dans tools/accueil.tmpl, ses textes dans tools/accueil_textes.py. Le script écrit index.html
  (français) et <dossier>/index.html pour les autres langues. Ne pas éditer ces fichiers à la main.
- Les prières, le psaume et leurs sources sont lus dans les fichiers de l'app (VersetDuJour/App/Resources) : rien n'est
  traduit ni reformulé ici.
- Les ciels des prières sont ceux de VersetDuJour/App/Prayer.swift.
- Les pages de confidentialité (privacy/ et <dossier>/privacy/) sont entièrement écrites par ce script.
- Les écrans assets/app-<verset|prieres|moi>[-<langue>].jpg viennent de VersetDuJour/aso/raw/<langue>/store-*.png
  (sips, 800 de large, JPEG 80), les images de partage assets/og-aube-2[-<langue>].jpg de fastlane/header/.
"""
import html, json, os, re, runpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP = os.path.expanduser("~/Projects/Bible/VersetDuJour/App/Resources/")
HOME = runpy.run_path(os.path.join(ROOT, "tools", "accueil_textes.py"))["HOME"]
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

# Le ciel de chaque prière : hauteur du soleil, nuages, houle, lune, horizon, côté, brume (App/Prayer.swift).
SKIES = {"offrande-du-matin": [.07, .5, .1, 0, .44, .10, 0], "visitez-cette-maison": [-.06, .62, .06, 0, .46, .12, 0],
         "psaume-4": [-.5, .55, .03, 1, .40, -.10, 0], "abandon": [.09, .95, 1, 0, .48, -.12, .1],
         "que-rien-ne-te-trouble": [.12, .3, .02, 0, .5, -.08, .35], "psaume-103": [.20, .42, .2, 0, .40, -.05, 0],
         "acte-de-contrition": [-.02, .8, .35, 0, .5, .02, .2], "proche-malade": [.03, .6, .05, 0, .42, .06, .5],
         "defunts": [.035, .75, .02, 0, .50, .10, .95], "famille": [.10, .5, .08, 0, .36, -.12, 0],
         "travail": [.35, .6, .4, 0, .45, .25, 0], "souvenez-vous": [.42, .62, .08, 0, .34, .30, 0],
         "paix": [.06, .35, .02, 0, .48, 0, .1]}
ESSENTIAL = ("notre-pere", "je-vous-salue-marie")
# « Le Seigneur est mon pasteur » : psaume 22 dans les Bibles qui suivent la numérotation de la Vulgate.
SHEPHERD = {"es": 22, "pt-BR": 22, "de": 22, "ru": 22}

APPLE = '<svg viewBox="0 0 384 512" aria-hidden="true"><path d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>'

# Confidentialité, dans les dix langues.
PRIVACY = {
 "fr": dict(
  title="Aube · Confidentialité", meta="Politique de confidentialité · mise à jour le 14 décembre 2026",
  summary="Aube ne collecte aucune donnée. L’application fonctionne entièrement sur votre téléphone, iPhone ou Android : elle n’a pas de compte, pas de publicité, pas d’outil de mesure, et elle n’envoie rien sur Internet.",
  h_keep="Ce que l’application garde sur votre téléphone",
  keep=[("Vos favoris.", "Les versets que vous gardez."),
        ("Vos réglages.", "L’heure de votre verset, la langue choisie dans l’application, la taille du texte de la Bible, et quelques repères : si l’écran de bienvenue vous a déjà été présenté, si l’application vous a déjà demandé une note."),
        ("Votre lecture.", "L’endroit de la Bible où vous vous êtes arrêté."),
        ("Le calendrier de l’Avent.", "Les jours que vous avez déjà ouverts.")],
  device="Ces informations ne quittent pas votre appareil et l’éditeur d’Aube n’y a pas accès. Elles sont effacées quand vous supprimez l’application. Si vous sauvegardez votre téléphone (avec iCloud ou sur un ordinateur pour l’iPhone, avec la sauvegarde Google pour Android), elles peuvent faire partie de votre sauvegarde, qui est gérée par Apple ou Google et par vous.",
  h_widget="Widget", widget="Le widget d’Aube affiche le verset du jour à partir des données de l’application, sur votre téléphone. Il n’envoie rien.",
  h_notif="Notifications", notif="Si vous les autorisez, Aube vous envoie le verset du jour à l’heure que vous choisissez (6 h 00 par défaut) ; pendant le temps de l’Avent, la notification annonce aussi la case du jour. Ces notifications sont préparées par l’application sur votre téléphone : aucun serveur n’intervient. Vous pouvez les désactiver à tout moment dans les réglages de votre téléphone.",
  h_share="Partage", share="Quand vous touchez « Partager », Aube prépare une image du verset et ouvre le menu de partage de votre téléphone. C’est vous qui choisissez où l’envoyer ; l’application elle-même n’envoie rien.",
  h_kids="Enfants", kids="Aube ne collecte de données auprès de personne, quel que soit l’âge.",
  h_changes="Modifications", changes="Si cette politique change, la nouvelle version sera publiée sur cette page avec sa date.",
  h_contact="Contact", contact="Pour toute question, écrivez à {mail}. Quand vous nous écrivez depuis l’application, votre messagerie s’ouvre avec un message qui indique la version d’Aube, la langue et la version du système de votre téléphone. Vous pouvez tout relire et effacer ces lignes : rien ne part tant que vous n’avez pas envoyé le message.", back="Retour à l’accueil"),
 "en": dict(
  title="Aube · Privacy", meta="Privacy policy · updated December 14, 2026",
  summary="Aube collects no data. The app works entirely on your phone, iPhone or Android: there is no account, no advertising, no analytics, and it sends nothing over the Internet.",
  h_keep="What the app keeps on your phone",
  keep=[("Your favorites.", "The verses you save."),
        ("Your settings.", "The time of your verse, the language chosen in the app, the text size of the Bible, and a few markers: whether the welcome screen has been shown and whether the app has already asked you for a rating."),
        ("Your reading.", "The place in the Bible where you stopped."),
        ("The Advent Calendar.", "The days you have already opened.")],
  device="This information never leaves your device and the publisher of Aube has no access to it. It is deleted when you delete the app. If you back up your phone (with iCloud or on a computer for iPhone, with Google backup for Android), it may be part of your backup, which is managed by Apple or Google and by you.",
  h_widget="Widget", widget="The Aube widget shows the verse of the day using the app’s data, on your phone. It sends nothing.",
  h_notif="Notifications", notif="If you allow them, Aube sends you the verse of the day at the time you choose (6:00 a.m. by default); during Advent, the notification also announces that day’s card. These notifications are prepared by the app on your phone: no server is involved. You can turn them off at any time in your phone’s settings.",
  h_share="Sharing", share="When you tap “Share”, Aube prepares an image of the verse and opens your phone’s share menu. You choose where it goes; the app itself sends nothing.",
  h_kids="Children", kids="Aube collects no data from anyone, regardless of age.",
  h_changes="Changes", changes="If this policy changes, the new version will be published on this page with its date.",
  h_contact="Contact", contact="For any question, write to {mail}. When you write to us from the app, your mail app opens with a message that states the version of Aube, the language and your phone’s system version. You can read it all and delete those lines: nothing leaves until you send the message.", back="Back to home"),
 "es": dict(
  title="Aube · Privacidad", meta="Política de privacidad · actualizada el 14 de diciembre de 2026",
  summary="Aube no recopila ningún dato. La app funciona por completo en tu teléfono, iPhone o Android: no tiene cuenta, ni publicidad, ni herramientas de medición, y no envía nada por Internet.",
  h_keep="Lo que la app guarda en tu teléfono",
  keep=[("Tus favoritos.", "Los versículos que guardas."),
        ("Tus ajustes.", "La hora de tu versículo, el idioma elegido en la app, el tamaño del texto de la Biblia y algunas marcas: si ya se mostró la pantalla de bienvenida y si la app ya te pidió una valoración."),
        ("Tu lectura.", "El lugar de la Biblia donde te detuviste."),
        ("El Calendario de Adviento.", "Los días que ya has abierto.")],
  device="Esta información no sale de tu dispositivo y el editor de Aube no tiene acceso a ella. Se borra cuando eliminas la app. Si haces copias de seguridad de tu teléfono (con iCloud o en un ordenador en el iPhone, con la copia de seguridad de Google en Android), puede formar parte de esa copia, que gestionan Apple o Google y tú.",
  h_widget="Widget", widget="El widget de Aube muestra el versículo del día a partir de los datos de la app, en tu teléfono. No envía nada.",
  h_notif="Notificaciones", notif="Si las permites, Aube te envía el versículo del día a la hora que elijas (6:00 por defecto); durante el Adviento, la notificación también anuncia la tarjeta del día. Estas notificaciones las prepara la app en tu teléfono: no interviene ningún servidor. Puedes desactivarlas en cualquier momento en los ajustes de tu teléfono.",
  h_share="Compartir", share="Cuando tocas «Compartir», Aube prepara una imagen del versículo y abre el menú para compartir de tu teléfono. Tú eliges adónde enviarla; la app en sí no envía nada.",
  h_kids="Niños", kids="Aube no recopila datos de nadie, sea cual sea su edad.",
  h_changes="Cambios", changes="Si esta política cambia, la nueva versión se publicará en esta página con su fecha.",
  h_contact="Contacto", contact="Para cualquier pregunta, escribe a {mail}. Cuando nos escribes desde la app, tu aplicación de correo se abre con un mensaje que indica la versión de Aube, el idioma y la versión del sistema de tu teléfono. Puedes leerlo todo y borrar esas líneas: nada sale hasta que envías el mensaje.", back="Volver al inicio"),
 "pt-BR": dict(
  title="Aube · Privacidade", meta="Política de privacidade · atualizada em 14 de dezembro de 2026",
  summary="O Aube não coleta nenhum dado. O app funciona inteiramente no seu celular, iPhone ou Android: não tem conta, nem publicidade, nem ferramentas de medição, e não envia nada pela internet.",
  h_keep="O que o app guarda no seu celular",
  keep=[("Seus favoritos.", "Os versículos que você salva."),
        ("Suas configurações.", "O horário do seu versículo, o idioma escolhido no app, o tamanho do texto da Bíblia e algumas marcações: se a tela de boas-vindas já foi exibida e se o app já pediu sua avaliação."),
        ("Sua leitura.", "O ponto da Bíblia em que você parou."),
        ("O Calendário do Advento.", "Os dias que você já abriu.")],
  device="Essas informações não saem do seu aparelho e o editor do Aube não tem acesso a elas. Elas são apagadas quando você exclui o app. Se você faz backup do celular (no iCloud ou em um computador no iPhone, com o backup do Google no Android), elas podem fazer parte desse backup, que é gerenciado pela Apple ou pelo Google e por você.",
  h_widget="Widget", widget="O widget do Aube mostra o versículo do dia a partir dos dados do app, no seu celular. Ele não envia nada.",
  h_notif="Notificações", notif="Se você permitir, o Aube envia o versículo do dia no horário que você escolher (6:00 por padrão); durante o Advento, a notificação também anuncia o cartão do dia. Essas notificações são preparadas pelo app no seu celular: nenhum servidor participa. Você pode desativá-las a qualquer momento nas configurações do celular.",
  h_share="Compartilhamento", share="Quando você toca em “Compartilhar”, o Aube prepara uma imagem do versículo e abre o menu de compartilhamento do celular. Você escolhe para onde enviar; o próprio app não envia nada.",
  h_kids="Crianças", kids="O Aube não coleta dados de ninguém, seja qual for a idade.",
  h_changes="Alterações", changes="Se esta política mudar, a nova versão será publicada nesta página com a data.",
  h_contact="Contato", contact="Para qualquer dúvida, escreva para {mail}. Quando você escreve pelo app, seu aplicativo de e-mail abre com uma mensagem que informa a versão do Aube, o idioma e a versão do sistema do celular. Você pode ler tudo e apagar essas linhas: nada sai enquanto você não enviar a mensagem.", back="Voltar ao início"),
 "de": dict(
  title="Aube · Datenschutz", meta="Datenschutzerklärung · aktualisiert am 14. Dezember 2026",
  summary="Aube erhebt keinerlei Daten. Die App läuft vollständig auf deinem Handy, iPhone oder Android: kein Konto, keine Werbung, keine Analysewerkzeuge, und sie sendet nichts ins Internet.",
  h_keep="Was die App auf deinem Handy speichert",
  keep=[("Deine Favoriten.", "Die Verse, die du dir merkst."),
        ("Deine Einstellungen.", "Die Uhrzeit deines Verses, die in der App gewählte Sprache, die Textgröße der Bibel und ein paar Merker: ob der Willkommensbildschirm schon gezeigt wurde und ob die App dich schon um eine Bewertung gebeten hat."),
        ("Deine Lektüre.", "Die Stelle in der Bibel, an der du aufgehört hast."),
        ("Der Adventskalender.", "Die Tage, die du schon geöffnet hast.")],
  device="Diese Informationen verlassen dein Gerät nicht, und der Herausgeber von Aube hat keinen Zugriff darauf. Sie werden gelöscht, wenn du die App löschst. Wenn du dein Handy sicherst (mit iCloud oder auf einem Computer beim iPhone, mit der Google-Sicherung bei Android), können sie Teil dieser Sicherung sein, die von Apple oder Google und dir verwaltet wird.",
  h_widget="Widget", widget="Das Aube-Widget zeigt den Vers des Tages anhand der Daten der App auf deinem Handy an. Es sendet nichts.",
  h_notif="Mitteilungen", notif="Wenn du sie erlaubst, schickt dir Aube den Vers des Tages zur Uhrzeit deiner Wahl (standardmäßig 6:00 Uhr); im Advent kündigt die Mitteilung auch das Türchen des Tages an. Diese Mitteilungen werden von der App auf deinem Handy vorbereitet: Kein Server ist beteiligt. Du kannst sie jederzeit in den Einstellungen deines Handys ausschalten.",
  h_share="Teilen", share="Wenn du auf „Teilen“ tippst, erstellt Aube ein Bild des Verses und öffnet das Teilen-Menü deines Handys. Du entscheidest, wohin es geht; die App selbst sendet nichts.",
  h_kids="Kinder", kids="Aube erhebt von niemandem Daten, unabhängig vom Alter.",
  h_changes="Änderungen", changes="Wenn sich diese Erklärung ändert, wird die neue Fassung mit Datum auf dieser Seite veröffentlicht.",
  h_contact="Kontakt", contact="Bei Fragen schreib an {mail}. Wenn du uns aus der App schreibst, öffnet sich deine Mail-App mit einer Nachricht, die die Version von Aube, die Sprache und die Systemversion deines Handys nennt. Du kannst alles lesen und diese Zeilen löschen: Nichts wird verschickt, bevor du die Nachricht sendest.", back="Zurück zur Startseite"),
 "it": dict(
  title="Aube · Privacy", meta="Informativa sulla privacy · aggiornata il 14 dicembre 2026",
  summary="Aube non raccoglie alcun dato. L’app funziona interamente sul tuo telefono, iPhone o Android: niente account, niente pubblicità, nessuno strumento di analisi, e non invia nulla su Internet.",
  h_keep="Cosa conserva l’app sul tuo telefono",
  keep=[("I tuoi preferiti.", "I versetti che salvi."),
        ("Le tue impostazioni.", "L’ora del tuo versetto, la lingua scelta nell’app, la dimensione del testo della Bibbia e alcuni riferimenti: se la schermata di benvenuto è già stata mostrata e se l’app ti ha già chiesto una valutazione."),
        ("La tua lettura.", "Il punto della Bibbia in cui ti sei fermato."),
        ("Il Calendario dell’Avvento.", "I giorni che hai già aperto.")],
  device="Queste informazioni non lasciano il tuo dispositivo e l’editore di Aube non vi ha accesso. Vengono cancellate quando elimini l’app. Se fai il backup del telefono (su iCloud o su un computer per iPhone, con il backup di Google per Android), possono far parte di quel backup, gestito da Apple o Google e da te.",
  h_widget="Widget", widget="Il widget di Aube mostra il versetto del giorno usando i dati dell’app, sul tuo telefono. Non invia nulla.",
  h_notif="Notifiche", notif="Se le autorizzi, Aube ti invia il versetto del giorno all’ora che scegli (alle 6:00 per impostazione predefinita); durante l’Avvento, la notifica annuncia anche la casella del giorno. Queste notifiche sono preparate dall’app sul tuo telefono: non interviene alcun server. Puoi disattivarle in qualsiasi momento nelle impostazioni del telefono.",
  h_share="Condivisione", share="Quando tocchi «Condividi», Aube prepara un’immagine del versetto e apre il menu di condivisione del telefono. Sei tu a scegliere dove inviarla; l’app di per sé non invia nulla.",
  h_kids="Bambini", kids="Aube non raccoglie dati da nessuno, di qualsiasi età.",
  h_changes="Modifiche", changes="Se questa informativa cambia, la nuova versione sarà pubblicata su questa pagina con la sua data.",
  h_contact="Contatti", contact="Per qualsiasi domanda, scrivi a {mail}. Quando ci scrivi dall’app, la tua app di posta si apre con un messaggio che indica la versione di Aube, la lingua e la versione del sistema del telefono. Puoi leggere tutto e cancellare quelle righe: nulla parte finché non invii il messaggio.", back="Torna alla home"),
 "ja": dict(
  title="Aube · プライバシー", meta="プライバシーポリシー · 2026年12月14日更新",
  summary="Aubeはデータを一切収集しません。アプリはすべてあなたのスマートフォン（iPhoneまたはAndroid）上で動作し、アカウントも広告も分析ツールもなく、インターネットに何も送信しません。",
  h_keep="アプリがスマートフォンに保存するもの",
  keep=[("お気に入り。", "あなたが保存した聖句。"),
        ("設定。", "聖句の時刻、アプリで選んだ言語、聖書の文字サイズと、いくつかの目印（ようこそ画面を表示したかどうか、アプリが評価をお願いしたかどうか）。"),
        ("読書の位置。", "聖書で前回読んだところ。"),
        ("アドベントカレンダー。", "すでに開いた日。")],
  device="これらの情報はあなたのデバイスの外に出ることはなく、Aubeの提供者もアクセスできません。アプリを削除すると消去されます。スマートフォンをバックアップしている場合（iPhoneはiCloudやコンピュータ、AndroidはGoogleのバックアップ）、そのバックアップに含まれることがあります。バックアップはAppleまたはGoogleとあなたが管理するものです。",
  h_widget="ウィジェット", widget="Aubeのウィジェットは、スマートフォン上のアプリのデータを使って今日の聖句を表示します。何も送信しません。",
  h_notif="通知", notif="通知を許可すると、Aubeはあなたが選んだ時刻（初期設定は午前6時）に今日の聖句をお届けします。待降節の期間中は、その日のカードもお知らせします。通知はスマートフォン上のアプリが準備するもので、サーバーは一切関わりません。スマートフォンの設定からいつでもオフにできます。",
  h_share="共有", share="「共有」をタップすると、Aubeは聖句の画像を作成し、スマートフォンの共有メニューを開きます。送り先を選ぶのはあなたです。アプリ自体は何も送信しません。",
  h_kids="お子さま", kids="Aubeは年齢にかかわらず、誰からもデータを収集しません。",
  h_changes="変更", changes="このポリシーを変更する場合は、新しい版を日付とともにこのページに掲載します。",
  h_contact="お問い合わせ", contact="ご質問は {mail} までお寄せください。アプリからお問い合わせいただくと、Aubeのバージョン、言語、スマートフォンのシステムのバージョンが書かれたメールが、お使いのメールアプリで開きます。内容はすべて確認でき、その行を消すこともできます。あなたが送信するまで、何も送られません。", back="ホームに戻る"),
 "ko": dict(
  title="Aube · 개인정보 처리방침", meta="개인정보 처리방침 · 2026년 12월 14일 업데이트",
  summary="Aube는 어떤 데이터도 수집하지 않습니다. 앱은 전적으로 사용자의 휴대전화(iPhone 또는 Android)에서 작동하며, 계정도 광고도 분석 도구도 없고, 인터넷으로 아무것도 보내지 않습니다.",
  h_keep="앱이 휴대전화에 저장하는 정보",
  keep=[("즐겨찾기.", "저장한 말씀."),
        ("설정.", "말씀을 받을 시간, 앱에서 고른 언어, 성경 글자 크기와 몇 가지 표시(환영 화면을 이미 보았는지, 앱이 이미 평가를 요청했는지)."),
        ("읽던 곳.", "성경에서 읽기를 멈춘 곳."),
        ("대림절 달력.", "이미 열어 본 날.")],
  device="이 정보는 기기 밖으로 나가지 않으며 Aube 제공자도 접근할 수 없습니다. 앱을 삭제하면 함께 지워집니다. 휴대전화를 백업하는 경우(iPhone은 iCloud나 컴퓨터, Android는 Google 백업) 백업에 포함될 수 있으며, 백업은 Apple 또는 Google과 사용자가 관리합니다.",
  h_widget="위젯", widget="Aube 위젯은 휴대전화에 있는 앱 데이터로 오늘의 말씀을 보여 줍니다. 아무것도 보내지 않습니다.",
  h_notif="알림", notif="알림을 허용하면 Aube가 선택한 시간(기본값 오전 6시)에 오늘의 말씀을 보내 드립니다. 대림 시기에는 그날의 카드도 알려 드립니다. 알림은 휴대전화에서 앱이 직접 준비하며 서버를 거치지 않습니다. 언제든지 휴대전화 설정에서 끌 수 있습니다.",
  h_share="공유", share="‘공유’를 누르면 Aube가 말씀 이미지를 만들고 휴대전화의 공유 메뉴를 엽니다. 보낼 곳은 사용자가 선택하며, 앱 자체는 아무것도 보내지 않습니다.",
  h_kids="어린이", kids="Aube는 나이와 관계없이 누구에게서도 데이터를 수집하지 않습니다.",
  h_changes="변경", changes="이 방침이 변경되면 새 버전을 날짜와 함께 이 페이지에 게시합니다.",
  h_contact="문의", contact="궁금한 점은 {mail}로 보내 주세요. 앱에서 문의하면 Aube 버전, 언어, 휴대전화 시스템 버전이 적힌 메시지가 메일 앱에서 열립니다. 내용을 모두 확인하고 그 줄을 지울 수 있으며, 직접 보내기 전에는 아무것도 전송되지 않습니다.", back="홈으로 돌아가기"),
 "zh-Hans": dict(
  title="Aube · 隐私政策", meta="隐私政策 · 更新于 2026 年 12 月 14 日",
  summary="Aube 不收集任何数据。应用完全在你的手机（iPhone 或 Android）上运行：没有账户，没有广告，没有统计工具，也不会通过互联网发送任何内容。",
  h_keep="应用在你的手机上保存的内容",
  keep=[("你的收藏。", "你收藏的经文。"),
        ("你的设置。", "经文的时间、在应用中选择的语言、圣经的字号，以及几个标记：是否已显示欢迎页面、应用是否已请你评分。"),
        ("你的阅读进度。", "你在圣经中上次读到的地方。"),
        ("降临节日历。", "你已经打开的日子。")],
  device="这些信息不会离开你的设备，Aube 的发布者也无法访问。删除应用时它们会被一并清除。如果你备份手机（iPhone 通过 iCloud 或电脑，Android 通过 Google 备份），它们可能包含在备份中，备份由 Apple 或 Google 和你管理。",
  h_widget="小组件", widget="Aube 小组件使用你手机上的应用数据显示每日经文，不会发送任何内容。",
  h_notif="通知", notif="如果你允许通知，Aube 会在你选择的时间（默认早上 6:00）发送每日经文；将临期期间，通知还会提醒当天的卡片。这些通知由你手机上的应用准备，不经过任何服务器。你可以随时在手机的设置中关闭。",
  h_share="分享", share="当你轻点“分享”时，Aube 会生成一张经文图片并打开手机的分享菜单。发送到哪里由你决定；应用本身不会发送任何内容。",
  h_kids="儿童", kids="无论年龄，Aube 都不会收集任何人的数据。",
  h_changes="变更", changes="如果本政策有变更，新版本将连同日期发布在此页面。",
  h_contact="联系我们", contact="如有任何问题，请写信至 {mail}。当你从应用中写信给我们时，你的邮件应用会打开一封邮件，其中注明 Aube 的版本、语言和手机系统版本。你可以查看全部内容并删除这些文字：在你发送之前，不会发出任何内容。", back="返回首页"),
 "ru": dict(
  title="Aube · Конфиденциальность", meta="Политика конфиденциальности · обновлено 14 декабря 2026 г.",
  summary="Aube не собирает никаких данных. Приложение полностью работает на вашем телефоне — iPhone или Android: без аккаунта, без рекламы, без инструментов аналитики, и оно ничего не отправляет в интернет.",
  h_keep="Что приложение хранит на вашем телефоне",
  keep=[("Избранное.", "Стихи, которые вы сохранили."),
        ("Настройки.", "Время стиха, язык, выбранный в приложении, размер текста Библии и несколько отметок: был ли уже показан экран приветствия и просило ли приложение уже оценить его."),
        ("Ваше чтение.", "Место в Библии, где вы остановились."),
        ("Адвент-календарь.", "Дни, которые вы уже открыли.")],
  device="Эти данные не покидают ваше устройство, и у издателя Aube нет к ним доступа. Они удаляются вместе с приложением. Если вы делаете резервную копию телефона (в iCloud или на компьютере для iPhone, через резервное копирование Google для Android), они могут войти в эту копию, которой управляете вы и Apple или Google.",
  h_widget="Виджет", widget="Виджет Aube показывает стих дня по данным приложения на вашем телефоне. Он ничего не отправляет.",
  h_notif="Уведомления", notif="Если вы их разрешите, Aube будет присылать стих дня в выбранное вами время (по умолчанию в 6:00); во время Адвента уведомление также сообщает о карточке дня. Уведомления готовит само приложение на вашем телефоне: сервер не участвует. Их можно отключить в любой момент в настройках телефона.",
  h_share="Поделиться", share="Когда вы нажимаете «Поделиться», Aube создаёт изображение стиха и открывает меню «Поделиться» вашего телефона. Куда его отправить, решаете вы; само приложение ничего не отправляет.",
  h_kids="Дети", kids="Aube не собирает данные ни у кого, независимо от возраста.",
  h_changes="Изменения", changes="Если политика изменится, новая версия будет опубликована на этой странице с датой.",
  h_contact="Контакты", contact="По любым вопросам пишите на {mail}. Когда вы пишете нам из приложения, ваша почтовая программа открывает письмо, где указаны версия Aube, язык и версия системы телефона. Вы можете всё прочитать и удалить эти строки: ничего не уходит, пока вы не отправите письмо.", back="На главную"),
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


def lines(text):
    """Les lignes d'un titre."""
    return "<br>".join(esc(line) for line in text)


def psalm_page(lang, t):
    """« Le Seigneur est mon pasteur », mot pour mot dans la Bible de l'app, avec le nom de la traduction."""
    folder = os.path.join(APP, "Bible", lang)
    chapters = json.load(open(os.path.join(folder, "PSA.json"), encoding="utf-8"))
    chapters = chapters if isinstance(chapters, list) else chapters["c"]
    number = SHEPHERD.get(lang, 23)
    verses = [c for c in chapters if c["n"] == number][0]["v"]
    out = [f"        <h3>{esc(t['psalm'].format(n=number))}</h3>"]
    for n, text in verses:
        text = esc(text).replace("\n", "<br>")
        if lang == "ja":  # ｜我《わ》 : la prononciation au-dessus des caractères, comme dans l'app
            text = re.sub(r"｜([^《｜]+)《([^》]+)》", r"<ruby>\1<rt>\2</rt></ruby>", text)
            assert not re.search("[｜《》]", text), text
        out.append(f'        <p class="first">{text}</p>' if n == "1" else f"        <p><sup>{n}</sup>{text}</p>")
    name = json.load(open(os.path.join(folder, "books.json"), encoding="utf-8"))["translation"]
    if lang == "fr":
        name = name.replace("\xa0", " ")
    out.append(f"        <small>{esc(name)}{'。' if lang in ('ja', 'zh-Hans') else '.'}</small>")
    return "\n".join(out)


def moments(lang):
    prayers = json.load(open(os.path.join(APP, "Prayers", lang + ".lproj", "Prayers.json"), encoding="utf-8"))
    return "\n".join(f'        <button type="button" aria-pressed="false" data-sky="{json.dumps(SKIES[p["id"]], separators=(",", ":"))}" '
                     f'data-prayer="{html.escape(p["title"])}">{esc(p["theme"])}</button>' for p in prayers if p["id"] not in ESSENTIAL)


def home(d, lang, og_locale):
    t, fr = HOME[lang], lang == "fr"
    store = STORE_FR if fr else STORE.format(dir=d)
    ld = {"@context": "https://schema.org", "@type": "MobileApplication", "name": t["name"], "operatingSystem": "iOS",
          "applicationCategory": "LifestyleApplication", "inLanguage": lang, "url": page_url(d),
          "downloadUrl": store, "image": SITE + "assets/icon-180.png", "description": t["app_desc"],
          "offers": {"@type": "Offer", "price": "0"}}
    suffix = "" if fr else "-" + lang.lower()
    cjk = ""
    if lang in CJK_SERIF:  # caractères plus larges que les lettres latines : titres plus petits, lignes plus aérées
        cjk = (f':root {{ --serif: "Cormorant Garamond", {CJK_SERIF[lang]}, serif; --title: clamp(1.9rem, 1rem + 5vw, 5.4rem); }}\n'
               "h1, h2 { line-height: 1.18; letter-spacing: 0; }\n")
        if lang == "ko":  # se coupe aux espaces ; son seul serif est maigre
            cjk += "body { word-break: keep-all; }\nh1, h2 { -webkit-text-stroke: .022em; }\n"
    # Les pages « Verset du jour » n'existent qu'en français.
    verse = f'  <a href="verset-du-jour/">{t["verse_link"]}</a>\n' if fr else ""
    raw = dict(hreflang="<!--HREFLANG-->\n" + hreflang() + "\n<!--/HREFLANG-->", langs_nav="<!--LANGS-->" + langs_nav(lang, t["langs"], len(d) > 0) + "<!--/LANGS-->",
               ld=json.dumps(ld, ensure_ascii=False, separators=(",", ":")), cjk=cjk, up="" if fr else "../",
               verse_top=verse, verse_foot=verse, suffix=suffix, url=page_url(d), lang=lang, og_locale=og_locale,
               og_image=f"og-aube-2{suffix}.jpg", psalm_page=psalm_page(lang, t), moments=moments(lang),
               store_button=f'<a class="store" href="{store}">{APPLE}{esc(t["store"])}</a>',
               h_open=" ".join(f"<span>{esc(line)}</span>" for line in t["h_open"]),
               points="\n".join(f"      <div><dt>{esc(a)}</dt><dd>{esc(b)}</dd></div>" for a, b in t["points"]),
               **{k: lines(t[k]) for k in ("h_verse", "h_bible", "h_prayers", "h_night", "h_free")})
    page = open(os.path.join(ROOT, "tools", "accueil.tmpl"), encoding="utf-8").read()
    used = set(re.findall(r"\{\{(\w+)\}\}", page))
    attributes = ("desc", "name", "og_desc", "nav", "brand", "alt_verse", "alt_prayers", "alt_me", "answer")
    for key in used:
        value = raw[key] if key in raw else html.escape(t[key]) if key in attributes else esc(t[key])
        page = page.replace("{{" + key + "}}", value)
    assert "{{" not in page
    for path in re.findall(r'(?:src|href)="((?:\.\./)?assets/[^"]+)"', page) + [f"assets/og-aube-2{suffix}.jpg"]:
        assert os.path.exists(os.path.join(ROOT, d, path) if path.startswith("../") else os.path.join(ROOT, path)), path
    return page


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
    for d, lang, _, og_locale in LANGS:
        folder = d + "/" if d else ""
        write(f"{folder}index.html", home(d, lang, og_locale))
        write(f"{folder}privacy/index.html", privacy(d, lang, HOME[lang]["langs"]))


if __name__ == "__main__":
    main()
