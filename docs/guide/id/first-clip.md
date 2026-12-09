<!-- languages -->
[Русский](../first-clip.md) · [English](../en/first-clip.md) · [Қазақша](../kk/first-clip.md) · [Oʻzbekcha](../uz/first-clip.md) · [Azərbaycanca](../az/first-clip.md) · [Кыргызча](../ky/first-clip.md) · [简体中文](../zh-CN/first-clip.md) · [日本語](../ja/first-clip.md) · [한국어](../ko/first-clip.md) · [Tiếng Việt](../vi/first-clip.md) · **Bahasa Indonesia** · [हिन्दी](../hi/first-clip.md) · [বাংলা](../bn/first-clip.md) · [Español](../es/first-clip.md) · [Português](../pt-BR/first-clip.md) · [Deutsch](../de/first-clip.md)

> 🌐 Halaman ini diterjemahkan secara otomatis. Bantu kami memperbaikinya: [Weblate](https://hosted.weblate.org/engage/clipit/) · [pull request](https://github.com/yuriti/clipit/pulls) · [Versi asli: Русский](../first-clip.md).

# Klip pertamamu

<img src="../../images/new-request.gif" alt="Permintaan baru: file video dipilih, ClipIt mulai dan menampilkan setiap langkah" width="820">

## 1. Pilih AI (sekali saja)

ClipIt mengubah ucapan di stream menjadi teks di komputermu, lalu AI membaca teks itu dan memilih momen. Saat pertama kali,
ClipIt menampilkan tiga cara untuk memberinya AI. Yang paling mudah adalah akun StreamMoment. Belum yakin? Baca
[AI mana yang dipilih](connect-ai.md).

## 2. Berikan stream ke ClipIt

Di layar utama («What shall we cut into clips?» — Apa yang mau kita potong jadi klip?):

- **Link** — tempel link rekaman di Twitch (`twitch.tv/videos/…`) atau YouTube. Link memerlukan
  [akun StreamMoment](account.md): server-nya mengambil rekaman untuk ClipIt dan tidak menyimpan apa pun.
- **File** — tekan tombol file atau **A file from this computer** (File dari komputer ini) dan pilih video. File tidak
  memerlukan akun dan tidak pernah keluar dari komputermu.

Tekan **Enter** atau tombol panah.

## 3. Lihat prosesnya

Permintaan terbuka di sebelah kanan daftar. **Progress** (Kemajuan) menunjukkan langkah dan waktunya:

1. **Speech to text** (Ucapan menjadi teks) — di komputermu; stream 2 jam butuh beberapa menit.
2. **Finding moments** (Mencari momen) dan **rating** (penilaian) — AI membaca teksnya.
3. **Montage** (Penyuntingan) — setiap klip dipotong, dibingkai 9:16, diberi teks dan kartu judul.
4. **Recap** (Rangkuman) — setelah klip, video 20–30 menit dari seluruh stream.

Kamu boleh menutup jendela: ClipIt akan bertanya apakah mau lanjut di latar belakang. **Pause** (Jeda) menghentikan
pekerjaan; **Continue** (Lanjutkan) meneruskan dari langkah yang sama.

## 4. Ambil klipnya

Klip muncul satu per satu di bawah rangkuman. Klik sebuah klip untuk menontonnya di samping teksnya dan melihat mengapa
ClipIt memilihnya. Unduh dengan tombol unduh lalu unggah.

<img src="../../images/viewer.png" alt="Klip yang diputar di samping transkripnya" width="820">

Di mana file-nya? Di folder milik ClipIt di komputermu; tombol unduh menyimpan salinannya di tempat yang kamu mau.

## Perlu diketahui

- Stream 6–12 jam menghasilkan hingga 30 klip. Stream yang pendek atau sepi mungkin hanya menghasilkan beberapa, atau
  tidak sama sekali: ClipIt hanya menyimpan momen yang dinilai bagus oleh AI.
- Sebelum permintaan dimulai, ClipIt menunjukkan perkiraan lamanya.
- Ada yang berhenti? Lihat [ada yang tidak beres](troubleshooting.md).
