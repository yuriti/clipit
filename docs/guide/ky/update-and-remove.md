<!-- languages -->
[Русский](../update-and-remove.md) · [English](../en/update-and-remove.md) · [Қазақша](../kk/update-and-remove.md) · [Oʻzbekcha](../uz/update-and-remove.md) · [Azərbaycanca](../az/update-and-remove.md) · **Кыргызча** · [简体中文](../zh-CN/update-and-remove.md) · [日本語](../ja/update-and-remove.md) · [한국어](../ko/update-and-remove.md) · [Tiếng Việt](../vi/update-and-remove.md) · [Bahasa Indonesia](../id/update-and-remove.md) · [हिन्दी](../hi/update-and-remove.md) · [বাংলা](../bn/update-and-remove.md) · [Español](../es/update-and-remove.md) · [Português](../pt-BR/update-and-remove.md) · [Deutsch](../de/update-and-remove.md)

> 🌐 Бул барак автоматтык түрдө которулган. Аны жакшыртууга жардам бериңиз: [Weblate](https://hosted.weblate.org/engage/clipit/) · [pull request](https://github.com/yuriti/clipit/pulls) · [Түп нуска: Русский](../update-and-remove.md).

# Жаңыртуу жана өчүрүү

## Жаңыртуу

ClipIt күнүнө бир жолу жаңы версия бар-жогун текшерет (муну өчүрсөңүз болот). Жаңы версия болсо, **Version … is
available** (… версиясы жеткиликтүү) деп жазат: **Update** (Жаңыртуу) басыңыз.

- ClipIt жабылат, жаңырат жана өзү кайра ачылат, адатта бир мүнөттүн ичинде.
- Суроо аткарылып жатса, жаңыртуу ал бүткөнчө күтөт — же **Stop the jobs and update** (Тапшырмаларды токтотуп,
  жаңыртуу) басыңыз; кийин **Continue** аларды ошол эле кадамдан улантат.
- Жаңы версия иштебей калса, мурункусу өзү кайтып келет.
- Жаңы версияларга ClipItнин авторлору кол коюшат; ClipIt орнотуудан мурун колтамганы текшерет.

Жаңыртууларга тиешелүүнүн баары **Settings → Computer check → Updates** (Жөндөөлөр → Компьютерди текшерүү →
Жаңыртуулар) бөлүмүндө.

ClipItни Windows же Mac үчүн жүктөп алдыңызбы? **Update** (Жаңыртуу) жаңы орноткучту жүктөп алат, текшерет жана ачат:
орнотууну ошол жерде аяктаңыз (Mac'та жаңы ClipItни Applications'ка сүйрөп барып, **Replace** (Алмаштыруу) басыңыз).
ZIP архивинен алынган Windows көчүрмөсү өзү жаңырбайт: жаңы ZIP'ти [чыгаруу барагынан](https://github.com/yuriti/clipit/releases/latest) жүктөп алыңыз.

ClipItни башка жол менен орноттуңузбу? Docker'де жаңы версия — жаңы образ; [тажрыйбалуу колдонуучуларга](../../advanced.md#docker) барагын караңыз.

## Өчүрүү

**Settings → Computer check → Remove ClipIt from this computer** (**Remove…** баскычы) программаны жана ClipIt сөлөкөтүн өчүрөт. Клиптериңиз калат — аларды да өчүрүү үчүн
**Also remove clips, jobs, settings and keys** (Клиптерди, тапшырмаларды, жөндөөлөрдү жана ачкычтарды да өчүрүү)
белгисин коюңуз.

ClipItни Windows же Mac үчүн жүктөп алдыңызбы? Программанын өзүн системада адаттагыдай өчүрүңүз (жогорудагы баскыч,
белги коюлса, клиптерди жана жөндөөлөрдү гана өчүрөт):

- **Windows:** **Settings → Apps → Installed apps → ClipIt → Uninstall** (Параметрлер → Колдонмолор → Орнотулган
  колдонмолор → ClipIt → Өчүрүү). ZIP архивинен алынган көчүрмө: анын папкасын өчүрүңүз.
- **Mac:** **ClipIt**ни **Applications** папкасынан **Trash** (Себет) ичине сүйрөп барыңыз.

Терминалда бир сап менен орноттуңузбу? Терезесиз, терминалда:

```bash
clipit uninstall
```

Клиптерди жана жөндөөлөрдү да өчүрүү үчүн `--data` кошуңуз. Өзүңүз орноткон программалар (Ollama, LM Studio) калат:
аларды башка программалар сыяктуу эле өчүрүңүз.
