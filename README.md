# CRUD MySQL dengan Kriptografi Simetris Stream XOR

\*\*Nama:\*\* Ihsan Maulana AL Zidni

\*\*NIM:\*\* 260401020085

\*\*Mata Kuliah:\*\* Kriptografi dan Steganografi

\*\*Tugas:\*\* Sesi 6 - CRUD

**Tugas Sesi 6 – Implementasi Kriptografi**

Aplikasi CLI (Python) untuk simulasi **Create, Read, Update, Delete** pada database MySQL.
Data sensitif (`nik`, `no\\\_hp`, `alamat`) dienkripsi dengan **Stream XOR** sebelum masuk ke
database dan didekripsi saat ditampilkan. Jadi, kalau isi database bocor, data tidak bisa dibaca tanpa kunci.

## Struktur Proyek

```
crud-stream-xor/
├── app.py            # aplikasi CLI (menu CRUD + koneksi MySQL)
├── stream\\\_xor.py     # implementasi cipher Stream XOR
├── dump\\\_mysql.sql    # dump database (struktur + data contoh terenkripsi)
├── requirements.txt  # dependensi Python
└── README.md
```

## Penjelasan Stream XOR

Stream cipher mengenkripsi data bit demi bit dengan men-XOR plaintext dengan **keystream**.

1. **Keystream** dibangkitkan dari `kunci + nonce` dengan hash SHA-256 mode counter:
`blok\\\_i = SHA256(kunci || nonce || i)`, lalu blok-blok disambung sepanjang plaintext.
2. **Enkripsi:** `ciphertext = plaintext XOR keystream`
3. **Dekripsi:** `plaintext = ciphertext XOR keystream` (XOR dua kali mengembalikan data asli, sehingga cipher ini simetris).
4. **Nonce acak 8 byte** dibuat untuk setiap field yang dienkripsi. Plaintext yang sama jadi menghasilkan ciphertext berbeda, dan keystream tidak pernah dipakai ulang (reuse keystream adalah kelemahan fatal stream cipher).
5. Yang disimpan di database: `Base64(nonce || ciphertext)`.

Contoh:

|Plaintext|Tersimpan di DB|
|-|-|
|`081234567890`|`b7q/JI+Nl6LEkzte3JCPQUl+RQ4=`|

### Alur CRUD

|Operasi|Yang terjadi|
|-|-|
|**Create**|input → enkripsi field sensitif → `INSERT`|
|**Read**|`SELECT` → dekripsi → tampilkan (menu 6 menampilkan data mentah terenkripsi)|
|**Update**|input baru → enkripsi ulang (nonce baru) → `UPDATE`; field yang dikosongkan tidak diubah|
|**Delete**|konfirmasi → `DELETE`|

> \\\*\\\*Catatan keamanan:\\\*\\\* Stream XOR di sini untuk keperluan pembelajaran. Cipher ini tidak punya autentikasi
> (data bisa dimodifikasi tanpa terdeteksi). Untuk produksi gunakan AES-GCM atau ChaCha20-Poly1305,
> dan simpan kunci di secret manager, bukan di kode.

## Panduan Menjalankan

### 1\. Prasyarat

* Python 3.8+
* MySQL / MariaDB server yang sudah berjalan

### 2\. Clone dan install dependensi

```bash
git clone <url-repo-kamu>
cd crud-stream-xor
pip install -r requirements.txt
```

### 3\. Import database

```bash
mysql -u root -p < dump\\\_mysql.sql
```

Perintah ini membuat database `kripto\\\_crud`, tabel `pegawai`, dan 3 data contoh terenkripsi.

### 4\. Atur koneksi (opsional, sesuaikan dengan MySQL kamu)

Default: host `localhost`, port `3306`, user `root`, password kosong, database `kripto\\\_crud`.

Linux/macOS:

```bash
export DB\\\_USER=root
export DB\\\_PASSWORD=passwordmu
```

Windows (PowerShell):

```powershell
$env:DB\\\_USER="root"
$env:DB\\\_PASSWORD="passwordmu"
```

### 5\. Jalankan

```bash
python app.py
```

Masukkan kunci enkripsi saat diminta. Untuk data contoh dari dump, kuncinya:

```
kunci-rahasia-123
```

(Bisa juga lewat environment variable `APP\\\_KEY`.) Jika kunci salah, data tampil sebagai
"gagal dekripsi" atau berupa karakter acak, dan itu menunjukkan enkripsi bekerja.

### 6\. Uji modul kriptografi saja

```bash
python stream\\\_xor.py
```

## Contoh Penggunaan

```
===== CRUD MySQL + Stream XOR =====
1. Create  (tambah data)
2. Read    (semua data, didekripsi)
...
Pilih menu: 2

\\\[1] Budi Santoso
    nik   : 3171010101900001
    no\\\_hp : 081234567890
    alamat: Jl. Merdeka No. 10, Jakarta

Pilih menu: 6      <- melihat isi sebenarnya di database

\\\[1] Budi Santoso
    nik   : IZdedIslLGdF58qHePu3xeVzDjX/F7Yd
    ...
```

