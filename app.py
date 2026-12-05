"""
app.py
======
Aplikasi CLI simulasi CRUD (Create, Read, Update, Delete) pada database
MySQL dengan kriptografi simetris Stream XOR.

Kolom sensitif (NIK, no HP, alamat) dienkripsi SEBELUM disimpan ke
database dan didekripsi SETELAH dibaca. Kolom `nama` sengaja dibiarkan
plaintext agar mudah dicari/dibaca.

Konfigurasi koneksi lewat environment variable (ada nilai default):
    DB_HOST (localhost) | DB_PORT (3306) | DB_USER (root)
    DB_PASSWORD ("")    | DB_NAME (kripto_crud)
Kunci enkripsi lewat APP_KEY, jika tidak diset akan diminta saat start.
"""

import os
import sys
from getpass import getpass

import mysql.connector
from mysql.connector import Error

from stream_xor import decrypt, encrypt

ENC_FIELDS = ("nik", "no_hp", "alamat")


def connect():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "kripto_crud"),
    )


def tampil_baris(row, key, mentah=False):
    id_, nama, nik, hp, alamat = row[:5]
    if mentah:
        print(f"[{id_}] {nama}\n    nik   : {nik}\n    no_hp : {hp}\n    alamat: {alamat}")
        return
    try:
        nik, hp, alamat = decrypt(nik, key), decrypt(hp, key), decrypt(alamat, key)
    except Exception:
        nik = hp = alamat = "(gagal dekripsi - kunci salah?)"
    print(f"[{id_}] {nama}\n    nik   : {nik}\n    no_hp : {hp}\n    alamat: {alamat}")


# ---------------------------- CREATE ---------------------------------
def create(conn, key):
    print("\n== TAMBAH DATA ==")
    nama = input("Nama   : ").strip()
    nik = input("NIK    : ").strip()
    hp = input("No HP  : ").strip()
    alamat = input("Alamat : ").strip()
    if not nama:
        print("Nama tidak boleh kosong.")
        return
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO pegawai (nama, nik, no_hp, alamat) VALUES (%s,%s,%s,%s)",
        (nama, encrypt(nik, key), encrypt(hp, key), encrypt(alamat, key)),
    )
    conn.commit()
    print(f"Berhasil. Data tersimpan terenkripsi dengan id {cur.lastrowid}.")


# ----------------------------- READ ----------------------------------
def read_all(conn, key, mentah=False):
    cur = conn.cursor()
    cur.execute("SELECT id, nama, nik, no_hp, alamat FROM pegawai ORDER BY id")
    rows = cur.fetchall()
    print("\n== DATA " + ("TERENKRIPSI (RAW DB)" if mentah else "(SUDAH DIDEKRIPSI)") + " ==")
    if not rows:
        print("(kosong)")
    for r in rows:
        tampil_baris(r, key, mentah)


def read_one(conn, key):
    try:
        id_ = int(input("\nMasukkan id: "))
    except ValueError:
        print("Id harus angka.")
        return
    cur = conn.cursor()
    cur.execute("SELECT id, nama, nik, no_hp, alamat FROM pegawai WHERE id=%s", (id_,))
    row = cur.fetchone()
    if row:
        tampil_baris(row, key)
    else:
        print("Data tidak ditemukan.")


# ---------------------------- UPDATE ---------------------------------
def update(conn, key):
    try:
        id_ = int(input("\nId yang diubah: "))
    except ValueError:
        print("Id harus angka.")
        return
    cur = conn.cursor()
    cur.execute("SELECT id, nama, nik, no_hp, alamat FROM pegawai WHERE id=%s", (id_,))
    row = cur.fetchone()
    if not row:
        print("Data tidak ditemukan.")
        return
    print("Data saat ini:")
    tampil_baris(row, key)
    print("(kosongkan input untuk tidak mengubah)")
    nama = input("Nama baru   : ").strip() or row[1]
    nik = input("NIK baru    : ").strip()
    hp = input("No HP baru  : ").strip()
    alamat = input("Alamat baru : ").strip()
    # Jika kosong, pertahankan ciphertext lama (tidak perlu dienkripsi ulang)
    nik_enc = encrypt(nik, key) if nik else row[2]
    hp_enc = encrypt(hp, key) if hp else row[3]
    alamat_enc = encrypt(alamat, key) if alamat else row[4]
    cur.execute(
        "UPDATE pegawai SET nama=%s, nik=%s, no_hp=%s, alamat=%s WHERE id=%s",
        (nama, nik_enc, hp_enc, alamat_enc, id_),
    )
    conn.commit()
    print("Data berhasil diperbarui.")


# ---------------------------- DELETE ---------------------------------
def delete(conn):
    try:
        id_ = int(input("\nId yang dihapus: "))
    except ValueError:
        print("Id harus angka.")
        return
    if input(f"Yakin hapus id {id_}? (y/n): ").lower() != "y":
        print("Dibatalkan.")
        return
    cur = conn.cursor()
    cur.execute("DELETE FROM pegawai WHERE id=%s", (id_,))
    conn.commit()
    print("Data dihapus." if cur.rowcount else "Data tidak ditemukan.")


# ----------------------------- MAIN ----------------------------------
MENU = """
===== CRUD MySQL + Stream XOR =====
1. Create  (tambah data)
2. Read    (semua data, didekripsi)
3. Read    (satu data berdasarkan id)
4. Update  (ubah data)
5. Delete  (hapus data)
6. Lihat data mentah di DB (terenkripsi)
0. Keluar
"""


def main():
    key = os.getenv("APP_KEY") or getpass("Masukkan kunci enkripsi: ")
    if not key:
        sys.exit("Kunci tidak boleh kosong.")
    try:
        conn = connect()
    except Error as e:
        sys.exit(f"Gagal konek ke MySQL: {e}")

    aksi = {
        "1": lambda: create(conn, key),
        "2": lambda: read_all(conn, key),
        "3": lambda: read_one(conn, key),
        "4": lambda: update(conn, key),
        "5": lambda: delete(conn),
        "6": lambda: read_all(conn, key, mentah=True),
    }
    while True:
        print(MENU)
        pilih = input("Pilih menu: ").strip()
        if pilih == "0":
            break
        fn = aksi.get(pilih)
        try:
            fn() if fn else print("Menu tidak valid.")
        except Error as e:
            print(f"Error database: {e}")
    conn.close()
    print("Sampai jumpa.")


if __name__ == "__main__":
    main()
