# Toast & Arkadaşları — Tam Video Üretim Rehberi (Beluga Referans Standardı)

Bu doküman, bu proje boyunca alınan **tüm yaratıcı, görsel, işitsel ve teknik kararları**, hazır **asset/karakter/ses envanterini** ve **birebir Beluga referans standardını** içerir. Yeni bir sohbette sadece bu dosyayı göstererek aynı kalitede yeni videoları tek seferde ürettirebilirsin.

---

## 1. Proje Dizini ve Mevcut Çalışmalar

- **Ana Çalışma Klasörü:** `C:\Users\Gaming\.gemini\antigravity\scratch\tost-youtube-test\`
- **Üretilen Videolar ve Referans Scriptler:**
  1. **Video 1 (HackerDog / $500 / DogFlix):** `output/fikir2_test_video_v8.mp4` (`render_video_v8.py`)
  2. **Video 2 (MamaToast Discord'a Girerse):** `output/video2_mom_discord.mp4` (`render_video2_mom.py`)
  3. **Video 3 (90 Saniyelik Matematik Sınavı / Mr. Woof — En Güncel Beluga Standardı):** `output/video3_math_test.mp4` (`render_video3_math_test.py`)

---

## 2. Karakter Kadrosu, Renkler ve Özel Ses Efektleri

**Kural:** Her karakterin **kendine özel mesaj sesi** olmalıdır; böylece izleyici sadece sesten bile kimin konuştuğunu anlar.

| Karakter | Rol | İsim Rengi (RGB / Hex) | Avatar Dosyası (`assets/`) | Özel Mesaj SFX (`assets/sfx/`) |
|---|---|---|---|---|
| **Toast** | Ana karakter (saf, heyecanlı pug) | `(255, 255, 255)` `#ffffff` | `tost_avatar.jpg` | `toast_pop.wav` |
| **HackerDog** | Sakin, troll, zeki Doberman | `(237, 66, 69)` `#ed4245` | `hacker_avatar.jpg` | `hacker_pop.wav` |
| **Nugget** | Saf/komik oyuncu Shiba Inu | `(87, 242, 135)` `#57f287` | `nugget_avatar.jpg` | `nugget_pop.wav` |
| **MamaToast** | Toast'un annesi (gözlüklü/incili pug) | `(235, 69, 158)` `#eb459e` | `mama_toast_avatar.jpg` | `msg_pop.wav` |
| **Mr. Woof** | Sert öğretmen (Alman Kurdu) | `(250, 166, 26)` `#faa61a` | `mr_woof_avatar.jpg` | `woof_pop.wav` |

---

## 3. Hazır Görsel, Meme ve Ses Envanteri

- **Hazır Meme / Sahne Görselleri (`assets/`):**
  - `toast_meme.jpg` (kahvaltıda pug)
  - `baby_toast_bath.jpg` (küvette kafasında sarı ördekle bebek Toast)
  - `shocked_pug_meme.jpg` (gece laptop başında şok olmuş Toast)
  - `laughing_shiba_meme.jpg` (oyuncu koltuğunda kahkaha atan Nugget)
- **Hazır Meme Video Klipleri (`assets/memes/`):**
  - `hackerman.mp4`, `rock_eyebrow.mp4` (sadece kaş kaldırma kesiti), `minion_what.mp4`, `few_moments.mp4`, `explosion.mp4`
- **Hazır Ses & Müzikler (`assets/sfx/`):**
  - **BGM:** `bgm_tense.wav` (gerilim), `bgm_wholesome.wav` (duygusal/iyi niyet)
  - **SFX:** `discord_join.wav`, `discord_leave.wav`, `vine_boom.wav`, `error_beep.wav`, `success_chime.wav`, `typing_normal.wav`, `typing_aggressive.wav`

---

## 4. Hikaye, Kurgu ve Tempo Kuralları

- **Doğrudan Discord İle Hızlı Hook (İlk 2–3 Saniye):**
  - Video yavaş statik bir sahneyle açılmaz; doğrudan Discord'dan merak uyandıran / panik yaratan mesajlarla girilir (örn. *"NUGGET / QUICK / what is 7 x 8"* → *"I'm in the math test."* → ardından 1.7s sınıf sahnesi).
- **Basit ve Evrensel Mizah:** Herkesin ilk bakışta anlayacağı basit espriler; durduk yere sinirlenen karakterler yok.
- **Toast'un Yazım Tarzı:** Uzun tek cümle yerine heyecanlı ergen gibi kısa ve art arda (`pat pat pat`) satırlar.
- **Zaman Akışı:** Saat asla sabit kalmaz, PM formatında dakikalar ilerler (`1:57 PM` → `2:05 PM`).
- **Özel Sahne Mekanikleri:**
  - **Kişi Listesi (`online_list`):** Giriş/çıkış öncesi mevcut kullanıcılar görünür, sonra `discord_join` / `discord_leave` sesiyle kişi eklenir veya düşer.
  - **31 Üye Dropdown (`members_dropdown`):** İmleç linkin üzerine gelir ve tıklar → ~1.5 saniye okunaklı hızda köpek listesi kaydırılır → sürpriz isim (örn. `Mr. Woof`) görünce kırmızı çerçeve + zoom + `boom` SFX.
  - **Kapanış Ekranı (`cliffhanger`):** `TO BE CONTINUED...` + büyük `Subscribe for Part 2` yazısı **en az 5–6 saniye** ekranda kalır.

---

## 5. Beluga Referans Görsel ve Süre Standartları

### A. Görsel & Tipografi (1280x720, 30 FPS)
- **Şerit Düzeni:** Saf siyah arka plan (`#000000`) üzerinde dikey ortalanmış Discord şeridi (`#36393f`).
- **Büyük & Okunabilir Fontlar (`Segoe UI`):**
  - `FONT_MSG = 76px` (satır yüksekliği `92px`, tüm mesajlarda tek tip font — büyük harf olsa bile değişmez)
  - `FONT_NAME = 54px Bold`
  - `FONT_TIME = 34px`
  - `AVATAR = 172px` (`x_av = 36`, `x_tx = 232` — şerit neredeyse tam genişlikte)
  - `FONT_EMOJI_44 = 68px` (metin içi), `FONT_EMOJI_BIG = 104px` (tek başına alt satırda büyük emoji, `seguiemj.ttf`, `embedded_color=True`)
- **Taşma Koruması:** Tek bir mesaj grubunda en fazla **5 satır** gösterilir; 5'i aşarsa üstten kaydırılır veya 2 ayrı `say()` grubuna bölünür.

### B. Akıllı Beluga Süre Formülü
Her chat/UI sahnesi `0.75x` ölçekli akar (meme klipleri/görselleri ve kısa hook sahneleri orijinal hızda kalır). Ayrıca her `strip` satırında:
```python
chars = len(new_line.replace(" ", ""))
smart_dur = max(1.35, chars * 0.115 + (0.65 if is_last else 0.0))
sc.duration = round(max(sc.duration, smart_dur), 2)
```
- **Minimum satır süresi:** `1.35 sn` (`ok`, `W` gibi kısa kelimeler asla gözden kaçmaz).
- **Uzun cümle garantisi:** `115 ms/harf` + konuşmacı değişiminde `+0.65 sn` nefes payı.

---

## 6. Teknik Kurallar (Kaçınılması Gereken Hatalar)

1. **UTF-8 Emoji Koruması:** Python dosyaları mutlaka UTF-8 olarak yazılmalı/düzenlenmelidir (`😉`, `❤️`, `😭`, `💀`). PowerShell `Get-Content` / `Set-Content` varsayılan encoding ile emojileri bozar.
2. **YouTube Paketleme:** Her yeni video için `toast_youtube_metadata.md` formatında 5 merak uyandıran başlık, 2–3 satırlık description, 500 karakter sınırına uygun etiketler ve sade/yüksek kontrastlı 1280x720 thumbnail üretilir.

---

## 7. Onaylanmış Sıradaki 5 Video Fikri

1. **The 3 AM Group Project:** Sunuma 1 saat kala Toast slaytların yerine yanlışlıkla kendi utandırıcı fotoğraf/notlarını koyar, Mr. Woof canlı izlerken panik başlar.
2. **Free Discord Nitro Trap:** Toast sahte bedava Nitro linkine tıklar, hesabı ele geçiren bot herkesi troller; bot aslında Nugget çıkar.
3. **Toast Orders Pizza On Discord:** Toast oyun sunucusundaki rastgele birini pizzacı sanıp sipariş verir; $500'lık brokoli + ananaslı pizza kapıya gelir.
4. **The Voice Channel Mute Fail:** Toast mikrofonunun kapalı olduğunu sanıp Mr. Woof ve HackerDog hakkında konuşur; herkes duyuyordur.
5. **Toast Gets Hired As Discord Mod:** Toast 10 dakikalığına Mod olur, herkesi saçma sebeplerle susturur, finalde yanlışlıkla kendini banlar.

---

## 8. Başka Bir Sohbette Doğrudan Video Ürettirmek İçin Hazır Prompt

Yeni bir sohbet açtığında sadece şunu yapıştır:

```text
C:\Users\Gaming\.gemini\antigravity\scratch\tost-youtube-test\VIDEO_URETIM_REHBERI.md dosyasını ve referans script olan C:\Users\Gaming\.gemini\antigravity\scratch\tost-youtube-test\render_video3_math_test.py dosyasını oku.

Oradaki Beluga referans standardını (76px font, 172px avatar, 92px satır yüksekliği, min 1.35 sn + 115 ms/harf + 0.65 sn konuşma geçişi, karaktere özel ses efektleri, hızlı Discord hook, 5+ sn bitiş ekranı) birebir uygulayarak yeni videoyu C:\Users\Gaming\.gemini\antigravity\scratch\tost-youtube-test\output\ içine üret, karelerini read_file ile doğrula ve YouTube başlık/açıklama/etiketlerini de hazırla.

Video Konusu: [BURAYA KONUYU VEYA 5 FİKİRDEN BİRİNİ YAZ]
```
