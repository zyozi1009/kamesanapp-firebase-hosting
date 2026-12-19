// Calendar title/body, weather title/body, YouTube use/removal, permissions and privacy labels.
const HOLIDAY_ALARM_POLICY = {
    "ja": [
        "アラームとカレンダー",
        "アラームと休日設定は端末に保存します。同期を許可すると、選んだカレンダーの予定名と日付を端末内で照合して平日・休日を判定します。予定名は当方のサーバーに送りません。同期をオフにすると今日以降の同期結果を解除します。過去分は残り、権限の取り消しだけでは直前の結果も残ります。",
        "天気予報と購入確認",
        "予報地域を手動で選ぶか、許可した場合は現在地から設定できます。現在地の取得には正確な位置情報を使う場合があります。予報取得のため、地域コード、予報地点の座標や格子番号などを気象情報提供元または当方の中継サーバーに送信します。Proの利用資格を確認するため、中継サーバーにGoogle Playの購入トークンまたはApp Storeの署名済み取引情報を送信する場合があります。",
        "YouTube API サービスを使用します。任意のGoogleアカウント連携では、読み取り専用の権限で登録チャンネルや再生リストを取得し、動画の選択に使います。アカウント名、選んだ再生対象、アプリ内の再生回数は端末に保存し、アクセストークンは永続保存しません。埋め込みプレーヤーはGoogleに再生リクエストや端末情報を送り、Cookieなどを利用する場合があります。",
        "設定の「YouTube連携」で連携を解除すると、連携情報と取り込んだチャンネル・再生リストを端末から削除します。手動登録した動画などは個別に削除できます。端末内のアプリデータはアプリの削除でも消去できます。Google側のアクセス権は以下からも取り消せます。",
        "Googleのアクセス権を管理",
        "Google プライバシー ポリシー"
    ],
    "en": [
        "Alarms and calendars",
        "Alarms and days off are stored on your device. With permission, the app matches event titles and dates in selected calendars on your device to identify workdays and days off. Titles are not sent to our servers. Turning off sync clears synced results from today onward. Revoking permission alone leaves the last results in place.",
        "Forecasts and purchases",
        "Choose an area or allow location access, which may be precise. Forecast providers or our relay receive an area code, forecast coordinates or grid ID. Our relay may receive a Google Play purchase token or signed App Store transaction to verify Pro access.",
        "We use YouTube API Services. Optional read-only Google access lets you select videos from subscriptions and playlists. The account name, selections and in-app play counts are stored locally. Access tokens are not saved to disk. The embedded player sends requests and device information to Google and may use cookies.",
        "Disconnect YouTube in settings to delete local link data and imported channels and playlists. Remove manual entries separately. Deleting the app removes local app data. You can also revoke Google access below.",
        "Manage Google account access",
        "Google Privacy Policy"
    ],
    "de": [
        "Wecker und Kalender",
        "Wecker und freie Tage bleiben auf dem Gerät. Mit deiner Erlaubnis gleicht die App Titel und Daten ausgewählter Termine lokal ab. Titel gehen nicht an unsere Server. Beim Abschalten der Synchronisierung werden Ergebnisse ab heute entfernt. Ein Entzug der Berechtigung allein löscht sie nicht.",
        "Wetter und Käufe",
        "Wähle einen Ort oder erlaube den ggf. genauen Standortzugriff. Wetterdienste oder unser Server erhalten Gebietscode, Vorhersagekoordinaten oder Rasterkennung. Zur Pro-Prüfung kann unser Server ein Google Play-Kauftoken oder eine signierte App Store-Transaktion erhalten.",
        "Über die YouTube API Services kannst du optional mit Lesezugriff Videos aus Abos und Playlists auswählen. Kontoname, Auswahl und Wiedergabezähler bleiben lokal. Zugriffstokens werden nicht dauerhaft gespeichert. Der Player sendet Anfragen und Gerätedaten an Google und kann Cookies nutzen.",
        "Trenne YouTube in den Einstellungen, um lokale Verknüpfungsdaten und importierte Kanäle und Playlists zu löschen. Manuelle Einträge lassen sich einzeln entfernen. Die Deinstallation löscht lokale App-Daten. Den Google-Zugriff kannst du auch hier widerrufen.",
        "Google-Zugriff verwalten",
        "Google-Datenschutzerklärung"
    ],
    "fr": [
        "Réveils et agenda",
        "Les réveils et jours de repos restent sur l’appareil. Avec votre accord, l’appli analyse localement les titres et dates des événements sélectionnés sans envoyer les titres à nos serveurs. Désactiver la synchronisation efface les résultats à partir d’aujourd’hui. Retirer l’autorisation ne les efface pas.",
        "Météo et achats",
        "Choisissez une zone ou autorisez la localisation, parfois précise. Les services météo ou notre relais reçoivent un code de zone, les coordonnées du point de prévision ou un identifiant de maille. Pour vérifier Pro, le relais peut recevoir un jeton d’achat Google Play ou une transaction signée de l’App Store.",
        "Les services API YouTube permettent, avec un accès facultatif en lecture seule, de choisir des vidéos parmi vos abonnements et playlists. Le nom du compte, les choix et les compteurs de lecture sont conservés localement, sans stockage permanent du jeton d’accès. Le lecteur envoie des requêtes et des données sur l’appareil à Google et peut utiliser des cookies.",
        "Déconnectez YouTube dans les réglages pour effacer les données de liaison, chaînes et playlists importées. Supprimez séparément les ajouts manuels. La suppression de l’appli efface les données locales. Vous pouvez aussi révoquer l’accès Google ci-dessous.",
        "Gérer les accès Google",
        "Règles de confidentialité de Google"
    ],
    "es-ES": [
        "Alarmas y calendario",
        "Las alarmas y los días libres se guardan en el dispositivo. Con tu permiso, la aplicación compara localmente los títulos y las fechas de los eventos de los calendarios elegidos. Los títulos no se envían a nuestros servidores. Desactivar la sincronización elimina los resultados desde hoy. Retirar el permiso no los borra.",
        "Tiempo y compras",
        "Elige una zona o permite el acceso a tu ubicación, que puede ser precisa. Los servicios meteorológicos o nuestro servidor reciben un código de zona, coordenadas de pronóstico o un identificador de cuadrícula. Para verificar Pro, el servidor puede recibir un token de compra de Google Play o una transacción firmada del App Store.",
        "Los servicios de la API de YouTube permiten elegir vídeos de tus suscripciones y listas con acceso opcional de solo lectura. El nombre de la cuenta, la selección y los recuentos se guardan localmente. No se almacena el token de acceso de forma permanente. El reproductor envía solicitudes y datos del dispositivo a Google y puede usar cookies.",
        "Desvincula YouTube en los ajustes para borrar los datos locales de conexión y los canales y listas importados. Borra las entradas manuales por separado. Desinstalar la aplicación elimina los datos locales. También puedes revocar el acceso aquí.",
        "Gestionar el acceso a Google",
        "Política de Privacidad de Google"
    ],
    "ko": [
        "알람과 캘린더",
        "알람과 쉬는 날은 기기에 저장합니다. 허용하면 선택한 캘린더의 일정 제목과 날짜를 기기에서 대조합니다. 제목은 당사 서버로 전송하지 않습니다. 동기화를 끄면 오늘부터의 동기화 결과가 삭제됩니다. 권한만 취소하면 기존 결과는 남습니다.",
        "날씨와 구매 확인",
        "지역을 선택하거나 위치 접근을 허용할 수 있습니다. 정확한 위치를 사용할 수 있으며 예보 기관이나 당사 중계 서버에 지역 코드, 예보 지점 좌표 또는 격자 번호를 보냅니다. Pro 확인을 위해 Google Play 구매 토큰 또는 App Store의 서명된 거래 정보를 중계 서버로 보낼 수 있습니다.",
        "YouTube API 서비스를 사용합니다. 선택적으로 읽기 권한을 허용하면 구독 채널과 재생목록에서 영상을 선택할 수 있습니다. 계정 이름, 선택 항목과 재생 횟수는 기기에 저장하며 액세스 토큰은 영구 저장하지 않습니다. 플레이어는 Google에 요청과 기기 정보를 전송하며 쿠키를 사용할 수 있습니다.",
        "설정에서 YouTube 연동을 해제하면 기기의 연동 정보와 가져온 채널 및 재생목록이 삭제됩니다. 직접 추가한 항목은 별도로 삭제하세요. 앱을 삭제하면 로컬 데이터가 삭제됩니다. 아래에서도 Google 접근 권한을 취소할 수 있습니다.",
        "Google 계정 접근 권한 관리",
        "Google 개인정보처리방침"
    ],
    "zh-CN": [
        "闹钟与日历",
        "闹钟和休息日保存在设备上。经你允许后，应用会在设备上核对所选日历的日程标题和日期，不会将标题发送到我们的服务器。关闭同步会清除从今天起的同步结果。仅撤销权限不会清除已有结果。",
        "天气与购买验证",
        "你可以手动选择地区，也可以允许应用使用当前位置（可能包括精确位置）。天气服务商或我们的中转服务器会收到地区代码、预报点坐标或网格编号。为验证 Pro 资格，中转服务器可能会收到 Google Play 购买令牌或 App Store 的已签名交易信息。",
        "本应用使用 YouTube API 服务。可选择授予只读权限，从订阅频道和播放列表中选择视频。账号名称、所选内容和应用内播放次数保存在设备上，访问令牌不会永久保存。播放器会向 Google 发送请求和设备信息，并可能使用 Cookie。",
        "在设置中解除 YouTube 关联即可删除本地关联信息和导入的频道与播放列表。手动添加的项目可单独删除。卸载应用可清除本地应用数据。你也可以在下方撤销 Google 授权。",
        "管理 Google 账号权限",
        "Google 隐私权政策"
    ],
    "zh-TW": [
        "鬧鐘與行事曆",
        "鬧鐘與休假日儲存在裝置上。經你允許後，App 會在裝置上比對所選行事曆的行程標題和日期，不會將標題傳送到我們的伺服器。關閉同步會清除今天起的同步結果。只撤銷權限不會清除現有結果。",
        "天氣與購買驗證",
        "你可以手動選擇地區，或允許 App 使用目前位置（可能包含精確位置）。氣象服務商或我們的中繼伺服器會收到地區代碼、預報點座標或網格編號。為驗證 Pro 資格，中繼伺服器可能會收到 Google Play 購買權杖或 App Store 已簽署的交易資訊。",
        "本 App 使用 YouTube API 服務。可選擇授予唯讀權限，從訂閱頻道與播放清單中挑選影片。帳戶名稱、所選項目及 App 內播放次數儲存在裝置上，不會永久儲存存取權杖。播放器會向 Google 傳送要求及裝置資訊，並可能使用 Cookie。",
        "在設定中解除 YouTube 連結即可刪除本機連結資訊和匯入的頻道及播放清單。手動新增的項目可個別刪除。刪除 App 可清除本機資料。你也可以在下方撤銷 Google 授權。",
        "管理 Google 帳戶存取權",
        "Google 隱私權政策"
    ],
    "id": [
        "Alarm dan kalender",
        "Alarm dan hari libur tersimpan di perangkat. Dengan izinmu, judul dan tanggal acara dicocokkan di perangkat tanpa mengirim judul ke server kami. Menonaktifkan sinkronisasi menghapus hasil mulai hari ini. Mencabut izin saja tidak menghapus hasil.",
        "Cuaca dan pembelian",
        "Pilih wilayah atau izinkan akses lokasi yang bisa akurat. Penyedia cuaca atau server kami menerima kode wilayah, koordinat prakiraan atau ID petak. Server dapat menerima token pembelian Google Play atau transaksi bertanda tangan dari App Store untuk memverifikasi Pro.",
        "Dengan izin baca opsional, Layanan API YouTube memungkinkan pemilihan video dari langganan dan playlist. Nama akun, pilihan dan jumlah pemutaran disimpan di perangkat. Token akses tidak disimpan permanen. Pemutar mengirim permintaan dan data perangkat ke Google serta dapat memakai cookie.",
        "Putuskan koneksi YouTube di setelan untuk menghapus data koneksi, channel dan playlist yang diimpor. Hapus entri manual secara terpisah. Menghapus aplikasi menghapus data lokal. Akses Google juga bisa dicabut di bawah ini.",
        "Kelola akses Google",
        "Kebijakan Privasi Google"
    ],
    "pt-BR": [
        "Alarmes e agenda",
        "Alarmes e folgas ficam no dispositivo. Com sua permissão, o app compara títulos e datas dos eventos localmente, sem enviar títulos aos nossos servidores. Desativar a sincronização apaga os resultados de hoje em diante. Revogar a permissão não os apaga.",
        "Previsão e compras",
        "Selecione uma região ou permita o acesso à localização, que pode ser precisa. Os serviços de previsão ou nosso servidor recebem o código da região, coordenadas da previsão ou o identificador da célula. Para validar o Pro, o servidor pode receber o token de compra do Google Play ou a transação assinada da App Store.",
        "Com acesso opcional de leitura, os serviços da API do YouTube permitem selecionar vídeos de inscrições e playlists. Nome da conta, escolhas e contagens de reprodução ficam no dispositivo. O token de acesso não é salvo de forma permanente. O player envia solicitações e dados do dispositivo ao Google e pode usar cookies.",
        "Desconecte o YouTube nas configurações para apagar dados de conexão, canais e playlists importados. Remova itens manuais separadamente. Desinstalar o app apaga os dados locais. Você também pode revogar o acesso abaixo.",
        "Gerenciar o acesso ao Google",
        "Política de Privacidade do Google"
    ],
    "it": [
        "Sveglie e calendario",
        "Sveglie e giorni di riposo restano sul dispositivo. Con il tuo consenso, l’app confronta localmente date e titoli degli eventi senza inviare i titoli ai nostri server. Disattivare la sincronizzazione elimina i risultati da oggi in poi. La sola revoca del permesso non li elimina.",
        "Meteo e acquisti",
        "Scegli una zona o consenti l’accesso alla posizione, anche precisa. I servizi meteo o il nostro server ricevono il codice della zona, le coordinate di previsione o il codice della cella. Per verificare Pro il server può ricevere un token di acquisto Google Play o una transazione firmata dell’App Store.",
        "I servizi API di YouTube consentono di scegliere video da iscrizioni e playlist con accesso facoltativo in sola lettura. Nome dell’account, selezioni e conteggi delle riproduzioni restano sul dispositivo. Il token di accesso non viene salvato in modo permanente. Il player invia richieste e dati del dispositivo a Google e può usare cookie.",
        "Scollega YouTube nelle impostazioni per eliminare i dati di collegamento, i canali e le playlist importati. Rimuovi a parte le voci manuali. Disinstallare l’app elimina i dati locali. Puoi anche revocare l’accesso qui sotto.",
        "Gestisci gli accessi a Google",
        "Norme sulla privacy di Google"
    ],
    "pl": [
        "Budzik i kalendarz",
        "Alarmy i dni wolne są zapisane na urządzeniu. Za Twoją zgodą aplikacja porównuje daty i tytuły wydarzeń lokalnie, bez przesyłania tytułów na nasze serwery. Wyłączenie synchronizacji usuwa wyniki od dziś. Samo cofnięcie uprawnień ich nie usuwa.",
        "Pogoda i zakupy",
        "Wybierz obszar lub zezwól na dostęp do lokalizacji, także dokładnej. Dostawcy prognoz lub nasz serwer otrzymują kod regionu, współrzędne punktu prognozy lub numer komórki siatki. Do weryfikacji Pro serwer może otrzymać token zakupu Google Play lub podpisaną transakcję App Store.",
        "Usługi API YouTube umożliwiają wybór filmów z subskrypcji i playlist po przyznaniu opcjonalnego dostępu do odczytu. Nazwa konta, wybór i liczba odtworzeń pozostają na urządzeniu. Token dostępu nie jest trwale zapisywany. Odtwarzacz wysyła zapytania i dane urządzenia do Google i może używać plików cookie.",
        "Odłącz YouTube w ustawieniach, aby usunąć dane połączenia oraz importowane kanały i playlisty. Ręczne wpisy usuń osobno. Odinstalowanie aplikacji usuwa dane lokalne. Dostęp możesz też cofnąć poniżej.",
        "Zarządzaj dostępem do konta Google",
        "Polityka prywatności Google"
    ],
    "ru": [
        "Будильники и календарь",
        "Будильники и выходные хранятся на устройстве. С вашего разрешения приложение сверяет даты и названия событий на устройстве, не отправляя названия на наши серверы. Отключение синхронизации удаляет результаты с сегодняшнего дня. Отзыв разрешения сам по себе их не удаляет.",
        "Прогноз и покупки",
        "Выберите район или разрешите доступ к местоположению, в том числе точному. Служба погоды или наш сервер получает код района, координаты точки прогноза или номер ячейки. Для проверки Pro сервер может получить токен покупки Google Play или подписанную транзакцию App Store.",
        "Сервисы API YouTube позволяют выбирать видео из подписок и плейлистов с вашего разрешения на чтение. Имя аккаунта, выбор и счётчики просмотров хранятся на устройстве. Токен доступа не сохраняется на диске. Проигрыватель отправляет запросы и данные устройства в Google и может использовать файлы cookie.",
        "Отключите YouTube в настройках, чтобы удалить данные связи, импортированные каналы и плейлисты. Добавленные вручную записи удаляются отдельно. Удаление приложения стирает локальные данные. Отозвать доступ можно и по ссылке ниже.",
        "Управление доступом к аккаунту Google",
        "Политика конфиденциальности Google"
    ],
    "tr": [
        "Alarmlar ve takvim",
        "Alarmlar ve tatiller cihazda saklanır. İzninle etkinlik başlıkları ve tarihleri cihazda karşılaştırılır. Başlıklar sunucumuza gönderilmez. Eşitleme kapatıldığında bugünden itibaren geçerli sonuçlar silinir. Yalnızca izni kaldırmak sonuçları silmez.",
        "Hava durumu ve satın alma",
        "Bölge seçebilir veya hassas konum dahil konum erişimine izin verebilirsin. Hava durumu sağlayıcıları veya sunucumuz bölge kodu, tahmin noktası koordinatları ya da hücre numarası alır. Pro doğrulaması için sunucumuz Google Play satın alma jetonunu veya imzalı App Store işlem verilerini alabilir.",
        "YouTube API Hizmetleri, isteğe bağlı salt okuma izniyle aboneliklerden ve oynatma listelerinden video seçmeni sağlar. Hesap adı, seçimler ve oynatma sayıları cihazda saklanır. Erişim jetonu kalıcı olarak kaydedilmez. Oynatıcı Google’a istek ve cihaz bilgisi gönderir, çerez kullanabilir.",
        "Bağlantı verilerini, içe aktarılan kanalları ve listeleri silmek için ayarlardan YouTube bağlantısını kes. Elle eklenenleri ayrıca sil. Uygulamayı kaldırmak yerel verileri siler. Erişimi aşağıdan da iptal edebilirsin.",
        "Google hesabına erişimi yönet",
        "Google Gizlilik Politikası"
    ],
    "nl": [
        "Wekkers en agenda",
        "Wekkers en vrije dagen staan op je apparaat. Met toestemming vergelijkt de app titels en datums van afspraken lokaal. Titels gaan niet naar onze servers. Als je synchronisatie uitschakelt, worden resultaten vanaf vandaag gewist. Alleen de toestemming intrekken wist ze niet.",
        "Weer en aankopen",
        "Kies een regio of geef toegang tot je locatie, die nauwkeurig kan zijn. Weerdiensten of onze server ontvangen een regiocode, coördinaten van het voorspellingspunt of een rastercode. Voor controle van Pro kan onze server een Google Play-aankooptoken of een ondertekende App Store-transactie ontvangen.",
        "Via YouTube API Services kun je met optionele leestoegang video's uit abonnementen en afspeellijsten kiezen. Accountnaam, keuzes en afspeeltellingen staan lokaal. Het toegangstoken wordt niet permanent opgeslagen. De speler stuurt verzoeken en apparaatgegevens naar Google en kan cookies gebruiken.",
        "Ontkoppel YouTube in de instellingen om koppelingsgegevens en geïmporteerde kanalen en lijsten te wissen. Verwijder handmatige invoer apart. Als je de app verwijdert, wis je de lokale gegevens. Je kunt de toegang ook hieronder intrekken.",
        "Google-toegang beheren",
        "Privacybeleid van Google"
    ],
    "ar": [
        "المنبّهات والتقويم",
        "تُحفظ المنبّهات وأيام الراحة على الجهاز. بإذنك، يقارن التطبيق عناوين الأحداث وتواريخها محليًا دون إرسال العناوين إلى خوادمنا. يؤدي تعطيل المزامنة إلى حذف النتائج من اليوم فصاعدًا، ولا يؤدي سحب الإذن وحده إلى حذفها.",
        "الطقس والمشتريات",
        "اختر منطقة أو اسمح بالوصول إلى موقعك الذي قد يكون دقيقًا. يتلقى مزوّد الطقس أو خادمنا رمز المنطقة أو إحداثيات نقطة التوقع أو رقم الخلية. للتحقق من اشتراك Pro قد يتلقى خادمنا رمز شراء Google Play أو معاملة موقّعة من App Store.",
        "تتيح خدمات YouTube API اختيار مقاطع من الاشتراكات وقوائم التشغيل بإذن اختياري للقراءة فقط. يُحفظ اسم الحساب والاختيارات وعدد مرات التشغيل على الجهاز ولا يُحفظ رمز الوصول بشكل دائم. يرسل المشغّل طلبات وبيانات الجهاز إلى Google وقد يستخدم ملفات تعريف الارتباط.",
        "افصل YouTube في الإعدادات لحذف بيانات الربط والقنوات والقوائم المستوردة. احذف الإدخالات اليدوية بشكل منفصل. يزيل حذف التطبيق بياناته المحلية. يمكنك أيضًا إلغاء الوصول أدناه.",
        "إدارة الوصول إلى حساب Google",
        "سياسة خصوصية Google"
    ],
    "hi": [
        "अलार्म और कैलेंडर",
        "अलार्म और छुट्टियाँ डिवाइस पर सेव होते हैं। आपकी अनुमति से ऐप इवेंट के शीर्षक और तारीखें डिवाइस पर मिलाता है। शीर्षक हमारे सर्वर पर नहीं भेजे जाते। सिंक बंद करने से आज से आगे के नतीजे हटते हैं। सिर्फ़ अनुमति वापस लेने से नतीजे नहीं हटते।",
        "मौसम और खरीदारी",
        "इलाका चुनें या लोकेशन की अनुमति दें। सटीक लोकेशन का इस्तेमाल हो सकता है। मौसम सेवा या हमारे सर्वर को इलाके का कोड, पूर्वानुमान की जगह के निर्देशांक या ग्रिड नंबर मिलता है। Pro की जाँच के लिए सर्वर को Google Play का खरीद टोकन या App Store का हस्ताक्षरित लेनदेन मिल सकता है।",
        "YouTube API सेवाओं में पढ़ने की वैकल्पिक अनुमति देकर आप सदस्यताओं और प्लेलिस्ट से वीडियो चुन सकते हैं। खाते का नाम, चयन और वीडियो चलने की संख्या डिवाइस पर सेव होते हैं। ऐक्सेस टोकन स्थायी रूप से सेव नहीं होता। प्लेयर Google को अनुरोध और डिवाइस की जानकारी भेजता है और कुकी इस्तेमाल कर सकता है।",
        "सेटिंग में YouTube का लिंक हटाने पर लिंक की जानकारी और इंपोर्ट किए गए चैनल और प्लेलिस्ट हट जाते हैं। खुद जोड़ी गई एंट्री अलग से हटाएँ। ऐप हटाने से स्थानीय डेटा हटता है। नीचे भी ऐक्सेस रद्द कर सकते हैं।",
        "Google खाते का ऐक्सेस मैनेज करें",
        "Google निजता नीति"
    ],
    "vi": [
        "Báo thức và lịch",
        "Báo thức và ngày nghỉ được lưu trên thiết bị. Khi được phép, ứng dụng đối chiếu tiêu đề và ngày của sự kiện ngay trên thiết bị mà không gửi tiêu đề đến máy chủ của chúng tôi. Tắt đồng bộ sẽ xóa kết quả từ hôm nay trở đi. Chỉ thu hồi quyền sẽ không xóa kết quả.",
        "Thời tiết và giao dịch",
        "Chọn khu vực hoặc cho phép truy cập vị trí, kể cả vị trí chính xác. Dịch vụ thời tiết hoặc máy chủ của chúng tôi nhận mã vùng, tọa độ điểm dự báo hoặc mã ô lưới. Để xác minh Pro, máy chủ có thể nhận mã mua hàng Google Play hoặc giao dịch có chữ ký của App Store.",
        "Dịch vụ API YouTube cho phép chọn video từ kênh đã đăng ký và danh sách phát khi bạn cấp quyền chỉ đọc. Tên tài khoản, lựa chọn và số lần phát được lưu trên thiết bị. Mã truy cập không được lưu lâu dài. Trình phát gửi yêu cầu và dữ liệu thiết bị cho Google và có thể dùng cookie.",
        "Ngắt liên kết YouTube trong cài đặt để xóa thông tin liên kết cùng các kênh và danh sách đã nhập. Xóa riêng các mục thêm thủ công. Gỡ ứng dụng sẽ xóa dữ liệu cục bộ. Bạn cũng có thể thu hồi quyền bên dưới.",
        "Quản lý quyền truy cập Google",
        "Chính sách quyền riêng tư của Google"
    ],
    "th": [
        "นาฬิกาปลุกและปฏิทิน",
        "ข้อมูลการปลุกและวันหยุดเก็บไว้ในอุปกรณ์ เมื่อได้รับอนุญาต แอปจะเทียบชื่อและวันที่ของกิจกรรมในอุปกรณ์โดยไม่ส่งชื่อไปยังเซิร์ฟเวอร์ของเรา การปิดซิงค์จะลบผลตั้งแต่วันนี้เป็นต้นไป การถอนสิทธิ์เพียงอย่างเดียวจะไม่ลบผลเดิม",
        "สภาพอากาศและการซื้อ",
        "เลือกพื้นที่หรืออนุญาตให้ใช้ตำแหน่งซึ่งอาจเป็นตำแหน่งที่แม่นยำ ผู้ให้บริการพยากรณ์หรือเซิร์ฟเวอร์ของเราจะได้รับรหัสพื้นที่ พิกัดจุดพยากรณ์ หรือหมายเลขช่องตาราง เซิร์ฟเวอร์อาจได้รับโทเค็นการซื้อ Google Play หรือข้อมูลธุรกรรมที่ลงนามจาก App Store เพื่อตรวจสอบสิทธิ์ Pro",
        "บริการ YouTube API ช่วยให้เลือกวิดีโอจากช่องที่ติดตามและเพลย์ลิสต์ได้เมื่อให้สิทธิ์อ่านอย่างเดียวตามสมัครใจ ชื่อบัญชี รายการที่เลือก และจำนวนครั้งที่เล่นจะเก็บในอุปกรณ์ ไม่เก็บโทเค็นการเข้าถึงถาวร โปรแกรมเล่นส่งคำขอและข้อมูลอุปกรณ์ไปยัง Google และอาจใช้คุกกี้",
        "ยกเลิกการเชื่อมโยง YouTube ในการตั้งค่าเพื่อลบข้อมูลการเชื่อมโยง ช่องและเพลย์ลิสต์ที่นำเข้า ลบรายการที่เพิ่มเองแยกได้ การลบแอปจะลบข้อมูลในเครื่อง คุณถอนสิทธิ์ได้จากลิงก์ด้านล่างด้วย",
        "จัดการสิทธิ์เข้าถึงบัญชี Google",
        "นโยบายความเป็นส่วนตัวของ Google"
    ],
    "cs": [
        "Budíky a kalendář",
        "Budíky a dny volna se ukládají v zařízení. S vaším svolením aplikace porovnává názvy a data událostí v zařízení. Názvy se neposílají na naše servery. Vypnutím synchronizace smažete výsledky ode dneška. Samotné odebrání oprávnění je nesmaže.",
        "Počasí a nákupy",
        "Zvolte oblast nebo povolte přístup k poloze, která může být přesná. Poskytovatel předpovědi nebo náš server obdrží kód oblasti, souřadnice bodu předpovědi nebo číslo buňky. K ověření Pro může server získat token nákupu Google Play nebo podepsanou transakci App Store.",
        "Služby YouTube API umožňují s volitelným oprávněním ke čtení vybírat videa z odběrů a seznamů videí. Název účtu, výběr a počty přehrání se ukládají v zařízení. Přístupový token se trvale neukládá. Přehrávač odesílá požadavky a údaje o zařízení společnosti Google a může používat soubory cookie.",
        "Odpojením YouTube v nastavení odstraníte místní údaje o propojení i importované kanály a seznamy. Ruční položky smažte zvlášť. Odinstalování aplikace smaže místní data. Přístup můžete odvolat také níže.",
        "Správa přístupu k účtu Google",
        "Zásady ochrany soukromí Google"
    ],
    "es-419": [
        "Alarmas y calendario",
        "Las alarmas y los días libres se guardan en el dispositivo. Con tu permiso, la aplicación compara localmente los títulos y las fechas de los eventos de los calendarios elegidos. Los títulos no se envían a nuestros servidores. Desactivar la sincronización elimina los resultados desde hoy. Retirar el permiso no los borra.",
        "Tiempo y compras",
        "Elige una zona o permite el acceso a tu ubicación, que puede ser precisa. Los servicios meteorológicos o nuestro servidor reciben un código de zona, coordenadas de pronóstico o un identificador de cuadrícula. Para verificar Pro, el servidor puede recibir un token de compra de Google Play o una transacción firmada del App Store.",
        "Los servicios de la API de YouTube permiten elegir videos de tus suscripciones y listas con acceso opcional de solo lectura. El nombre de la cuenta, la selección y los recuentos se guardan localmente. No se almacena el token de acceso de forma permanente. El reproductor envía solicitudes y datos del dispositivo a Google y puede usar cookies.",
        "Desvincula YouTube en los configuración para borrar los datos locales de conexión y los canales y listas importados. Borra las entradas manuales por separado. Desinstalar la aplicación elimina los datos locales. También puedes revocar el acceso aquí.",
        "Administrar el acceso a Google",
        "Política de Privacidad de Google"
    ]
};

function holidayAlarmPolicy(language) {
    const names = APPS.find(app => app.id === "holiday-alarm").name;
    const [calendar, events, weather, forecast, youtube, removal, permissions, privacy] =
        HOLIDAY_ALARM_POLICY[language] || HOLIDAY_ALARM_POLICY.en;
    return {
        id: "holiday-alarm",
        title: names[language] || names.en,
        items: [
            {title: calendar, text: events},
            {title: weather, text: forecast},
            {title: "YouTube (Android)", text: youtube,
             link: {url: "https://policies.google.com/privacy", language, label: privacy}},
            {title: "YouTube / Google", text: removal,
             link: {url: "https://security.google.com/settings/security/permissions", language, label: permissions}}
        ]
    };
}
