<!-- languages -->
[Русский](../install.md) · [English](../en/install.md) · [Қазақша](../kk/install.md) · **Oʻzbekcha** · [Azərbaycanca](../az/install.md) · [Кыргызча](../ky/install.md) · [简体中文](../zh-CN/install.md) · [日本語](../ja/install.md) · [한국어](../ko/install.md) · [Tiếng Việt](../vi/install.md) · [Bahasa Indonesia](../id/install.md) · [हिन्दी](../hi/install.md) · [বাংলা](../bn/install.md) · [Español](../es/install.md) · [Português](../pt-BR/install.md) · [Deutsch](../de/install.md)

> 🌐 Bu sahifa avtomatik tarjima qilingan. Uni yaxshilashga yordam bering: [Weblate](https://hosted.weblate.org/engage/clipit/) · [pull request](https://github.com/yuriti/clipit/pulls) · [Asl nusxa: Русский](../install.md).

# ClipIt’ni oʻrnatish

Bitta faylni yuklab oling, uni oching — va **ClipIt** belgisi paydo boʻladi. ClipIt’ga kerak boʻlgan hamma narsa ichida.
Administrator paroli kerak emas.

| Kompyuteringiz | Yuklab olish | Hajmi |
|---|---|---|
| **Windows 10 yoki 11** (64-bit) | [Windows uchun ClipIt](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip) | taxminan 130 MB |
| **Mac** — Apple silicon (M1 va yangiroq) yoki Intel, macOS 13+ | [Mac uchun ClipIt](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-mac.dmg) | taxminan 270 MB |

Barcha versiyalar va ularning nazorat yigʻindilari: [reliz sahifasi](https://github.com/yuriti/clipit/releases/latest).

**Nega tizim birinchi marta ogohlantiradi.** ClipIt’da hozircha raqamli imzo yoʻq. Windows uchun imzo biroz keyinroq,
macOS uchun esa imkon boʻlishi bilan paydo boʻladi, shunda bu ogohlantirish yoʻqoladi. ClipIt kodi ochiq: uning nima
qilishini istalgan odam oʻqib koʻrishi mumkin.

## Windows

1. **Windows uchun ClipIt** ni (`ClipIt-…-windows-x64-setup.exe` fayli) yuklab oling va oching.
2. Windows **«Windows protected your PC»** degan koʻk oyna koʻrsatadi. **More info**, keyin **Run anyway** ni bosing.
3. Oʻrnatuvchi bir-ikkita savol beradi (til, ish stolidagi belgi) — **Next** va **Install** ni bosing.
4. Oxirida **Launch ClipIt** belgisini qoldiring va **Finish** ni bosing. Keyingi safar ClipIt’ni **Start** menyusidan
   (yoki ish stolidagi belgidan) ishga tushiring.

Oʻrnatuvchi ClipIt’ni oʻz foydalanuvchi papkangizga qoʻyadi; u **Settings → Apps** (Sozlamalar → Ilovalar) boʻlimida
paydo boʻladi, uni oʻsha yerdan oʻchirish mumkin.

**Oʻrnatmasdan:** [ZIP arxivni](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip) yuklab oling, istalgan joyga (masalan, Documents papkasiga) arxivdan chiqaring
va `ClipIt` papkasidagi **ClipIt.exe** ni oching. Bu nusxa oʻzi yangilanmaydi: yangi versiya — bu yangi ZIP.

### Windows 11: Smart App Control

Agar **Smart App Control** yoqilgan boʻlsa (Windows Security → App & browser control), Windows imzosiz dasturlarni
butunlay bloklaydi va ularni oʻtkazib yuboradigan tugma yoʻq. ClipIt uchun Smart App Control’ni oʻchirish shart emas.
Buning oʻrniga ClipIt’ni bitta qator bilan oʻrnating — u Smart App Control yoqilgan boʻlsa ham ishlaydi:
[terminalda bitta qator](#tajribalilar-uchun-terminalda-bitta-qator). ClipIt imzolanganda yuklab olingan fayl ham u yerda ishlaydi.

## Mac

1. **Mac uchun ClipIt** ni yuklab oling. Bu Apple silicon’li yoki Intel’li har qanday Mac uchun bitta fayl: ClipIt Mac’ingiz protsessori uchun yaratilgan versiyani oʻzi ishga tushiradi.
2. Yuklab olingan `.dmg` ni oching. ClipIt va **Applications** papkasi bor oyna ochiladi: **ClipIt** ni **Applications**
   ustiga sudrab olib boring.
3. **Applications** ni oching va **ClipIt** ni ikki marta bosing. macOS ClipIt’ni tekshira olmasligini aytadi va uni
   ochmaydi. **Done** ni bosing.
4. **System Settings → Privacy & Security** ni oching va pastga aylantiring. «ClipIt was blocked…» yonidagi **Open
   Anyway** ni bosing, Mac parolingizni kiriting va **Open** ni bosing.
   macOS 14’da qisqaroq yoʻl bor: Applications’dagi **ClipIt** ustida oʻng tugmani bosing → **Open** → **Open**.

Bu faqat birinchi marta kerak: keyin ClipIt Applications yoki Launchpad’dan oddiy bosish bilan ochiladi. Xuddi shu
qadamlar `.dmg` ichidagi «How to open» faylida ham bor.

## Birinchi ishga tushirish

ClipIt kompyuteringizni tekshiradi va birinchi klipgacha uchta qadamni koʻrsatadi. Ularning ostida u **sizning tilingiz
uchun nutqni tanishni** taklif qiladi — strimdagi nutqni matnga aylantiradigan qism. U yuklab olinadigan fayl ichida
yoʻq, chunki har bir tilga oʻziniki kerak (0,9–2,5 GB). **Fix** (Tuzatish) ni bosing va jarayonni kuzating yoki
oʻtkazib yuboring: birinchi soʻrov uni oʻzi yuklab oladi.

**Nima kerak:** kamida 5 GB boʻsh joy, 6 soatlik strim uchun 20 GB; internet. Videokarta kerak emas.

## Tajribalilar uchun: terminalda bitta qator

Xuddi oʻsha ClipIt, faqat [uv](https://astral.sh/uv) — Python dasturlari uchun kichik rasmiy vosita — yordamida
foydalanuvchi papkangizga oʻrnatiladi. Undan **Linux**’da, **Smart App Control** bilan yoki terminal sizga qulayroq
boʻlsa foydalaning. U yuklab olingan ilova kabi oynadan yangilanadi.

**Windows:** **Start** ni bosing, `PowerShell` deb yozing, **Windows PowerShell**ni (koʻk oynani) oching, bu qatorni
qoʻying (oʻng tugma yoki Ctrl+V) va **Enter**ni bosing:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/yuriti/clipit/main/install/install.ps1 | iex"
```

Smart App Control yoqilgan boʻlsa, oʻrnatuvchi ClipIt’ni python.org’dagi imzolangan Python ustiga oʻrnatadi (uni
oʻrnatishni soʻrashi mumkin — rozi boʻling) va ClipIt’ni u orqali ishga tushiradi. Agar terminal `clipit` ni ishga tushira
olmasligini aytsa, oʻrniga **ClipIt** belgisidan foydalaning.

**Mac yoki Linux:** **Terminal**ni oching (Mac’da: Cmd+Space, `Terminal` deb yozing, Enter), bu qatorni qoʻying va
**Enter**ni bosing:

```bash
curl -LsSf https://raw.githubusercontent.com/yuriti/clipit/main/install/install.sh | sh
```

Tugaganini aytguncha kuting (2–10 daqiqa). ClipIt oʻzi ochiladi; **ClipIt** belgisi Windows’da Start menyusida, Mac’da
Applications’da, Linux’da dasturlar menyusida boʻladi. Bu yoʻlda ClipIt birinchi marta **ffmpeg** ni (video vositasi)
**Fix** tugmasi bilan oʻrnatishni taklif qiladi; yuqoridagi yuklab olinadigan faylda u allaqachon ichida.

Ikkala oʻrnatuvchi ham qisqa va ochiq: [install.ps1](../../../install/install.ps1), [install.sh](../../../install/install.sh).

## Tizim ogohlantirsa

- **Windows: «Windows protected your PC»** (SmartScreen). **More info**, keyin **Run anyway** ni bosing.
- **Windows 11: Smart App Control ClipIt’ni bloklaydi.** ClipIt imzolanmaguncha
  [terminalda bitta qator](#tajribalilar-uchun-terminalda-bitta-qator) usulidan foydalaning.
- **Windows: firewall soʻraydi**, ClipIt tarmoqdan foydalanishi mumkinmi. **Private** (xususiy) tarmoqlar uchun ruxsat
  bering: ClipIt telefoningizda ochilishi uchun bu kerak. Telefon kerak boʻlmasa, rad etsangiz ham boʻladi.
- **Mac: «ClipIt cannot be opened»**, «Apple could not verify…» yoki «developer cannot be verified». **System
  Settings → Privacy & Security** ni oching, pastga aylantiring va ClipIt yonidagi **Open Anyway** ni bosing.
- **Mac: «ClipIt would like to accept incoming connections»** — ClipIt’dan telefonda foydalanmoqchi boʻlsangiz, ruxsat
  bering.
- **Antivirus** shikoyat qilyaptimi? ClipIt yangi va hali imzolanmagan, shuning uchun baʼzi antiviruslar unga ehtiyotkor
  munosabatda boʻladi. Uning kodi ochiq, har bir faylning nazorat yigʻindilari esa [reliz sahifasida](https://github.com/yuriti/clipit/releases/latest)
  (`SHA256SUMS.txt`).

Keyingisi: [birinchi klipingiz](first-clip.md).
