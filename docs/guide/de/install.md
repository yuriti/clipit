<!-- languages -->
[Русский](../install.md) · [English](../en/install.md) · [Қазақша](../kk/install.md) · [Oʻzbekcha](../uz/install.md) · [Azərbaycanca](../az/install.md) · [Кыргызча](../ky/install.md) · [简体中文](../zh-CN/install.md) · [日本語](../ja/install.md) · [한국어](../ko/install.md) · [Tiếng Việt](../vi/install.md) · [Bahasa Indonesia](../id/install.md) · [हिन्दी](../hi/install.md) · [বাংলা](../bn/install.md) · [Español](../es/install.md) · [Português](../pt-BR/install.md) · **Deutsch**

> 🌐 Diese Seite wurde automatisch übersetzt. Hilf mit, sie zu verbessern: [Weblate](https://hosted.weblate.org/engage/clipit/) · [Pull Request](https://github.com/yuriti/clipit/pulls) · [Original: Русский](../install.md).

# ClipIt installieren

Lade eine Datei herunter, öffne sie, und ein **ClipIt**-Symbol erscheint. Alles, was ClipIt braucht, ist schon drin. Du
brauchst kein Administratorpasswort.

| Dein Computer | Download | Größe |
|---|---|---|
| **Windows 10 oder 11** (64-Bit) | [ClipIt für Windows](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip) | etwa 130 MB |
| **Mac** — Apple Silicon (M1 und neuer) oder Intel, macOS 13+ | [ClipIt für Mac](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-mac.dmg) | etwa 270 MB |

Alle Versionen und ihre Prüfsummen: [die Release-Seite](https://github.com/yuriti/clipit/releases/latest).

**Warum das System beim ersten Mal warnt.** ClipIt hat noch keine digitale Signatur. Die Signatur für Windows kommt etwas
später, die für macOS so bald wie möglich, und dann verschwindet diese Warnung. Der Code von ClipIt ist offen: Jeder kann
nachlesen, was es tut.

## Windows

1. Lade **ClipIt für Windows** herunter (die Datei `ClipIt-…-windows-x64-setup.exe`) und öffne sie.
2. Windows zeigt ein blaues Fenster **«Der Computer wurde durch Windows geschützt»** («Windows protected your PC»).
   Drücke **Weitere Informationen** (More info), dann **Trotzdem ausführen** (Run anyway).
3. Das Installationsprogramm stellt ein paar Fragen (Sprache, ein Symbol auf dem Desktop) – drücke **Weiter** (Next)
   und **Installieren** (Install).
4. Lass am Ende **ClipIt starten** (Launch ClipIt) angehakt und drücke **Fertigstellen** (Finish). Beim nächsten Mal
   startest du ClipIt über das **Startmenü** (oder das Symbol auf dem Desktop).

Das Installationsprogramm legt ClipIt in deinen eigenen Benutzerordner; es erscheint unter **Einstellungen → Apps**
(Settings → Apps), wo du es entfernen kannst.

**Ohne Installation:** Lade [das ZIP](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip)
herunter, entpacke es irgendwohin (zum Beispiel in Dokumente) und öffne **ClipIt.exe** im Ordner `ClipIt`. Diese Kopie
aktualisiert sich nicht selbst: Eine neue Version ist ein neues ZIP.

### Windows 11: Smart App Control

Wenn **Smart App Control** (Intelligente App-Steuerung) eingeschaltet ist (Windows-Sicherheit → App- & Browsersteuerung),
blockiert Windows Programme ohne Signatur komplett, und es gibt keinen Knopf, um sie durchzulassen. Du musst Smart App
Control für ClipIt nicht ausschalten. Installiere ClipIt stattdessen mit einer Zeile – das funktioniert bei eingeschaltetem
Smart App Control: [eine Zeile im Terminal](#für-erfahrene-eine-zeile-im-terminal). Sobald ClipIt signiert ist,
funktioniert dort auch der Download.

## Mac

1. Lade **ClipIt für Mac** herunter. Es ist eine Datei für jeden Mac, mit Apple Silicon oder Intel: ClipIt startet von selbst die Version, die für den Prozessor deines Macs gebaut ist.
2. Öffne die heruntergeladene `.dmg`. Ein Fenster mit ClipIt und dem Ordner **Programme** (Applications) öffnet sich:
   Zieh **ClipIt** auf **Programme**.
3. Öffne **Programme** und doppelklicke auf **ClipIt**. macOS meldet, dass es ClipIt nicht überprüfen kann, und öffnet es
   nicht. Drücke **Fertig** (Done).
4. Öffne **Systemeinstellungen → Datenschutz & Sicherheit** (System Settings → Privacy & Security) und scrolle nach
   unten. Drücke neben «ClipIt wurde blockiert …» auf **Dennoch öffnen** (Open Anyway), gib dein Mac-Passwort ein und
   drücke **Öffnen** (Open).
   Unter macOS 14 geht es kürzer: Rechtsklick auf **ClipIt** in Programme → **Öffnen** → **Öffnen**.

Nur beim ersten Mal: Danach öffnet sich ClipIt mit einem normalen Klick, aus Programme oder dem Launchpad. Dieselben
Schritte stehen in der Datei «How to open» in der `.dmg`.

## Der erste Start

ClipIt prüft deinen Computer und zeigt drei Schritte bis zum ersten Clip. Darunter bietet es die **Spracherkennung für
deine Sprache** an – den Teil, der das Gesprochene im Stream in Text verwandelt. Sie ist nicht im Download enthalten,
weil jede Sprache ihre eigene braucht (0,9–2,5 GB). Drücke **Fix** (Beheben) und schau dem Fortschritt zu, oder
überspring es: Der erste Auftrag lädt sie von selbst herunter.

**Was du brauchst:** mindestens 5 GB freien Speicherplatz, 20 GB für einen 6-Stunden-Stream; Internet. Eine
Grafikkarte ist nicht nötig.

## Für Erfahrene: eine Zeile im Terminal

Dasselbe ClipIt, mit [uv](https://astral.sh/uv) – einem kleinen offiziellen Werkzeug für Python-Programme – in deinen
Benutzerordner installiert. Nimm es unter **Linux**, mit **Smart App Control** oder wenn du lieber ein Terminal
benutzt. Es aktualisiert sich über das Fenster wie die heruntergeladene App.

**Windows:** Drücke **Start**, tippe `PowerShell`, öffne **Windows PowerShell** (das blaue Fenster), füge diese Zeile
ein (Rechtsklick oder Strg+V) und drücke **Enter**:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/yuriti/clipit/main/install/install.ps1 | iex"
```

Bei eingeschaltetem Smart App Control installiert das Installationsprogramm ClipIt auf dem signierten Python von
python.org (es fragt eventuell, ob es das installieren darf – stimm zu) und startet ClipIt darüber. Wenn ein Terminal
sagt, dass es `clipit` nicht ausführen kann, nimm stattdessen das **ClipIt**-Symbol.

**Mac oder Linux:** Öffne das **Terminal** (auf dem Mac: Cmd+Leertaste, tippe `Terminal`, Enter), füge diese Zeile ein
und drücke **Enter**:

```bash
curl -LsSf https://raw.githubusercontent.com/yuriti/clipit/main/install/install.sh | sh
```

Warte, bis es meldet, dass es fertig ist (2–10 Minuten). ClipIt öffnet sich von selbst; das **ClipIt**-Symbol ist unter
Windows im Startmenü, auf dem Mac in „Programme“, unter Linux im Anwendungsmenü. Auf diesem Weg bietet ClipIt beim
ersten Mal an, **ffmpeg** (das Videowerkzeug) mit **Fix** zu installieren; im Download oben ist es schon drin.

Beide Installationsprogramme sind kurz und offen: [install.ps1](../../../install/install.ps1), [install.sh](../../../install/install.sh).

## Wenn das System warnt

- **Windows: «Der Computer wurde durch Windows geschützt»** («Windows protected your PC», SmartScreen). Drücke
  **Weitere Informationen** (More info), dann **Trotzdem ausführen** (Run anyway).
- **Windows 11: Smart App Control blockiert ClipIt.** Nimm [eine Zeile im Terminal](#für-erfahrene-eine-zeile-im-terminal),
  bis ClipIt signiert ist.
- **Windows: Die Firewall fragt**, ob ClipIt das Netzwerk nutzen darf. Erlaube es für **private** Netzwerke: ClipIt braucht
  das, um sich auf deinem Handy zu öffnen. Ablehnen ist in Ordnung, wenn du das Handy nicht brauchst.
- **Mac: «ClipIt kann nicht geöffnet werden»**, «Apple konnte nicht überprüfen …» oder «Entwickler kann nicht überprüft
  werden». Öffne **Systemeinstellungen → Datenschutz & Sicherheit** (System Settings → Privacy & Security), scrolle
  nach unten und drücke **Dennoch öffnen** (Open Anyway) neben ClipIt.
- **Mac: «ClipIt möchte eingehende Netzwerkverbindungen akzeptieren»** – erlaube es, wenn du ClipIt auf dem Handy nutzen
  willst.
- **Das Antivirenprogramm** beschwert sich? ClipIt ist neu und noch nicht signiert, deshalb sind manche Antivirenprogramme
  vorsichtig damit. Sein Code ist offen, und die Prüfsummen jeder Datei stehen auf [der Release-Seite](https://github.com/yuriti/clipit/releases/latest)
  (`SHA256SUMS.txt`).

Weiter: [dein erster Clip](first-clip.md).
