# ✨ AI Hand Gesture Studio by Faqih Sofyan

Aplikasi deteksi gestur tangan (*Hand Gesture Recognition*) real-time berteknologi **Computer Vision & AI** oleh **[Faqih Sofyan](https://github.com/faqihsofyan12-ui)** yang terinspirasi dari tren TikTok `@aplinsurs`.

Proyek ini telah dikembangkan dengan **2 Mode Lengkap**:

1. 🌐 **Versi Web Modern (`Vue.js 3 + Vite + MediaPipe Web`)** — Bisa langsung dibuka di browser tanpa install Python!
2. 💻 **Versi Desktop Python (`OpenCV + Pygame + MediaPipe`)** — Versi klasik untuk performa maksimal di lokal.

---

## 🔥 Fitur Unggulan

### ✌️ 1. Gestur Peace (V-Sign) -> Efek "Foto Kita Blur"

* **Visual**: Layar otomatis terkena *Gaussian & Motion Blur* estetik seolah-olah kamera tidak fokus.
* **Audio Trigger**: Langsung menyanyikan bagian reff/chorus dari lagu **Sal Priadi - Foto Kita Blur** (*"Foto kita blur... tapi banyak yang aku ingat..."*) tanpa jeda intro!
* **Teks HUD**: Muncul teks *"Foto kita"* yang berubah menjadi *"Foto kita blur"* saat gestur ditahan.

### ✊ 2. Gestur Kepal Tangan (Salam Merdeka) -> Efek Red Anthem

* **Visual**: Layar diberi warna lapisan merah/peach menyala (*red overlay gradient*) dengan *glow effect* di pinggiran kamera.
* **Audio Trigger**: Langsung memutar audio spesial bernuansa merah seketika di milidetik ke-0 (*zero delay*).
* **Teks HUD**: Muncul teks tebal putih dengan garis tepi merah menyala **"🔥 SALAM MERDEKA !!!"** disertai animasi berdenyut (*pulse animation*).

### 🎯 3. Smart 1-Hand Priority Mode (Anti-Salah Deteksi)

* Sistem dikonfigurasi secara pintar untuk fokus pada **1 tangan aktif teratas (`maxNumHands: 1`)**.
* **Proteksi Tangan Pegang HP**: Jika kamu merekam layar laptop menggunakan ponsel, tangan yang memegang ponsel di bagian bawah kamera (*wrist near bottom edge*) **tidak akan salah terdeteksi** sebagai gestur kepal tangan!

---

## 🚀 Cara Setup & Menjalankan di Laptop / Komputer

Kamu bisa memilih salah satu dari 2 cara di bawah ini (versi Web atau versi Python):

### Opsi A: Versi Web Modern (Sangat Direkomendasikan! 🌐)

Versi Web dibuat menggunakan **Vue.js 3 + Vite** dengan antarmuka kaca modern (*Glassmorphism*).

#### 1. Persyaratan

* **Node.js** (Versi 18 atau lebih baru) — Download di [nodejs.org](https://nodejs.org)

#### 2. Cara Install & Jalan

Buka terminal / command prompt di folder proyek ini, lalu jalankan:

```bash
# 1. Masuk ke folder web
cd web

# 2. Install semua dependensi
npm install

# 3. Jalankan server lokal (Development)
npm run dev
```

After running `npm run dev`, buka browser kamu (Chrome/Edge/Firefox) di alamat yang muncul, biasanya:
👉 **http://localhost:5173/**

Klik **"Aktifkan Kamera"** dan langsung tunjukkan gestur **✌️ Peace** atau **✊ Kepal Tangan** ke kamera!

---

### Opsi B: Versi Desktop Python (OpenCV + Pygame 🐍)

Versi Python cocok jika kamu ingin bereksperimen langsung dengan skrip Computer Vision murni.

#### 1. Persyaratan

* **Python** (Versi 3.8 – 3.11) — Download di [python.org](https://python.org)

#### 2. Cara Install & Jalan

Buka terminal / command prompt di folder utama proyek, lalu jalankan:

```bash
# 1. Install library Python yang dibutuhkan
pip install -r requirements.txt

# 2. Jalankan aplikasi kamera
python blur.py
```

#### 🎮 Kontrol Keyboard (Versi Python)

| Tombol                        | Fungsi                                                                              |
| :---------------------------- | :---------------------------------------------------------------------------------- |
| **`[S]`**             | Mengambil & menyimpan foto (*Screenshot*) dengan flash ke folder `screenshots/` |
| **`[H]`**             | Menampilkan / menyembunyikan garis kerangka tangan (*Hand Skeleton HUD*)          |
| **`[Q]` / `[ESC]`** | Keluar dari aplikasi                                                                |

---

## 📂 Struktur Proyek

```text
foto-kita-blur/
├── blur.py                 # Core logic Python (OpenCV + Pygame + MediaPipe)
├── requirements.txt        # Dependensi Python (opencv-python, mediapipe, pygame, dll)
├── sounds/                 # Folder audio untuk versi Python (peace.mp3 & jokowi.mp3)
├── screenshots/            # Folder otomatis penyimpanan hasil foto [S]
└── web/                    # Folder Aplikasi Web Vue.js 3
    ├── public/             # File statis & audio (peace.mp3, jokowi.mp3)
    ├── src/
    │   ├── components/     # Komponen Vue (CameraView, ControlPanel, GestureHUD)
    │   ├── composables/    # Logika deteksi tangan & efek blur AI
    │   └── index.css       # Styling Glassmorphism & efek warna
    └── package.json        # Dependensi Node.js
```

---

## 🛠️ Teknologi yang Digunakan

* **Vue.js 3 + Vite** (Web UI Framework & Tooling)
* **MediaPipe Hands** (Real-time 21-point Hand Skeleton Landmark Tracking)
* **OpenCV (`cv2`)** & **NumPy** (Image Processing & Matrix Remap)
* **Pygame Mixer** (Zero-latency Dynamic Audio Triggering)
* **CSS3 Glassmorphism** & **Canvas 2D API** (Modern Web Effects)

---

## 📄 Lisensi & Kredit

* **Developer & Maintainer**: **[Faqih Sofyan](https://github.com/faqihsofyan12-ui)** (Web Vue.js 3 Edition, Jokowi Effect, Auto-reff audio trigger, & Smart 1-Hand Priority Mode).
* **Inspirasi & Ide Awal**:  skrip dasar oleh `@claramiadevira`.
