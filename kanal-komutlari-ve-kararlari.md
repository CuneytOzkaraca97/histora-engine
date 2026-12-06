# Tarih ve Finans Kanalları — Komutlar ve Kararlar

Kanallar: **Histora Originals** (tarih, @HistoraOriginals) ve **Penny Professor** (finans, @MoneyFinanceBeans).
Hazırlanma tarihi: 2026-12-06. Kaynak: şu ana kadarki tüm konuşmalarda verdiğin komutlar ve kararlar (tarih sırasıyla).

---

## 1. Genel çalışma kuralları

- Cevaplar Türkçe; teknik terimler İngilizce kalır.
- İş akışı: önce konuş, onayından sonra uygula; planlanan işlemler madde madde özetlenir.
- "Yap" demeden prompt değiştirilmez, video başlatılmaz.
- Üretim geceleri sen yokken, onay beklemeden çalışır; sabahları videoları izler ve **YouTube'a kendin yüklersin**.
- Günde 1 yükleme. Takılan videolar silinmez, yeniden yüklenmez.
- Her video için 48 saat sonra kontrol: kanal analizi işindeki "Run now" butonu.
- Kanal analizi (Studio) tarayıcı üzerinden, butonla tetiklenir.
- Tüm video üretim girdilerinin tek bir .md'de toplanması istendi (yalnız Histora, Penny Professor, VızVız); repo'daki histora-3d/CLAUDE.md ile birleşecek, GitHub'a sen yüklersin.
- Çalışan sistem değiştirilmez; arkadaşın için ayrı bir export (zip: engine, prompts, templates, guide) istendi, kendi repo'na dokunulmaz.

## 2. Zamanlanmış işler (Europe/Istanbul)

| İş | Gün / saat | Ne üretir |
|---|---|---|
| Slot 3 (tarih Short) | tek günler 02:00 | 25–35 sn dikey Short |
| Slot 5 (tarih video) | tek günler 02:00 | Yatay 16:9, ~3 dk büyük olaylar videosu + 2 türev Short |
| Finans Short | çift günler 02:00 | Penny Professor Short, 30–40 sn, 80–105 kelime |
| Finans Konu serisi | çift günler 02:07 | Kavram serisi Short, 30–40 sn |
| Yeni ses paketi | her gün 05:13 | 8 hazır take-1 sesten her gece 1 video |
| Kanal analizi | manuel | Studio analizi |
| VızVız, Slot 2, Slot 4 | durduruldu / pasif | — |

Ses paketi sırası: P1, P2, P3, P4, P5, H1, H2, H5 (Napoleon H3 hariç).

## 3. Histora Originals — kararlar

- Kanal adı History Beans → **Histora Originals** oldu; İngilizce, global kitle, mascot profil resmi. İlk video Emu War 1932.
- Kanal sanatı tek bir videonun temasına bağlı olmaz; tarih ikonu profil resmi, farklı çağlardan karakterlerle banner; göz yormayan renkler.
- Thumbnail: zengin sahne, her videoda aynı yerleşim; karakter ve mekan konuya göre değişir. Atatürk, Napoleon gibi şahıslar kişiye özgü karikatür.
- Tüm videolar **3D** (kendi cartoon-short-kit'in), her konu için yepyeni 3D dünya.
- ElevenLabs ücretli plana geçildi; sesleme gece boyunca Claude tarafından yapılır.
- Kanal analizindeki hook/retention tavsiyelerine göre gece işleri güncellenir.
- **2026-11-26:** Story-mode deneyi (kids hariç tüm kanallar, 3D kalır). Slot 5: 60–75 sn (ilk run Atatürk videosu). Slot 3 kontrol olarak kısa kalır. ~7 gün sonra karşılaştırma.
- **2026-11-26:** Atatürk görünümü onaylandı: sarı saç, kalın kaş, döneme uygun kıyafet; gözlerin çevresinde mavi renklendirme **olmayacak**. Drive patch ile uygulanıyor; patch'in repo'da kalıcı olması istendi (GitHub push erişimi henüz verilmedi).
- **2026-11-27:** Slot 5 = 3 dk büyük olaylar serisi (önce Amerikan İç Savaşı, sonra Kurtuluş Savaşı). Loop kuralı (son sahne = ilk sahne) tüm Shorts işlerinde.
- **2026-11-27:** Slot 6 (çift günler 02:07) eklendi; sonra finans konu serisine dönüştü.
- **2026-11-28:** Slot 5/6 normal **yatay 16:9** (1920x1080), ~3 dk; bunlarda loop kuralı iptal, hook kuralları duruyor. Yatay render olmazsa dikeye düş.
- **2026-11-28:** Üretim bölümü: kanal başına 1 Short + 1 video; her videodan en az 2 türev Short (videoya referans verir).
- **2026-11-28:** Onaylanan slot haritası: tarih = Slot 3 Short + Slot 5 video (tek günler); finans = Short işi + eski Slot 6 finans videosu (çift günler).
- **2026-12-01:** **Adrian** sesi Histora'da kullanılacak. 8 fikirlik partide senin verdiğin take-1 mp3'ler gece gece 1 video olarak kullanılır, yeni ses kredisi harcanmaz. Tüm işlerde değişken ses tonları.
- **2026-12-03:** Tarih kanalı için 2D test: 5 video (haritada fetihler ve savaşlar, sınır geçen askerler), farklı konu ve tür, yüklemeden önce incelenecek; ElevenLabs kredisi kullanılabilir.

## 4. Penny Professor — kararlar

- Basit finansı canlı gerçek olaylarla anlatır; hook ilk 3 cümlede, açılışta dikkat çekici klip. Referans kanal: UCLAQIfDZqfw4WbLcSvqi6jA. İlk fikir: Mansa Musa.
- Ad **Penny Professor**, kullanıcı adı **MoneyFinanceBeans**. Marka: gözlüklü madeni para maskot, lacivert/altın palet, Luckiest Guy/Bangers fontlar, slogan "Money, explained like a story." Açıklama eğlenceli, kişisel bilgisiz. "Gerçek, özenle yönetilen kanal" detaylarını sen halledersin; video/içerik üretimi Claude'un işi.
- **25.11:** Finans çift günlerde, Histora tek günlerde. Histora ile aynı 3D çizgi film stili. Kanal başına ayrı Drive klasörü, videolar sana doğrudan gönderilir.
- **2026-11-26:** Story-mode testi (90–110 sn, 3D).
- **2026-11-27:** Model olarak ~12 dk finans kavramları videosu ve ~20 dk "Dubai neden zengin" videosu yükledin. Son sahne açılışla eşleşip loop yapar. 10 temel kavram, geceye 1 tane: Taxes, Banks, Interest, Inflation, Recessions, Credit Scores, Currency, Investing, Value, Time.
- **2026-12-01:** Ses **Jason**. Finans tamamen dikey Short'a çevrildi (ortalama 35–50 sn); **2026-12-02** ile 30–40 sn. Aylık ElevenLabs kredisinin ay sonu bitme endişesi soruldu.

## 5. Ortak üretim kuralları (iki kanal)

- **Sesler:** Jason (Penny, voice_id `FmtiHEcHpocK7YiZwa46`), Adrian (Histora, voice_id `eQ3CIG9xw3bKocVQVkg2`), model eleven_v4. Eski ses `8Ln42OXYupYsag45MAUy` (Jay Wayne) **asla** kullanılmaz.
- **Ton etiketleri:** intense, flatly, building excitement, pause, warmly; 1 take, onay beklemeden; kredi tahmini Türkçe özette; Short'ların son cümlesi "…" ile biter (loop). MP3'ler Drive tarih klasörünün audio/ alt klasörüne `<KOD>_<Konu>_<Ses>_take1.mp3` adıyla.
- **NO WHISPERING (2026-12-05):** Fısıldama seni rahatsız ediyor. Yeni videolarda `[whispers]` yerine `[cautiously]` + "…" noktalama. 8 hazır ses olduğu gibi kalır. 4 ses işine (Slot 3, Slot 5, Finans Short, Finans Konu) işlendi.
- **TITLE RULES v2 (2026-12-05):** "A vs. B: gizli fark" merak başlıkları, cevabı vermez. Örnek: "Cleopatra vs. The Pyramids: A time gap you won't believe #history #shorts #ancientegypt". 60 karaktere kadar + 2–3 hashtag; "you won't believe" serbest; bir CAPS anahtar kelime thumbnail ile eşleşir; her gece 5 aday lint'ten geçer; ana yatay Slot 5 videosunda #shorts kullanılmaz. 5 video işinin hepsinde canlı. Henüz A/B kanıtı yok.
- **HOOK PLAN v2:** Problem/soru açılışı, ~5 sn "sonunu inanamayacaksın" vaadi, sonda çarpıcı kapanış, enerjik ilk bölüm. Hook türü gün mod 3: 1 curiosity gap, 2 myth-bust, 0 sayı/şok. Aynı konuda A/B yok.
- **LOOP RULE:** Son sahne = ilk sahne (Shorts). Yatay videolarda yok.
- **Hook skoru ve başlık lint:** youtube-agent-skill pinned commit `a2feb2104981a375ffd4f87ee04f4f5344ac43c6`; yalnız hookscore.py ve title.py çalışır.
- **YT-SCRIPT METHOD:** Tüm video üretimlerinde youtube-agent:yt-script skill'i.
- **LESSONS 2026-12-02**, **VOICE v3 / TONE VARIETY (2026-12-01)**, **EXPERIMENT / MECHANICS** blokları promptlarda duruyor.
- **Tek seferlik öncelikli işler:** Slot 3 → Tiryaki Hasan Paşa / Kanije; Finans Short → "500 IQ 1929 crash".

## 6. Açık konular

- Napoleon 1 Aralık s5 satırı hâlâ "calisiyor" / doğrulanmadı.
- 2 Aralık fs/fc ve 2–3 Aralık ys satırları takvimde kayıtsız.
- Atatürk patch'inin repo'da kalıcı olması (GitHub push erişimi gerekiyor).
- Birkaç gün sonra başlık performansı karşılaştırması (isteğe bağlı).
- Gece işlerinden ElevenLabs adımlarını kalıcı kaldırma teklifi: "kalıcı yap" demeni bekliyor.
- 2D tarih testi videolarının incelenmesi.

## 7. VızVız Dostlar (çocuk kanalı) — kısaca

2026-11-27'de durduruldu, başka işlem yok. Slotu Histora'ya geçti. Bu dosyanın kapsamı dışında.
