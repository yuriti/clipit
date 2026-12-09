<!-- The source is the Russian README.md; translations: README.<language>.md, the same structure. A change to README.md
     changes README.en.md in the same PR; the other languages follow (each says it was translated automatically from
     the Russian original and links it and Weblate). Pictures: docs/images/. -->
<div align="center">

# ClipIt

**লম্বা স্ট্রিম থেকে বানান ছোট ক্লিপ আর একটি রিক্যাপ। বিনামূল্যে, আপনার নিজের কম্পিউটারে।**

<!-- languages -->
[Русский](README.md) · [English](README.en.md) · [Қазақша](README.kk.md) · [Oʻzbekcha](README.uz.md) · [Azərbaycanca](README.az.md) · [Кыргызча](README.ky.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Tiếng Việt](README.vi.md) · [Bahasa Indonesia](README.id.md) · [हिन्दी](README.hi.md) · **বাংলা** · [Español](README.es.md) · [Português](README.pt-BR.md) · [Deutsch](README.de.md)

> 🌐 এই পাতাটি স্বয়ংক্রিয়ভাবে অনুবাদ করা হয়েছে। এটিকে আরও ভালো করতে সাহায্য করুন: [Weblate](https://hosted.weblate.org/engage/clipit/) · [pull request](https://github.com/yuriti/clipit/pulls) · [মূল লেখা: Русский](README.md).

[![সর্বশেষ রিলিজ](https://img.shields.io/github/v/release/yuriti/clipit?label=release)](https://github.com/yuriti/clipit/releases/latest)
[![ডাউনলোড](https://img.shields.io/pepy/dt/clipit-app?label=downloads)](https://pepy.tech/projects/clipit-app)
[![স্টার](https://img.shields.io/github/stars/yuriti/clipit?style=flat)](https://github.com/yuriti/clipit/stargazers)
[![লাইসেন্স: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Python](https://img.shields.io/pypi/pyversions/clipit-app)](https://pypi.org/project/clipit-app/)
[![Weblate-এ অনুবাদ করুন](https://hosted.weblate.org/widget/clipit/svg-badge.svg)](https://hosted.weblate.org/engage/clipit/)

<img src="docs/images/demo.gif" alt="ClipIt: স্ট্রিমের রেকর্ডিং ভেতরে যায়, ClipIt সেরা মুহূর্তগুলো খুঁজে একে একে ভার্টিক্যাল ক্লিপ বানায়" width="820">

[**ClipIt ডাউনলোড করুন**](#ডাউনলোড) · [ধাপে ধাপে গাইড](docs/guide/bn/README.md) · [তুলনা](#অন্যদের-থেকে-clipit-কোথায়-আলাদা) · [প্রশ্ন](#প্রশ্ন)

</div>

---

আপনি ছয় ঘণ্টা স্ট্রিম করেছেন। তার মধ্যে কোথাও আছে পোস্ট করার মতো দশটা মুহূর্ত — কিন্তু সেগুলো খুঁজতে হলে পুরোটা আবার
দেখতে হবে। **ClipIt আপনার হয়ে সেটা দেখে নেয়।** Twitch বা YouTube রেকর্ডিংয়ের লিংক পেস্ট করুন, বা একটা ভিডিও ফাইল
বেছে নিন — ClipIt পুরো স্ট্রিম শোনে, সেরা মুহূর্তগুলো বাছে আর আপনাকে দেয় TikTok, Shorts আর Reels-এর জন্য **পোস্ট করার
জন্য তৈরি ভার্টিক্যাল ক্লিপ**, সাবটাইটেল আর ওপরে ওয়েবক্যাম সহ, সাথে YouTube-এর জন্য পুরো স্ট্রিমের **20–30 মিনিটের
রিক্যাপ**।

## এটা কী করে

| | |
|---|---|
| 🎬 **পোস্ট করার জন্য তৈরি ক্লিপ** | ভার্টিক্যাল 9:16, বড় সাবটাইটেল, শুরুতে একটা ছোট টাইটেল কার্ড আর গেমের ওপরে স্ট্রিমারের ওয়েবক্যাম। |
| ⏱️ **লম্বা স্ট্রিমেও সমস্যা নেই** | 6–12 ঘণ্টার রেকর্ডিং ভেতরে, সর্বোচ্চ 30টা ক্লিপ বাইরে। ক্লিপ একে একে আসে: বাকিগুলো তৈরি হওয়ার আগেই পোস্ট করা শুরু করুন। |
| 📺 **পুরো স্ট্রিমের রিক্যাপ** | YouTube-এর জন্য 20–30 মিনিটের ভিডিও: সেই স্ট্রিমই, শুধু দেখার মতো অংশগুলো রেখে ছোট করা। |
| 🗣️ **অনেক ভাষা** | রুশ, 25টা ইউরোপীয় ভাষা আর আরও কয়েক ডজন। ClipIt কথাকে লেখায় বদলায় আপনার কম্পিউটারেই। |
| 🔒 **আপনার ফাইল আপনার কাছেই থাকে** | ক্লিপ আপনার কম্পিউটারে তৈরি হয় আর সেখানেই থাকে। কোনো ওয়েবসাইটে কিছু আপলোড হয় না। |
| 💸 **বিনামূল্যে আর খোলা** | MIT লাইসেন্স: ব্যবহার করুন, শেয়ার করুন, ক্লায়েন্টদের জন্য ব্যবহার করুন। কোনো ওয়াটারমার্ক নেই, মিনিটের কোনো সীমা নেই। |

## কাজ করতে দেখুন

**লিংক পেস্ট করুন বা ফাইল বেছে নিন — আর প্রতিটা ধাপ দেখুন।** প্রতিটা ধাপ স্ক্রিনে থাকে: কথা থেকে লেখা, মুহূর্ত খোঁজা,
সেগুলোকে রেটিং দেওয়া, প্রতিটা ক্লিপ এডিট করা।

<img src="docs/images/new-request.gif" alt="নতুন রিকোয়েস্ট: একটা ভিডিও ফাইল বাছা হয়, ClipIt শুরু করে আর প্রতিটা ধাপ দেখায়" width="820">

**ক্লিপ একে একে আসে।** সরাসরি ClipIt-তে দেখুন, ডাউনলোড করুন, পোস্ট করুন।

<img src="docs/images/clips.png" alt="একটা স্ট্রিমের তৈরি ক্লিপ গ্রিডে" width="820">

**প্রতিটা ক্লিপের সাথে তার লেখা থাকে।** পড়ুন কী বলা হয়েছিল আর ClipIt কেন মুহূর্তটা বেছেছে।

<img src="docs/images/viewer.png" alt="একটা ক্লিপ তার ট্রান্সক্রিপ্টের পাশে চলছে" width="820">

**আর পুরো স্ট্রিমের রিক্যাপ** YouTube-এর জন্য, ক্লিপের পরে তৈরি হয়।

<img src="docs/images/recap.png" alt="ClipIt-তে স্ট্রিমের রিক্যাপ" width="820">

**লাইট বা ডার্ক** — যেমন আপনার কম্পিউটারে।

<img src="docs/images/dark.png" alt="ডার্ক থিমে ClipIt" width="820">

<sub>এই ছবিগুলোর স্ট্রিম ডেমোর জন্য বানানো: একটা ছোট গেম, ওয়েবক্যামের জায়গায় একটা কার্টুন মাসকট আর কম্পিউটারের গলা।
স্ক্রিনে কোনো আসল মানুষ নেই।</sub>

## বিনামূল্যে আর ওপেন সোর্স

- **ClipIt বিনামূল্যে।** পুরো প্রোগ্রামটা [MIT লাইসেন্সে](LICENSE) ওপেন সোর্স: নিজের জন্য, নিজের চ্যানেলের জন্য বা
  ক্লায়েন্টদের জন্য ব্যবহার করুন, বদলান আর শেয়ার করুন।
- **কোনো ওয়াটারমার্ক নেই, মিনিটের কোনো সীমা নেই, ClipIt-র কোনো সাবস্ক্রিপশন নেই।**
- **আপনি টাকা দেন শুধু AI-এর জন্য, আর তাও শুধু চাইলে।** স্ট্রিমের লেখা পড়ে মুহূর্ত বাছতে ClipIt-র একটা AI দরকার। সেটা
  হতে পারে আপনার নিজের কম্পিউটারে বিনামূল্যের AI, বা আপনার বেছে নেওয়া কোনো সার্ভিস — নিচে দেখুন।
- **আপনার ডেটা আপনার কাছেই থাকে।** ক্লিপ আপনার কম্পিউটারে তৈরি হয় আর সেখানেই থাকে। শুধু স্ট্রিমের লেখা যায় আপনার বেছে
  নেওয়া AI-এর কাছে। আপনার কম্পিউটারে বিনামূল্যের AI থাকলে কিছুই বাইরে যায় না।

## আপনার AI বেছে নিন: তিনটে উপায়

ClipIt কথাকে লেখায় বদলায় নিজেই, আপনার কম্পিউটারে। সেরা মুহূর্ত বাছতে সে একটা AI-কে জিজ্ঞেস করে। একটা উপায় বেছে নিন —
একটাই যথেষ্ট, আর যেকোনো সময় **Settings → AI** (সেটিংস → AI)-তে বদলাতে পারবেন।

| | কীভাবে | খরচ | কার জন্য ভালো |
|---|---|---|---|
| ⭐ **অ্যাকাউন্টের মাধ্যমে** | StreamMoment অ্যাকাউন্টে সাইন ইন করুন (Google, Twitch বা Telegram) আর ব্যালান্স টপ আপ করুন। ব্যস: কোনো চাবি নেই, কোনো সেটআপ নেই। | ব্যালান্স থেকে, যতটা ব্যবহার ততটা খরচ | সবার জন্য: সবচেয়ে সহজ উপায়। রেকর্ডিংয়ের **লিংক** পেস্ট করতেও এটা লাগে। [গাইড](docs/guide/bn/account.md) |
| 🔑 **আপনার নিজের চাবি** | আগে থেকেই OpenAI, Claude, Gemini বা OpenRouter ব্যবহার করেন? আপনার চাবি পেস্ট করুন, ClipIt সেটা সরাসরি ব্যবহার করবে। | আপনি সরাসরি সেই সার্ভিসকে টাকা দেন; কয়েকটার ফ্রি প্ল্যান আছে | যাঁরা আগে থেকেই কোনো AI সার্ভিস ব্যবহার করেন। [চাবি কোথায় পাবেন](docs/guide/bn/get-a-key.md) |
| 💻 **বিনামূল্যে, আপনার কম্পিউটারে** | Ollama বা LM Studio আর একটা Qwen মডেল ইনস্টল করুন; ClipIt নিজেই সেটা খুঁজে নেয়। | বিনামূল্যে | শক্তিশালী গ্রাফিক্স কার্ডওয়ালা কম্পিউটার। ক্লিপ দুর্বল হয়। [গাইড](docs/guide/bn/free-ai-on-your-computer.md) |

## ডাউনলোড

| আপনার কম্পিউটার | ডাউনলোড | সাইজ |
|---|---|---|
| **Windows 10 বা 11** (64-বিট) | [**Windows-এর জন্য ClipIt**](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip) (ইনস্টলার) | প্রায় 130 MB |
| **Mac** — Apple silicon (M1 আর নতুন) বা Intel, macOS 13+ | [**Mac-এর জন্য ClipIt**](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-mac.dmg) | প্রায় 270 MB |

সব Mac-এর জন্য একটাই ফাইল: ClipIt আপনার Mac-এর প্রসেসরের জন্য বানানো ভার্সন নিজেই চালু করে। কিছু ইনস্টল না করে Windows-এ:
[ZIP ফাইল](https://github.com/yuriti/clipit/releases/latest/download/ClipIt-windows.zip) — আনজিপ করুন আর
**ClipIt.exe** খুলুন।

ClipIt-র যা যা লাগে সব ভেতরেই আছে: প্রোগ্রাম, Python আর ক্যাপশনসহ ffmpeg। কথা চেনার অংশটা প্রথমবার চালু করার সময়
ডাউনলোড হয়, শুধু আপনার ভাষার জন্য (0.9–2.5 GB, একবারই): ClipIt একটা বোতাম **Fix** (ঠিক করুন) দিয়ে সেটা দিতে চায়।

**প্রথমবার সিস্টেম সতর্ক করে।** ClipIt-র এখনো ডিজিটাল সাইন নেই: Windows-এর সাইন আসবে একটু পরে, macOS-এর যত
তাড়াতাড়ি সম্ভব, আর তারপর এই সতর্কবার্তা চলে যাবে। ততদিন:

- **Windows** («Windows protected your PC»): **More info** → **Run anyway**।
- **Mac**: ClipIt একবার খুলুন, তারপর **System Settings → Privacy & Security** → **Open Anyway**।
- **Smart App Control চালু থাকা Windows 11** সাইন ছাড়া প্রোগ্রাম পুরোপুরি আটকে দেয়, আর ছাড়ার কোনো বোতাম নেই।
  নিচের এক লাইনের ইনস্টল ব্যবহার করুন: Smart App Control চালু থাকলেও এটা কাজ করে। ClipIt সাইন হয়ে গেলে সেখানে
  ডাউনলোডও কাজ করবে।

[প্রতিটা ধাপ, ছবি সহ](docs/guide/bn/install.md)।

### অভিজ্ঞ ব্যবহারকারীদের জন্য: টার্মিনালে এক লাইন

একই ClipIt, [uv](https://astral.sh/uv) দিয়ে আপনার ইউজার ফোল্ডারে ইনস্টল করা। এটা **Linux**-এও আর
**Smart App Control**-এর সঙ্গেও কাজ করে, আর উইন্ডো থেকে একইভাবে আপডেট হয়।

**Windows** — Start চাপুন, **PowerShell** টাইপ করুন, খুলুন আর পেস্ট করুন:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/yuriti/clipit/main/install/install.ps1 | iex"
```

**Mac বা Linux** — **Terminal** খুলুন আর পেস্ট করুন:

```bash
curl -LsSf https://raw.githubusercontent.com/yuriti/clipit/main/install/install.sh | sh
```

Enter চাপুন আর কয়েক মিনিট অপেক্ষা করুন। অ্যাডমিনিস্ট্রেটর পাসওয়ার্ড লাগে না। একটা **ClipIt** আইকন আসে — Windows-এ
ডেস্কটপে আর Start মেনুতে, Mac-এ Applications-এ, Linux-এ অ্যাপ্লিকেশন মেনুতে।

## তিন ধাপে আপনার প্রথম ক্লিপ

1. **একটা AI বেছে নিন** — প্রথমবার উইন্ডো তিনটে উপায় দেখায় ([কোনটা?](docs/guide/bn/connect-ai.md))।
2. Twitch বা YouTube রেকর্ডিংয়ের **লিংক পেস্ট করুন**, বা আপনার কম্পিউটার থেকে একটা ভিডিও ফাইল বেছে নিন।
3. **অপেক্ষা করুন।** ক্লিপ একে একে আসে: দেখুন, ডাউনলোড করুন, পোস্ট করুন।

প্রথমবার ClipIt আপনার কম্পিউটার পরীক্ষা করে আর যা নেই তা একটা বোতাম **Fix** (ঠিক করুন) দিয়ে ঠিক করে দিতে চায়।
[প্রথম ক্লিপ, ধাপে ধাপে](docs/guide/bn/first-clip.md)।

## ধাপে ধাপে গাইড

যাঁরা এসবে একেবারে নতুন তাঁদের জন্য — প্রতিটা ধাপ, ছবি সহ:

| | |
|---|---|
| [Windows, Mac বা Linux-এ ইনস্টল](docs/guide/bn/install.md) | আর সিস্টেম সতর্ক করলে কী করবেন |
| [আপনার প্রথম ক্লিপ](docs/guide/bn/first-clip.md) | লিংক বা ফাইল থেকে তৈরি ক্লিপ পর্যন্ত |
| [কোন AI বেছে নেবেন](docs/guide/bn/connect-ai.md) | তিনটে উপায়, পাশাপাশি |
| [আপনার কম্পিউটারে বিনামূল্যের AI](docs/guide/bn/free-ai-on-your-computer.md) | Qwen সহ Ollama বা LM Studio: কোন মডেল আপনার গ্রাফিক্স কার্ডে চলবে |
| [চাবি কোথায় পাবেন](docs/guide/bn/get-a-key.md) | কোন সার্ভিসের ফ্রি বা সস্তা প্ল্যান আছে, ধাপে ধাপে |
| [StreamMoment অ্যাকাউন্ট](docs/guide/bn/account.md) | সাইন ইন, ব্যালান্স |
| [ফোনে ClipIt](docs/guide/bn/phone.md) | QR কোড স্ক্যান করে ফোনে ক্লিপ দেখুন |
| [কথা আর ভাষা](docs/guide/bn/speech-and-languages.md) | ClipIt কোন কোন ভাষা বোঝে |
| [আপডেট আর মুছে ফেলা](docs/guide/bn/update-and-remove.md) | |
| [কিছু একটা গোলমাল হয়েছে](docs/guide/bn/troubleshooting.md) | কম্পিউটার পরীক্ষা, **Fix**, **Report a problem** (সমস্যার কথা জানান) |

## অন্যদের থেকে ClipIt কোথায় আলাদা

সবচেয়ে বেশি ব্যবহৃত ওপেন-সোর্স ক্লিপার, প্রতিটা প্রজেক্টের নিজের কোড আর ডকুমেন্টেশন অনুযায়ী, **নভেম্বর 2026 পর্যন্ত**।
এগুলো ভালো প্রজেক্ট, প্রতিটা নিজের কাজের জন্য বানানো; এই টেবিল শুধু দেখায় ClipIt কোথায় আলাদা। কিছু বদলেছে?
[আমাদের জানান](https://github.com/yuriti/clipit/issues/new?template=bug.yml), আমরা টেবিল ঠিক করে দেব।

| | **ClipIt** | [openshorts](https://github.com/mutonby/openshorts) | [SupoClip](https://github.com/FujiwaraChoki/supoclip) | [PeakCut](https://github.com/haziqahmedqasmi/PeakCut) | [FunClip](https://github.com/modelscope/FunClip) |
|---|---|---|---|---|---|
| লাইসেন্স | **MIT** | MIT (`cloud/` ফোল্ডারের নিজস্ব লাইসেন্স আছে) | নন-কমার্শিয়াল সোর্স লাইসেন্স | MIT | MIT |
| পুরো 6–12 ঘণ্টার স্ট্রিম | **হ্যাঁ** | ডিফল্টে প্রতি কাজে 60 মিনিট | ডিফল্টে 90 মিনিট | দৈর্ঘ্যের কোনো সীমা বলা নেই | স্ট্রিমের জন্য বানানো নয় |
| পুরো স্ট্রিমের লম্বা রিক্যাপ | **হ্যাঁ, 20–30 মিনিট** | না | না (এর «recap» একটা ছোট ক্লিপ) | না | না |
| রুশ কথা | **GigaAM-v3, রুশের জন্য বানানো** | Whisper বা Parakeet v3 | AssemblyAI বা Whisper | না (Parakeet v2, শুধু ইংরেজি) | না (চীনা আর ইংরেজি) |
| ভার্টিক্যাল ফ্রেমে স্ট্রিমারের ওয়েবক্যাম | **হ্যাঁ** | না | গেমিং মোড, ডিফল্টে বন্ধ | হ্যাঁ | ভার্টিক্যাল ক্লিপ নেই |
| ডিফল্টে কথা থেকে লেখা | **আপনার কম্পিউটারে, বিনামূল্যে** | আপনার কম্পিউটারে | AssemblyAI, একটা পেইড সার্ভিস | আপনার কম্পিউটারে | আপনার কম্পিউটারে |
| কীভাবে চালু করবেন | **নিজস্ব উইন্ডো আর আইকন: Windows আর Mac-এর জন্য ডাউনলোড, অথবা এক লাইন** | Docker-এ ওয়েব পেজ | Docker-এ ওয়েব পেজ | ওয়েব পেজ | ওয়েব পেজ |

## প্রশ্ন

<details>
<summary><b>এটা কি সত্যিই বিনামূল্যে?</b></summary>

হ্যাঁ। ClipIt নিজে কিছুই নেয় না আর এর কোনো সীমা নেই। একমাত্র সম্ভাব্য খরচ হলো সেই AI যা মুহূর্ত বাছে: আপনার নিজের
কম্পিউটারে বিনামূল্যে, অথবা আপনার বেছে নেওয়া সার্ভিসকে টাকা (StreamMoment অ্যাকাউন্ট দিয়ে বা আপনার নিজের চাবি দিয়ে)।
</details>

<details>
<summary><b>আমার কি শক্তিশালী কম্পিউটার লাগবে?</b></summary>

গ্রাফিক্স কার্ড লাগে না: ClipIt সাধারণ কম্পিউটারেও চলে, শুধু ধীরে। NVIDIA কার্ড কথা থেকে লেখা দ্রুত করে। ব্যতিক্রম হলো
আপনার নিজের কম্পিউটারে বিনামূল্যের AI — সেটার শক্তিশালী গ্রাফিক্স কার্ড লাগে
([কোনটা](docs/guide/bn/free-ai-on-your-computer.md))। ডিস্কে খালি জায়গা: অন্তত 5 GB, 6 ঘণ্টার স্ট্রিমের জন্য 20 GB।
</details>

<details>
<summary><b>কতক্ষণ লাগে?</b></summary>

Apple silicon-এর Mac-এ, গ্রাফিক্স কার্ড ছাড়া মাপা হয়েছে: 2.35 ঘণ্টার একটা Twitch রেকর্ডিংয়ে মুহূর্ত খুঁজতে প্রায় 6
মিনিট লেগেছে, তারপর প্রতি ক্লিপে প্রায় 1 মিনিট; 10.7 মিনিটের রিক্যাপে লেগেছে 6.5 মিনিট। রিকোয়েস্ট শুরুর আগে ClipIt
দেখায় কতক্ষণ লাগা উচিত।
</details>

<details>
<summary><b>কোন কোন সিস্টেমে চলে?</b></summary>

Windows 10 (ভার্সন 1809) বা নতুন, 64-বিট; Apple silicon আর Intel-এ macOS 13 বা নতুন (Apple silicon-এ ClipIt macOS 14 থেকে সরাসরি চলে; macOS 13-এ নিজের Intel ভার্সন Rosetta-র মাধ্যমে চালায়, ধীরে); Linux (এক
লাইনে ইনস্টল)। Windows 11 আর Apple silicon-এর Mac-এ পরীক্ষা করা হয়েছে; Intel Mac (শুধু Rosetta-র মাধ্যমে) আর Linux
ডেস্কটপ এখনো পরীক্ষা করা হয়নি।
</details>

<details>
<summary><b>এটা কোন কোন ভাষা বোঝে?</b></summary>

রুশ, 25টা ইউরোপীয় ভাষা আর আরও কয়েক ডজন। ClipIt স্ট্রিমের ভাষা নিজেই চিনে নেয়।
[বিস্তারিত](docs/guide/bn/speech-and-languages.md)।
</details>

<details>
<summary><b>আমি কি ক্লিপগুলো আমার ক্লায়েন্টদের জন্য ব্যবহার করতে পারি?</b></summary>

হ্যাঁ। MIT লাইসেন্স যেকোনো ব্যবহারের অনুমতি দেয়, বাণিজ্যিকও: স্ট্রিমারদের জন্য ক্লিপিং, এজেন্সি, আপনার নিজের চ্যানেল।
যে স্ট্রিমারের স্ট্রিম থেকে ক্লিপ বানাচ্ছেন, তাঁর অধিকারকে সম্মান করুন।
</details>

<details>
<summary><b>আমার ক্লিপ কোথায় যায়? কিছু কি আপলোড হয়?</b></summary>

ক্লিপ আপনার কম্পিউটারেই থাকে। আপনার নিজের ভিডিও ফাইল কখনো বাইরে যায় না। লিংক আনা হয় StreamMoment অ্যাকাউন্টের মাধ্যমে:
তার সার্ভার রেকর্ডিংটা টুকরো টুকরো করে ClipIt-কে দেয় আর কিছুই জমা রাখে না। স্ট্রিমের লেখা যায় শুধু আপনার বেছে নেওয়া
AI-এর কাছে। AI সার্ভিসের চাবি আপনার কম্পিউটারেই থাকে আর কখনো লগ বা সমস্যার রিপোর্টে দেখা যায় না।
</details>

<details>
<summary><b>এটা কি নিজে থেকে TikTok বা YouTube-এ পোস্ট করে?</b></summary>

এখনো না: আপনি ক্লিপ ডাউনলোড করে নিজে পোস্ট করেন। Settings → About → «Coming» (সেটিংস → পরিচিতি → আসছে) দেখায় কী
কী পরিকল্পনায় আছে।
</details>

<details>
<summary><b>কিছু একটা কাজ করছে না।</b></summary>

Settings → **Computer check** → **Fix** (সেটিংস → কম্পিউটার পরীক্ষা → ঠিক করুন) বেশিরভাগ সমস্যার সমাধান করে। তবুও
আটকে আছেন? Settings → Computer check → **Report…**: ClipIt আপনার চাবিগুলো বাদ দিয়ে একটা রিপোর্ট তৈরি করে আর GitHub-এ
একটা পেজ খোলে; নিজে থেকে কিছুই পাঠানো হয় না।
[কী চেষ্টা করবেন](docs/guide/bn/troubleshooting.md)।
</details>

## ClipIt অনুবাদে সাহায্য করুন

ClipIt-র উইন্ডো আপনার কম্পিউটারের ভাষায় কথা বলে। অনুবাদ করেন মানুষেরা, [Weblate](https://hosted.weblate.org/engage/clipit/)-এ
— প্রোগ্রামিং জানার দরকার নেই: পেজটা খুলুন, আপনার ভাষা বেছে নিন, কয়েকটা লাইন অনুবাদ করুন। এই পেজের অনুবাদগুলো
স্বয়ংক্রিয়ভাবে করা; কোনো ভুল চোখে পড়লে pull request-এ ঠিক করে দিন। [অনুবাদ কীভাবে কাজ করে](docs/translations.md)।

[![অনুবাদের অবস্থা](https://hosted.weblate.org/widget/clipit/multi-auto.svg)](https://hosted.weblate.org/engage/clipit/)

## StreamMoment

ClipIt বানায় [StreamMoment](https://streammoment.tv) টিম। StreamMoment অ্যাকাউন্ট হলো ClipIt-কে AI দেওয়ার আর রেকর্ডিংয়ের
লিংক পেস্ট করার সবচেয়ে সহজ উপায়; ClipIt এটা ছাড়াও কাজ করে।

- [সমস্যার কথা জানান](https://github.com/yuriti/clipit/issues/new?template=bug.yml) · [আইডিয়া দিন](https://github.com/yuriti/clipit/issues/new?template=feature.yml)
- [অভিজ্ঞ ব্যবহারকারীদের জন্য](docs/advanced.md): Docker, প্রতিটা AI সার্ভিস, কথার মডেল, চাবি, কমান্ড
- [পরিবর্তন](CHANGELOG.md) · [অবদান রাখুন](CONTRIBUTING.md) · [নিরাপত্তা](SECURITY.md)
- ClipIt ভালো লেগেছে? [Boosty-তে সমর্থন করুন](https://boosty.to/smtv) আর রিপোজিটরিতে একটা ⭐ দিন — এতে অন্যরা এটা খুঁজে
  পায়।

লাইসেন্স: [MIT](LICENSE)।
