<!-- languages -->
[Русский](../update-and-remove.md) · [English](../en/update-and-remove.md) · [Қазақша](../kk/update-and-remove.md) · **Oʻzbekcha** · [Azərbaycanca](../az/update-and-remove.md) · [Кыргызча](../ky/update-and-remove.md) · [简体中文](../zh-CN/update-and-remove.md) · [日本語](../ja/update-and-remove.md) · [한국어](../ko/update-and-remove.md) · [Tiếng Việt](../vi/update-and-remove.md) · [Bahasa Indonesia](../id/update-and-remove.md) · [हिन्दी](../hi/update-and-remove.md) · [বাংলা](../bn/update-and-remove.md) · [Español](../es/update-and-remove.md) · [Português](../pt-BR/update-and-remove.md) · [Deutsch](../de/update-and-remove.md)

> 🌐 Bu sahifa avtomatik tarjima qilingan. Uni yaxshilashga yordam bering: [Weblate](https://hosted.weblate.org/engage/clipit/) · [pull request](https://github.com/yuriti/clipit/pulls) · [Asl nusxa: Русский](../update-and-remove.md).

# Yangilash va oʻchirish

## Yangilash

ClipIt kuniga bir marta yangi versiyani tekshiradi (buni oʻchirib qoʻyishingiz mumkin). Yangi versiya boʻlsa, u
**Version … is available** (… versiyasi mavjud) deydi: **Update** (Yangilash) ni bosing.

- ClipIt yopiladi, yangilanadi va oʻzi qayta ochiladi, odatda bir daqiqa ichida.
- Soʻrov ishlayotgan boʻlsa, yangilanish u tugashini kutadi — yoki **Stop the jobs and update** (Ishlarni toʻxtatib
  yangilash) ni bosing; **Continue** keyin ularni xuddi shu qadamdan davom ettiradi.
- Yangi versiya ishga tushmasa, oldingisi oʻzi qaytadi.
- Yangi versiyalar ClipIt mualliflari tomonidan imzolanadi; ClipIt oʻrnatishdan oldin imzoni tekshiradi.

Yangilanishlar haqida hammasi **Settings → Computer check → Updates** (Sozlamalar → Kompyuter tekshiruvi →
Yangilanishlar) boʻlimida.

ClipIt’ni Windows yoki Mac uchun yuklab olganmisiz? **Update** (Yangilash) yangi oʻrnatuvchini yuklab oladi, tekshiradi
va ochadi: oʻrnatishni oʻsha yerda yakunlang (Mac’da yangi ClipIt’ni Applications’ga sudrab olib boring va **Replace**
(Almashtirish) ni bosing). ZIP arxivdan olingan Windows nusxasi oʻzi yangilanmaydi: yangi ZIP’ni
[reliz sahifasidan](https://github.com/yuriti/clipit/releases/latest) yuklab oling.

ClipIt’ni boshqa usulda oʻrnatganmisiz? Docker’da yangi versiya — bu yangi image; [tajribali foydalanuvchilar uchun](../../advanced.md#docker) boʻlimiga qarang.

## Oʻchirish

**Settings → Computer check → Remove ClipIt from this computer** (ClipIt’ni bu kompyuterdan oʻchirish; **Remove…** tugmasi)
dasturni va ClipIt belgisini oʻchiradi. Kliplaringiz qoladi — ularni ham oʻchirish uchun **Also remove clips, jobs,
settings and keys** (Kliplar, ishlar, sozlamalar va kalitlarni ham oʻchirish) ga belgi qoʻying.

ClipIt’ni Windows yoki Mac uchun yuklab olganmisiz? Dasturning oʻzini tizimdagi odatiy usulda oʻchiring (yuqoridagi
tugma, belgi qoʻysangiz, faqat kliplar va sozlamalarni oʻchiradi):

- **Windows:** **Settings → Apps → Installed apps → ClipIt → Uninstall** (Sozlamalar → Ilovalar → Oʻrnatilgan ilovalar
  → ClipIt → Oʻchirish). ZIP arxivdan olingan nusxa: uning papkasini oʻchiring.
- **Mac:** **ClipIt** ni **Applications** papkasidan **Trash** (Savat) ga sudrab olib boring.

Terminalda bitta qator bilan oʻrnatganmisiz? Oynasiz, terminalda:

```bash
clipit uninstall
```

Kliplar va sozlamalarni ham oʻchirish uchun `--data` qoʻshing. Oʻzingiz oʻrnatgan dasturlar (Ollama, LM Studio)
qoladi: ularni boshqa har qanday dastur kabi oʻchiring.
