import json
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="Trilogi Kopi",
    page_icon="☕",
    layout="wide",
)

DATA_FILE = Path("trilogi_kopi_data.json")

DEFAULT_DATA = {
    "profil": {
        "nama": "Trilogi Kopi",
        "tagline": "Rasa, Ruang, dan Cerita dalam Setiap Seduhan",
        "alamat": "Jl. Cerita Senja No. 27, Bogor",
        "jam_buka": "07.00 - 22.30 WIB",
        "kontak": "@trilogikopi.id",
        "tentang": (
            "Trilogi Kopi berangkat dari tiga elemen utama: biji kopi nusantara "
            "pilihan, presisi penyeduhan, dan ruang hangat untuk berbagi cerita."
        ),
    },
    "menu": [
        {
            "id": 1,
            "nama": "Kopi Susu Trilogi",
            "kategori": "Signature",
            "harga": 24000,
            "stok": True,
            "deskripsi": "Espresso house blend dengan susu segar dan gula aren organik.",
        },
        {
            "id": 2,
            "nama": "V60 Gayo Wine Notes",
            "kategori": "Manual Brew",
            "harga": 28000,
            "stok": True,
            "deskripsi": "Seduhan pour-over bersih dengan karakter buah tropis dan aftertaste manis.",
        },
        {
            "id": 3,
            "nama": "Matcha Latte Ceremonial",
            "kategori": "Non-Coffee",
            "harga": 26000,
            "stok": False,
            "deskripsi": "Bubuk matcha murni yang di-whisk lembut dengan susu dingin atau hangat.",
        },
        {
            "id": 4,
            "nama": "Butter Croissant",
            "kategori": "Pastry",
            "harga": 22000,
            "stok": True,
            "deskripsi": "Lapisan renyah di luar dan lembut bermentega di dalam, cocok untuk teman ngopi.",
        },
    ],
}


def load_data() -> dict:
    if DATA_FILE.exists():
        try:
            with DATA_FILE.open("r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    save_data(DEFAULT_DATA)
    return json.loads(json.dumps(DEFAULT_DATA))


def save_data(data: dict) -> None:
    with DATA_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


if "store_data" not in st.session_state:
    st.session_state.store_data = load_data()

data = st.session_state.store_data
profil = data["profil"]
menu_list = data["menu"]

# Sidebar navigasi
st.sidebar.title(f"☕ {profil['nama']}")
mode = st.sidebar.radio(
    "Mode Tampilan",
    ["Etalase Situs", "Edit Menu & Stok", "Edit Profil Kedai"],
)

st.sidebar.markdown("---")
st.sidebar.caption(f"📍 {profil['alamat']}")
st.sidebar.caption(f"🕒 {profil['jam_buka']}")
st.sidebar.caption(f"📱 {profil['kontak']}")

if st.sidebar.button("Reset ke Data Awal"):
    st.session_state.store_data = json.loads(json.dumps(DEFAULT_DATA))
    save_data(st.session_state.store_data)
    st.rerun()


# 1. HALAMAN ETALASE SITUS
if mode == "Etalase Situs":
    st.title(f"☕ {profil['nama']}")
    st.subheader(profil["tagline"])
    st.write(profil["tentang"])

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Menu", len(menu_list))
    tersedia_count = sum(1 for item in menu_list if item["stok"])
    col2.metric("Menu Tersedia", tersedia_count)
    col3.metric("Jam Operasional", profil["jam_buka"])

    st.markdown("---")
    st.header("Daftar Menu")

    kategori_opsi = ["Semua"] + sorted({item["kategori"] for item in menu_list})
    filter_kat = st.selectbox("Filter Kategori", kategori_opsi)
    hanya_tersedia = st.checkbox("Tampilkan hanya yang tersedia (stok ada)")

    filtered_menu = [
        item
        for item in menu_list
        if (filter_kat == "Semua" or item["kategori"] == filter_kat)
        and (not hanya_tersedia or item["stok"])
    ]

    if not filtered_menu:
        st.info("Tidak ada menu yang cocok dengan filter saat ini.")
    else:
        for i in range(0, len(filtered_menu), 2):
            cols = st.columns(2)
            for idx, item in enumerate(filtered_menu[i : i + 2]):
                with cols[idx]:
                    with st.container(border=True):
                        status_badge = "✅ Tersedia" if item["stok"] else "❌ Habis"
                        st.markdown(f"### {item['nama']}")
                        st.caption(f"{item['kategori']} • {status_badge}")
                        st.write(item["deskripsi"])
                        st.markdown(f"**Rp {item['harga']:,}**".replace(",", "."))


# 2. HALAMAN EDIT MENU & STOK
elif mode == "Edit Menu & Stok":
    st.title("🛠️ Edit Menu & Stok — Trilogi Kopi")

    tab_tambah, tab_ubah, tab_hapus = st.tabs(
        ["Tambah Menu Baru", "Ubah Menu Ada", "Hapus Menu"]
    )

    with tab_tambah:
        st.subheader("Tambah Item Menu")
        with st.form("form_tambah_menu", clear_on_submit=True):
            nama_baru = st.text_input("Nama Menu")
            kategori_baru = st.selectbox(
                "Kategori",
                ["Signature", "Manual Brew", "Non-Coffee", "Pastry", "Lainnya"],
            )
            harga_baru = st.number_input(
                "Harga (Rp)", min_value=1000, step=1000, value=20000
            )
            stok_baru = st.checkbox("Tersedia", value=True)
            deskripsi_baru = st.text_area("Deskripsi Singkat")
            submitted = st.form_submit_button("Simpan Menu Baru")

            if submitted:
                if not nama_baru.strip():
                    st.error("Nama menu wajib diisi.")
                else:
                    next_id = max([m["id"] for m in menu_list], default=0) + 1
                    menu_list.append(
                        {
                            "id": next_id,
                            "nama": nama_baru.strip(),
                            "kategori": kategori_baru,
                            "harga": int(harga_baru),
                            "stok": stok_baru,
                            "deskripsi": deskripsi_baru.strip(),
                        }
                    )
                    save_data(data)
                    st.success(f"Menu '{nama_baru.strip()}' berhasil ditambahkan.")
                    st.rerun()

    with tab_ubah:
        st.subheader("Edit Detail Menu")
        if not menu_list:
            st.warning("Belum ada menu untuk diedit.")
        else:
            pilihan_nama = st.selectbox(
                "Pilih Menu",
                [f"{m['id']} - {m['nama']}" for m in menu_list],
            )
            selected_id = int(pilihan_nama.split(" - ", 1)[0])
            target_item = next(m for m in menu_list if m["id"] == selected_id)

            with st.form("form_edit_menu"):
                edit_nama = st.text_input("Nama Menu", value=target_item["nama"])
                kat_pilihan = ["Signature", "Manual Brew", "Non-Coffee", "Pastry", "Lainnya"]
                kat_index = (
                    kat_pilihan.index(target_item["kategori"])
                    if target_item["kategori"] in kat_pilihan
                    else 4
                )
                edit_kategori = st.selectbox("Kategori", kat_pilihan, index=kat_index)
                edit_harga = st.number_input(
                    "Harga (Rp)",
                    min_value=1000,
                    step=1000,
                    value=int(target_item["harga"]),
                )
                edit_stok = st.checkbox("Tersedia", value=bool(target_item["stok"]))
                edit_deskripsi = st.text_area(
                    "Deskripsi Singkat", value=target_item["deskripsi"]
                )
                update_btn = st.form_submit_button("Simpan Perubahan")

                if update_btn:
                    if not edit_nama.strip():
                        st.error("Nama menu tidak boleh kosong.")
                    else:
                        target_item["nama"] = edit_nama.strip()
                        target_item["kategori"] = edit_kategori
                        target_item["harga"] = int(edit_harga)
                        target_item["stok"] = edit_stok
                        target_item["deskripsi"] = edit_deskripsi.strip()
                        save_data(data)
                        st.success("Perubahan menu berhasil disimpan.")
                        st.rerun()

    with tab_hapus:
        st.subheader("Hapus Menu")
        if not menu_list:
            st.warning("Belum ada menu untuk dihapus.")
        else:
            hapus_pilihan = st.selectbox(
                "Pilih Menu yang Akan Dihapus",
                [f"{m['id']} - {m['nama']} (Rp {m['harga']:,})" for m in menu_list],
            )
            hapus_id = int(hapus_pilihan.split(" - ", 1)[0])
            if st.button("Hapus Menu Terpilih", type="primary"):
                data["menu"] = [m for m in menu_list if m["id"] != hapus_id]
                save_data(data)
                st.success("Menu berhasil dihapus.")
                st.rerun()


# 3. HALAMAN EDIT PROFIL KEDAI
elif mode == "Edit Profil Kedai":
    st.title("🏪 Edit Profil — Trilogi Kopi")
    with st.form("form_edit_profil"):
        nama_kedai = st.text_input("Nama Coffee Shop", value=profil["nama"])
        tagline_kedai = st.text_input("Tagline", value=profil["tagline"])
        alamat_kedai = st.text_input("Alamat", value=profil["alamat"])
        jam_buka_kedai = st.text_input("Jam Operasional", value=profil["jam_buka"])
        kontak_kedai = st.text_input("Kontak / Media Sosial", value=profil["kontak"])
        tentang_kedai = st.text_area("Tentang Trilogi Kopi", value=profil["tentang"])

        simpan_profil = st.form_submit_button("Simpan Profil")
        if simpan_profil:
            profil["nama"] = nama_kedai.strip() or "Trilogi Kopi"
            profil["tagline"] = tagline_kedai.strip()
            profil["alamat"] = alamat_kedai.strip()
            profil["jam_buka"] = jam_buka_kedai.strip()
            profil["kontak"] = kontak_kedai.strip()
            profil["tentang"] = tentang_kedai.strip()
            save_data(data)
            st.success("Profil kedai berhasil diperbarui.")
            st.rerun()
