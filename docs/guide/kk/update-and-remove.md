<!-- languages -->
[Русский](../update-and-remove.md) · [English](../en/update-and-remove.md) · **Қазақша** · [Oʻzbekcha](../uz/update-and-remove.md) · [Azərbaycanca](../az/update-and-remove.md) · [Кыргызча](../ky/update-and-remove.md) · [简体中文](../zh-CN/update-and-remove.md) · [日本語](../ja/update-and-remove.md) · [한국어](../ko/update-and-remove.md) · [Tiếng Việt](../vi/update-and-remove.md) · [Bahasa Indonesia](../id/update-and-remove.md) · [हिन्दी](../hi/update-and-remove.md) · [বাংলা](../bn/update-and-remove.md) · [Español](../es/update-and-remove.md) · [Português](../pt-BR/update-and-remove.md) · [Deutsch](../de/update-and-remove.md)

> 🌐 Бұл бет автоматты түрде аударылған. Оны жақсартуға көмектесіңіз: [Weblate](https://hosted.weblate.org/engage/clipit/) · [pull request](https://github.com/yuriti/clipit/pulls) · [Түпнұсқа: Русский](../update-and-remove.md).

# Жаңарту және жою

## Жаңарту

ClipIt күніне бір рет жаңа нұсқаның бар-жоғын тексереді (мұны өшіруге болады). Жаңа нұсқа болса, **Version … is
available** (… нұсқасы қолжетімді) деп жазады: **Update** (Жаңарту) басыңыз.

- ClipIt жабылады, жаңарады және өзі қайта ашылады, әдетте бір минут ішінде.
- Сұрау орындалып жатса, жаңарту ол аяқталғанша күтеді — немесе **Stop the jobs and update** (Тапсырмаларды тоқтатып,
  жаңарту) басыңыз; кейін **Continue** оларды сол қадамнан жалғастырады.
- Жаңа нұсқа іске қосылмаса, алдыңғысы өзі қайтып келеді.
- Жаңа нұсқаларға ClipIt авторлары қол қояды; ClipIt орнатпас бұрын қолтаңбаны тексереді.

Жаңартуларға қатысты бәрі **Settings → Computer check → Updates** (Баптаулар → Компьютерді тексеру → Жаңартулар)
бөлімінде.

ClipIt-ді Windows немесе Mac үшін жүктеп алдыңыз ба? **Update** (Жаңарту) жаңа орнатқышты жүктеп алады, тексереді және
ашады: орнатуды сонда аяқтаңыз (Mac-та жаңа ClipIt-ді Applications қалтасына сүйреп, **Replace** (Ауыстыру) басыңыз).
ZIP мұрағатынан алынған Windows көшірмесі өзі жаңармайды: жаңа ZIP-ті [шығарылым бетінен](https://github.com/yuriti/clipit/releases/latest) жүктеп алыңыз.

ClipIt-ді басқа жолмен орнаттыңыз ба? Docker-де жаңа нұсқа — жаңа образ; [тәжірибелі пайдаланушыларға](../../advanced.md#docker) бетін қараңыз.

## Жою

**Settings → Computer check → Remove ClipIt from this computer** (**Remove…** түймесі) бағдарламаны және ClipIt белгішесін жояды. Клиптеріңіз қалады — оларды да жою үшін
**Also remove clips, jobs, settings and keys** (Клиптерді, тапсырмаларды, баптаулар мен кілттерді де жою) құсбелгісін
қойыңыз.

ClipIt-ді Windows немесе Mac үшін жүктеп алдыңыз ба? Бағдарламаның өзін жүйеде әдеттегідей жойыңыз (жоғарыдағы түйме
құсбелгі қойсаңыз, тек клиптер мен баптауларды жояды):

- **Windows:** **Settings → Apps → Installed apps → ClipIt → Uninstall** (Параметрлер → Қолданбалар → Орнатылған
  қолданбалар → ClipIt → Жою). ZIP мұрағатынан алынған көшірме: оның қалтасын жойыңыз.
- **Mac:** **ClipIt**-ді **Applications** қалтасынан **Trash** (Себет) ішіне сүйреңіз.

Терминалда бір жолмен орнаттыңыз ба? Терезесіз, терминалда:

```bash
clipit uninstall
```

Клиптер мен баптауларды да жою үшін `--data` қосыңыз. Өзіңіз орнатқан бағдарламалар (Ollama, LM Studio) қалады:
оларды кез келген басқа бағдарлама сияқты жойыңыз.
