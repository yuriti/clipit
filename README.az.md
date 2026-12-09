<!-- The source is the Russian README.md; translations: README.<language>.md, the same structure. A change to README.md
     changes README.en.md in the same PR; the other languages follow (each says it was translated automatically from
     the Russian original and links it and Weblate). Pictures: docs/images/. -->
<div align="center">

# ClipIt

**Uzun yayımı qısa kliplərə və icmala çevirin. Pulsuz, öz kompüterinizdə.**

<!-- languages -->
[Русский](README.md) · [English](README.en.md) · [Қазақша](README.kk.md) · [Oʻzbekcha](README.uz.md) · **Azərbaycanca** · [Кыргызча](README.ky.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · [বাংলা](README.bn.md) · [Español](README.es.md) · [Português](README.pt-BR.md) · [Deutsch](README.de.md)

> 🌐 Bu səhifə avtomatik tərcümə olunub. Onu yaxşılaşdırmağa kömək edin: [Weblate](https://hosted.weblate.org/engage/clipit/) · [pull request](https://github.com/yuriti/clipit/pulls) · [Orijinal: Русский](README.md).

[![Son versiya](https://img.shields.io/github/v/release/yuriti/clipit?label=release)](https://github.com/yuriti/clipit/releases/latest)
[![Yükləmələr](https://img.shields.io/pepy/dt/clipit-app?label=downloads)](https://pepy.tech/projects/clipit-app)
[![Ulduzlar](https://img.shields.io/github/stars/yuriti/clipit?style=flat)](https://github.com/yuriti/clipit/stargazers)
[![Lisenziya: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Python](https://img.shields.io/pypi/pyversions/clipit-app)](https://pypi.org/project/clipit-app/)
[![Weblate-də tərcümə edin](https://hosted.weblate.org/widget/clipit/svg-badge.svg)](https://hosted.weblate.org/engage/clipit/)

<img src="docs/images/demo.gif" alt="ClipIt: yayım yazısı daxil olur, ClipIt ən yaxşı anları tapır və bir-bir şaquli kliplər hazırlayır" width="820">

[**ClipIt-ni yükləyin**](#yükləyin) · [Addım-addım bələdçilər](docs/guide/az/README.md) · [Müqayisə](#clipit-digərləri-ilə-müqayisədə) · [Suallar](#suallar)

</div>

---

Altı saat yayım etdiniz. Orada paylaşmağa dəyən on an var — amma onları tapmaq üçün hamısına yenidən baxmaq lazımdır.
**ClipIt sizin yerinizə baxır.** Twitch və ya YouTube yazısının linkini yapışdırın, ya da video faylı seçin: ClipIt bütün
yayımı dinləyir, ən yaxşı anları seçir və sizə TikTok, Shorts və Reels üçün **paylaşmağa hazır şaquli kliplər** verir
— altyazılarla və yuxarıda veb-kamera ilə — üstəlik YouTube üçün bütün yayımın **20–30 dəqiqəlik icmalını**.

## Nə edir

| | |
|---|---|
| 🎬 **Paylaşmağa hazır kliplər** | Şaquli 9:16, iri altyazılar, əvvəldə qısa başlıq kartı və oyunun üstündə strimerin veb-kamerası. |
| ⏱️ **Uzun yayımlar problem deyil** | 6–12 saatlıq yazı daxil olur, 30-a qədər klip çıxır. Kliplər bir-bir görünür: qalanları hazır olmamış paylaşmağa başlayın. |
| 📺 **Bütün yayımın icmalı** | YouTube üçün 20–30 dəqiqəlik video: yayımın özü, baxmağa dəyən hissələrə qədər qısaldılmış. |
| 🗣️ **Çoxlu dil** | Rus dili, 25 Avropa dili və onlarla başqası. ClipIt nitqi birbaşa sizin kompüterinizdə mətnə çevirir. |
| 🔒 **Fayllarınız sizdə qalır** | Kliplər kompüterinizdə hazırlanır və saxlanılır. Heç nə sayta yüklənmir. |
| 💸 **Pulsuz və açıq** | MIT lisenziyası: istifadə edin, paylaşın, müştərilər üçün işlədin. Su nişanı yoxdur, dəqiqə limiti yoxdur. |

## İşdə görün

**Link yapışdırın və ya fayl seçin — və addımları izləyin.** Hər addım ekrandadır: nitqin mətnə çevrilməsi, anların
tapılması, onların qiymətləndirilməsi, hər klipin montajı.

<img src="docs/images/new-request.gif" alt="Yeni sorğu: video fayl seçilir, ClipIt başlayır və hər addımı göstərir" width="820">

**Kliplər bir-bir görünür.** Onlara birbaşa ClipIt-də baxın, yükləyin, paylaşın.

<img src="docs/images/clips.png" alt="Yayımın hazır klipləri cədvəl şəklində" width="820">

**Hər klipin öz mətni var.** Nə deyildiyini və ClipIt-nin bu anı niyə seçdiyini oxuyun.

<img src="docs/images/viewer.png" alt="Klip öz transkriptinin yanında oynayır" width="820">

**Və bütün yayımın icmalı** YouTube üçün, kliplərdən sonra hazırlanır.

<img src="docs/images/recap.png" alt="ClipIt-də yayımın icmalı" width="820">

**Açıq və ya qaranlıq** — kompüterinizdəki kimi.

<img src="docs/images/dark.png" alt="Qaranlıq mövzuda ClipIt" width="820">

<sub>Bu şəkillərdəki yayım demo üçün uydurulub: kiçik bir oyun, veb-kamera əvəzinə cizgi maskotu və kompüter səsi.
Ekranda real insan yoxdur.</sub>

## Pulsuz və açıq mənbəli

- **ClipIt pulsuzdur.** Bütün proqram [MIT lisenziyası](LICENSE) ilə açıq mənbəlidir: onu özünüz üçün, kanalınız və ya
  müştəriləriniz üçün istifadə edin, dəyişdirin və paylaşın.
- **Su nişanı yoxdur, dəqiqə limiti yoxdur, ClipIt-yə abunə yoxdur.**
- **Yalnız süni intellekt üçün ödəyirsiniz, o da istəsəniz.** ClipIt-yə yayımın mətnini oxuyub anları seçən süni
  intellekt (Sİ) lazımdır. Bu, öz kompüterinizdəki pulsuz Sİ və ya seçdiyiniz xidmət ola bilər — aşağıya baxın.
- **Məlumatlarınız sizdə qalır.** Kliplər kompüterinizdə hazırlanır və saxlanılır. Yalnız yayımın mətni seçdiyiniz
  Sİ-yə gedir. Kompüterinizdəki pulsuz Sİ ilə ümumiyyətlə heç nə kənara çıxmır.

## Süni intellekti seçin: üç yol

ClipIt nitqi özü kompüterinizdə mətnə çevirir. Ən yaxşı anları seçmək üçün isə Sİ-dən soruşur. Bir yol seçin — biri
kifayətdir və onu istənilən vaxt **Settings → AI** (Ayarlar → Sİ) bölməsində dəyişə bilərsiniz.

| | Necə | Qiyməti | Kimə uyğundur |
|---|---|---|---|
| ⭐ **Hesab vasitəsilə** | StreamMoment hesabına daxil olun (Google, Twitch və ya Telegram) və balansı artırın. Bu qədər: açar yoxdur, quraşdırma yoxdur. | İstifadəyə görə balansdan ödəniş | Hamıya: ən sadə yol. Yazıların **linklərini** yapışdırmaq üçün də lazımdır. [Bələdçi](docs/guide/az/account.md) |
| 🔑 **Öz açarınız** | Artıq OpenAI, Claude, Gemini və ya OpenRouter istifadə edirsiniz? Açarınızı yapışdırın, ClipIt onu birbaşa istifadə edəcək. | Həmin xidmətə birbaşa ödəyirsiniz; bəzilərinin pulsuz planı var | Artıq Sİ xidmətindən istifadə edənlərə. [Açarı haradan almaq olar](docs/guide/az/get-a-key.md) |
| 💻 **Pulsuz, kompüterinizdə** | Ollama və ya LM Studio və Qwen modelini quraşdırın; ClipIt onu özü tapacaq. | Pulsuz | Güclü videokartlı kompüterə. Kliplər zəif alınır. [Bələdçi](docs/guide/az/free-ai-on-your-computer.md) |

## Yükləyin

| Kompüteriniz | Yükləmə | Ölçü |
|---|---|---|
| **Windows 10 və ya 11** (64-bit) | [**Windows üçün ClipIt**](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip) (quraşdırıcı) | təxminən 130 MB |
| **Mac** — Apple silicon (M1 və daha yeni) və ya Intel, macOS 13+ | [**Mac üçün ClipIt**](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-mac.dmg) | təxminən 270 MB |

Bütün Mac-lər üçün bir fayl: ClipIt Mac-inizin prosessoru üçün hazırlanmış versiyanı özü işə salır. Windows-da heç nə quraşdırmadan:
[ZIP arxivi](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip) — onu arxivdən çıxarın və **ClipIt.exe**-ni açın.

ClipIt-yə lazım olan hər şey içindədir: proqramın özü, Python və subtitrli ffmpeg. Nitqin tanınması ilk başlanğıcda
yalnız sizin diliniz üçün yüklənir (0,9–2,5 GB, bir dəfə): ClipIt onu bir düymə ilə təklif edir — **Fix** (Düzəlt).

**İlk dəfə sistem xəbərdarlıq edir.** ClipIt-nin hələ rəqəmsal imzası yoxdur: Windows üçün imza bir az sonra, macOS üçün
isə imkan olan kimi gələcək və onda bu xəbərdarlıq yox olacaq. O vaxta qədər:

- **Windows** («Windows protected your PC»): **More info** → **Run anyway**.
- **Mac**: ClipIt-ni bir dəfə açın, sonra **System Settings → Privacy & Security** → **Open Anyway**.
- **Smart App Control aktiv olan Windows 11** imzasız proqramları tamamilə bloklayır və onları buraxmaq üçün düymə
  yoxdur. Aşağıdakı bir sətirlə quraşdırmadan istifadə edin: o, Smart App Control aktiv olanda da işləyir. ClipIt
  imzalandıqda yüklənən fayl da orada işləyəcək.

[Hər addım şəkillərlə](docs/guide/az/install.md).

### Təcrübəli istifadəçilər üçün: terminalda bir sətir

Eyni ClipIt, sadəcə [uv](https://astral.sh/uv) ilə istifadəçi qovluğunuza quraşdırılır. O, **Linux**-da da, **Smart App
Control** ilə də işləyir və pəncərədən eyni cür yenilənir.

**Windows** — Start düyməsini basın, **PowerShell** yazın, açın və yapışdırın:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/yuriti/clipit/main/install/install.ps1 | iex"
```

**Mac və ya Linux** — **Terminal**-ı açın və yapışdırın:

```bash
curl -LsSf https://raw.githubusercontent.com/yuriti/clipit/main/install/install.sh | sh
```

Enter basın və bir neçə dəqiqə gözləyin. Administrator parolu lazım deyil. **ClipIt** ikonu görünəcək — Windows-da iş
masasında və Start menyusunda, Mac-də Applications qovluğunda, Linux-da proqramlar menyusunda.

## Üç addımda ilk klipiniz

1. **Sİ seçin** — ilk dəfə pəncərə üç yolu göstərir ([hansını?](docs/guide/az/connect-ai.md)).
2. Twitch və ya YouTube yazısının **linkini yapışdırın**, ya da kompüterinizdən video fayl seçin.
3. **Gözləyin.** Kliplər bir-bir görünür: baxın, yükləyin, paylaşın.

İlk dəfə ClipIt kompüterinizi yoxlayır və çatışmayanı bir düymə ilə düzəltməyi təklif edir: **Fix** (Düzəlt).
[İlk klip, addım-addım](docs/guide/az/first-clip.md).

## Addım-addım bələdçilər

Bütün bunlarla yeni tanış olanlar üçün — hər addım, şəkillərlə:

| | |
|---|---|
| [Windows, Mac və ya Linux-da quraşdırma](docs/guide/az/install.md) | və sistem xəbərdarlıq edəndə nə etməli |
| [İlk klipiniz](docs/guide/az/first-clip.md) | linkdən və ya fayldan hazır klipə qədər |
| [Hansı Sİ-ni seçməli](docs/guide/az/connect-ai.md) | üç yol yan-yana |
| [Kompüterinizdə pulsuz Sİ](docs/guide/az/free-ai-on-your-computer.md) | Qwen ilə Ollama və ya LM Studio: videokartınıza hansı model uyğundur |
| [Açarı haradan almaq olar](docs/guide/az/get-a-key.md) | hansı xidmətlərin pulsuz və ya ucuz planı var, addım-addım |
| [StreamMoment hesabı](docs/guide/az/account.md) | daxil olmaq, balans |
| [Telefonda ClipIt](docs/guide/az/phone.md) | QR kodu skan edin və kliplərə telefonda baxın |
| [Nitq və dillər](docs/guide/az/speech-and-languages.md) | ClipIt hansı dilləri başa düşür |
| [Yeniləmə və silmə](docs/guide/az/update-and-remove.md) | |
| [Nəsə alınmadı](docs/guide/az/troubleshooting.md) | kompüter yoxlaması, **Fix**, **Report a problem** |

## ClipIt digərləri ilə müqayisədə

Ən çox istifadə olunan açıq mənbəli klip proqramları, hər layihənin öz kodu və sənədlərinə əsasən, **2026-cı ilin
noyabr ayına olan vəziyyət**. Bunlar yaxşı layihələrdir, hər biri öz işi üçün hazırlanıb; bu cədvəl yalnız ClipIt-nin
nədə fərqləndiyini göstərir. Nəsə dəyişib? [Bizə bildirin](https://github.com/yuriti/clipit/issues/new?template=bug.yml),
cədvəli düzəldək.

| | **ClipIt** | [openshorts](https://github.com/mutonby/openshorts) | [SupoClip](https://github.com/FujiwaraChoki/supoclip) | [PeakCut](https://github.com/haziqahmedqasmi/PeakCut) | [FunClip](https://github.com/modelscope/FunClip) |
|---|---|---|---|---|---|
| Lisenziya | **MIT** | MIT (`cloud/` qovluğunun öz lisenziyası var) | Qeyri-kommersiya mənbə kodu lisenziyası | MIT | MIT |
| Bütöv 6–12 saatlıq yayım | **Bəli** | Defolt olaraq bir iş üçün 60 dəqiqə | Defolt olaraq 90 dəqiqə | Uzunluq limiti göstərilməyib | Yayımlar üçün nəzərdə tutulmayıb |
| Bütün yayımın uzun icmalı | **Bəli, 20–30 dəqiqə** | Xeyr | Xeyr (onun «recap»-ı bir qısa klipdir) | Xeyr | Xeyr |
| Rus nitqi | **GigaAM-v3, rus dili üçün hazırlanıb** | Whisper və ya Parakeet v3 | AssemblyAI və ya Whisper | Xeyr (Parakeet v2, yalnız ingilis dili) | Xeyr (Çin və ingilis dili) |
| Şaquli kadrda strimerin veb-kamerası | **Bəli** | Xeyr | Oyun rejimi, defolt olaraq söndürülüb | Bəli | Şaquli klip yoxdur |
| Defolt olaraq nitqin mətnə çevrilməsi | **Kompüterinizdə, pulsuz** | Kompüterinizdə | AssemblyAI, ödənişli xidmət | Kompüterinizdə | Kompüterinizdə |
| Necə işə salınır | **Öz pəncərəsi və ikonu: Windows və Mac üçün yüklənən fayl və ya bir sətir** | Docker-də veb səhifə | Docker-də veb səhifə | Veb səhifə | Veb səhifə |

## Suallar

<details>
<summary><b>Həqiqətən pulsuzdur?</b></summary>

Bəli. ClipIt-nin özü heç nəyə başa gəlmir və limiti yoxdur. Yeganə mümkün xərc anları seçən Sİ-dir: öz kompüterinizdə
pulsuz, ya da seçdiyiniz xidmətə ödənişli (StreamMoment hesabı və ya öz açarınız vasitəsilə).
</details>

<details>
<summary><b>Güclü kompüter lazımdır?</b></summary>

Videokart lazım deyil: ClipIt adi kompüterdə işləyir, sadəcə daha yavaş. NVIDIA kartı nitqin mətnə çevrilməsini
sürətləndirir. Öz kompüterinizdəki pulsuz Sİ istisnadır — ona güclü videokart lazımdır
([hansı](docs/guide/az/free-ai-on-your-computer.md)). Boş disk sahəsi: ən azı 5 GB, 6 saatlıq yayım üçün 20 GB.
</details>

<details>
<summary><b>Nə qədər vaxt aparır?</b></summary>

Apple silicon prosessorlu Mac-də, videokartsız ölçülüb: 2,35 saatlıq Twitch yazısında anları tapmaq təxminən 6 dəqiqə,
sonra hər klip təxminən 1 dəqiqə çəkdi; 10,7 dəqiqəlik icmal 6,5 dəqiqə çəkdi. Sorğu başlamazdan əvvəl ClipIt onun nə
qədər çəkəcəyini göstərir.
</details>

<details>
<summary><b>Hansı sistemlərdə işləyir?</b></summary>

Windows 10 (versiya 1809) və ya daha yeni, 64-bit; Apple silicon və Intel prosessorlu Mac-də macOS 13 və ya daha yeni (Apple silicon-da ClipIt macOS 14-dən birbaşa işləyir; macOS 13-də öz Intel versiyasını Rosetta vasitəsilə işə salır, daha yavaş); Linux (bir sətirlə quraşdırma). Windows 11-də və Apple silicon
prosessorlu Mac-lərdə yoxlanılıb; Intel Mac-lər (yalnız Rosetta altında) və Linux masaüstləri hələ test edilməyib.
</details>

<details>
<summary><b>Hansı dilləri başa düşür?</b></summary>

Rus dili, 25 Avropa dili və onlarla başqası. ClipIt yayımın dilini özü müəyyən edir.
[Ətraflı](docs/guide/az/speech-and-languages.md).
</details>

<details>
<summary><b>Klipləri müştərilərim üçün istifadə edə bilərəm?</b></summary>

Bəli. MIT lisenziyası istənilən istifadəyə, o cümlədən kommersiya istifadəsinə icazə verir: strimerlər, agentliklər,
öz kanallarınız üçün klip hazırlamaq. Yayımını kəsdiyiniz strimerin hüquqlarına hörmət edin.
</details>

<details>
<summary><b>Kliplərim hara gedir? Nəsə yüklənirmi?</b></summary>

Kliplər kompüterinizdə qalır. Öz video faylınız heç vaxt onu tərk etmir. Link StreamMoment hesabı vasitəsilə alınır:
onun serveri yazını ClipIt-yə hissə-hissə ötürür və heç nə saxlamır. Yayımın mətni yalnız seçdiyiniz Sİ-yə gedir. Sİ
xidmətlərinin açarları kompüterinizdə qalır və heç vaxt loglarda və ya problem hesabatlarında görünmür.
</details>

<details>
<summary><b>TikTok və ya YouTube-a özü paylaşır?</b></summary>

Hələ ki yox: klipləri yükləyib özünüz paylaşırsınız. Settings → About → «Coming» (Ayarlar → Haqqında → Tezliklə) nəyin
planlaşdırıldığını göstərir.
</details>

<details>
<summary><b>Nəsə işləmir.</b></summary>

Settings → **Computer check** → **Fix** (Ayarlar → Kompüter yoxlaması → Düzəlt) əksər problemləri həll edir. Yenə də
alınmır? Settings → Computer check → **Report…**: ClipIt açarlarınız olmadan hesabat hazırlayır və GitHub-da səhifə açır;
heç nə özbaşına göndərilmir. [Nəyi sınamalı](docs/guide/az/troubleshooting.md).
</details>

## ClipIt-nin tərcüməsinə kömək edin

ClipIt-nin pəncərəsi kompüterinizin dilində danışır. Tərcümələri insanlar
[Weblate](https://hosted.weblate.org/engage/clipit/)-də edir — proqramlaşdırma lazım deyil: səhifəni açın, dilinizi
seçin, bir neçə sətir tərcümə edin. Bu səhifənin tərcümələri avtomatik edilib; səhv görsəniz, onu pull request ilə
düzəldin. [Tərcümələr necə işləyir](docs/translations.md).

[![Tərcümə vəziyyəti](https://hosted.weblate.org/widget/clipit/multi-auto.svg)](https://hosted.weblate.org/engage/clipit/)

## StreamMoment

ClipIt-ni [StreamMoment](https://streammoment.tv) komandası hazırlayır. StreamMoment hesabı ClipIt-yə Sİ verməyin və
yazıların linklərini yapışdırmağın ən sadə yoludur; ClipIt onsuz da işləyir.

- [Problem barədə bildirin](https://github.com/yuriti/clipit/issues/new?template=bug.yml) · [İdeya təklif edin](https://github.com/yuriti/clipit/issues/new?template=feature.yml)
- [Təcrübəli istifadəçilər üçün](docs/advanced.md): Docker, bütün Sİ xidmətləri, nitq modelləri, açarlar, əmrlər
- [Dəyişikliklər](CHANGELOG.md) · [Töhfə vermək](CONTRIBUTING.md) · [Təhlükəsizlik](SECURITY.md)
- ClipIt xoşunuza gəlir? [Boosty-də dəstəkləyin](https://boosty.to/smtv) və repozitoriyaya ⭐ verin — bu, başqalarının
  onu tapmasına kömək edir.

Lisenziya: [MIT](LICENSE).
