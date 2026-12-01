import json
import os
import streamlit as st

DATA_FILE = "metalopedia_data.json"

DEFAULT_DATA = [
    {
        "id": 1,
        "band": "Iron Maiden",
        "subgenre": "Traditional Heavy Metal / NWOBHM",
        "origin": "London, Inggris",
        "formed": 1975,
        "key_album": "Powerslave (1984)",
        "notes": "Dikenal dengan harmoni gitar kembar, vokal operatik, dan maskot Eddie.",
    },
    {
        "id": 2,
        "band": "Slipknot",
        "subgenre": "Alternative Metal / Nu Metal",
        "origin": "Des Moines, Iowa, AS",
        "formed": 1995,
        "key_album": "Iowa (2001)",
        "notes": "Formasi sembilan anggota dengan topeng ikonik, perkusi ganda, dan dinamika agresif.",
    },
    {
        "id": 3,
        "band": "Death",
        "subgenre": "Death Metal / Progressive Death Metal",
        "origin": "Orlando, Florida, AS",
        "formed": 1983,
        "key_album": "Symbolic (1995)",
        "notes": "Dipimpin Chuck Schuldiner; salah satu pelopor utama death metal dan evolusi teknisnya.",
    },
]


def load_data() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return list(DEFAULT_DATA)
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data: list[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def next_id(data: list[dict]) -> int:
    return max((item["id"] for item in data), default=0) + 1


st.set_page_config(page_title="Metalopedia", page_icon="🤘", layout="wide")

if "entries" not in st.session_state:
    st.session_state.entries = load_data()

st.title("🤘 Metalopedia")
st.caption("Basis pengetahuan musik metal: kelola entri band, subgenre, asal negara, dan album kunci.")

entries: list[dict] = st.session_state.entries

# --- SIDEBAR: Pencarian & Filter ---
st.sidebar.header("🔍 Cari & Filter")
search_query = st.sidebar.text_input("Cari nama band, album, atau catatan").strip().lower()

all_subgenres = sorted({e["subgenre"] for e in entries if e.get("subgenre")})
selected_subgenre = st.sidebar.selectbox("Subgenre", ["Semua"] + all_subgenres)

filtered_entries = []
for item in entries:
    matches_subgenre = selected_subgenre == "Semua" or item["subgenre"] == selected_subgenre
    haystack = f"{item['band']} {item['subgenre']} {item['origin']} {item['key_album']} {item['notes']}".lower()
    matches_search = not search_query or search_query in haystack
    if matches_subgenre and matches_search:
        filtered_entries.append(item)

tab_browse, tab_edit, tab_add = st.tabs(["📚 Daftar Entri", "✏️ Edit / Hapus Entri", "➕ Tambah Entri Baru"])

# --- TAB 1: Daftar Entri ---
with tab_browse:
    col1, col2 = st.columns(2)
    col1.metric("Total Entri Metalopedia", len(entries))
    col2.metric("Hasil Ditampilkan", len(filtered_entries))

    if not filtered_entries:
        st.info("Tidak ada entri yang cocok dengan filter atau pencarian.")
    else:
        for item in filtered_entries:
            with st.container(border=True):
                top_left, top_right = st.columns([3, 1])
                top_left.subheader(item["band"])
                top_right.markdown(f"**Terbentuk:** {item['formed']}")
                st.write(f"**Subgenre:** {item['subgenre']}  |  **Asal:** {item['origin']}")
                st.write(f"**Album Kunci:** {item['key_album']}")
                if item.get("notes"):
                    st.write(item["notes"])

# --- TAB 2: Edit / Hapus Entri ---
with tab_edit:
    if not entries:
        st.warning("Belum ada entri untuk diedit. Tambahkan entri baru terlebih dahulu.")
    else:
        options = {f"[{e['id']}] {e['band']} ({e['subgenre']})": e["id"] for e in entries}
        selected_label = st.selectbox("Pilih entri yang ingin diedit", list(options.keys()))
        target_id = options[selected_label]
        target_idx = next(i for i, e in enumerate(entries) if e["id"] == target_id)
        current = entries[target_idx]

        with st.form("edit_entry_form"):
            band = st.text_input("Nama Band / Artis", value=current["band"])
            subgenre = st.text_input("Subgenre", value=current["subgenre"])
            origin = st.text_input("Asal (Kota/Negara)", value=current["origin"])
            formed = st.number_input("Tahun Terbentuk", min_value=1950, max_value=2100, value=int(current["formed"]))
            key_album = st.text_input("Album Kunci", value=current["key_album"])
            notes = st.text_area("Catatan / Karakteristik Musik", value=current.get("notes", ""), height=110)

            col_save, col_delete = st.columns([1, 1])
            submitted_update = col_save.form_submit_button("💾 Simpan Perubahan", type="primary")
            submitted_delete = col_delete.form_submit_button("🗑️ Hapus Entri")

        if submitted_update:
            if not band.strip() or not subgenre.strip():
                st.error("Nama band dan subgenre wajib diisi.")
            else:
                entries[target_idx] = {
                    "id": current["id"],
                    "band": band.strip(),
                    "subgenre": subgenre.strip(),
                    "origin": origin.strip(),
                    "formed": int(formed),
                    "key_album": key_album.strip(),
                    "notes": notes.strip(),
                }
                save_data(entries)
                st.success(f"Entri **{band.strip()}** berhasil diperbarui!")
                st.rerun()

        if submitted_delete:
            deleted_name = current["band"]
            entries.pop(target_idx)
            save_data(entries)
            st.success(f"Entri **{deleted_name}** telah dihapus.")
            st.rerun()

# --- TAB 3: Tambah Entri Baru ---
with tab_add:
    with st.form("add_entry_form", clear_on_submit=True):
        band = st.text_input("Nama Band / Artis")
        subgenre = st.text_input("Subgenre (contoh: Thrash Metal, Doom Metal, Technical Death Metal)")
        origin = st.text_input("Asal (Kota/Negara)")
        formed = st.number_input("Tahun Terbentuk", min_value=1950, max_value=2100, value=1990)
        key_album = st.text_input("Album Kunci")
        notes = st.text_area("Catatan / Karakteristik Musik", height=110)

        submitted_add = st.form_submit_button("➕ Tambahkan ke Metalopedia", type="primary")

    if submitted_add:
        if not band.strip() or not subgenre.strip():
            st.error("Nama band dan subgenre wajib diisi.")
        else:
            new_entry = {
                "id": next_id(entries),
                "band": band.strip(),
                "subgenre": subgenre.strip(),
                "origin": origin.strip(),
                "formed": int(formed),
                "key_album": key_album.strip(),
                "notes": notes.strip(),
            }
            entries.append(new_entry)
            save_data(entries)
            st.success(f"**{band.strip()}** berhasil ditambahkan ke Metalopedia!")
            st.rerun()
