import csv
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd

BULAN = dict(enumerate(['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des'], 1))
KOLOM = ['bulan', 'curah_hujan', 'suhu', 'kelembapan']
SKOR = {'N': 0, 'S3': 1, 'S2': 2, 'S1': 3}
KELAS = {v: k for k, v in SKOR.items()}


def normalisasi_kolom(data):
    if not isinstance(data, pd.DataFrame):
        raise ValueError('Input harus berupa tabel CSV.')
    d = data.copy()
    d.columns = d.columns.astype(str).str.strip().str.lower()
    if d.columns.duplicated().any():
        raise ValueError('Nama kolom tidak boleh duplikat.')
    kurang = [c for c in KOLOM if c not in d.columns]
    if kurang:
        raise ValueError('Kolom yang perlu ditambahkan — ' + ', '.join(kurang))
    if d.empty:
        raise ValueError('CSV tidak memiliki baris data.')
    if 'provinsi' in d:
        d['provinsi'] = d['provinsi'].astype('string').str.strip()
        if d['provinsi'].isna().any() or d['provinsi'].eq('').any():
            raise ValueError('Nama provinsi tidak boleh kosong.')
    return d


def daftar_provinsi(data):
    """Daftar lokasi jika CSV memiliki kolom provinsi."""
    d = normalisasi_kolom(data)
    return sorted(d['provinsi'].unique().tolist()) if 'provinsi' in d else []


def validasi_input(data, provinsi=None):
    """Satu lokasi per analisis; urutkan bulan dan periksa kesinambungan data."""
    d = normalisasi_kolom(data)
    if 'provinsi' in d:
        if provinsi is not None:
            d = d.loc[d['provinsi'].eq(provinsi)].copy()
            if d.empty:
                raise ValueError('Provinsi yang dipilih tidak ditemukan.')
        elif d['provinsi'].nunique() != 1:
            raise ValueError('Pilih satu provinsi untuk dianalisis.')
    elif provinsi is not None:
        raise ValueError('CSV tidak memiliki kolom provinsi.')

    # Tahun opsional jika tersedia satu siklus Januari–Desember.
    kolom = (['provinsi'] if 'provinsi' in d else []) + (['tahun'] if 'tahun' in d else []) + KOLOM
    d = d[kolom].copy()
    numerik = (['tahun'] if 'tahun' in d else []) + KOLOM
    for c in numerik:
        d[c] = pd.to_numeric(d[c], errors='coerce')
    if not np.isfinite(d[numerik].to_numpy(dtype=float)).all():
        raise ValueError('Lengkapi kolom angka. Gunakan titik desimal untuk CSV dengan pemisah koma.')
    if not d.bulan.between(1, 12).all() or not d.bulan.eq(np.floor(d.bulan)).all():
        raise ValueError('Bulan harus berupa bilangan bulat 1 sampai 12.')
    if d.suhu.eq(-999).any() or d.suhu.lt(-273.15).any():
        raise ValueError('Periksa kolom suhu. Ganti kode data kosong dengan pengukuran yang valid.')
    if (d.curah_hujan < 0).any() or not d.kelembapan.between(0, 100).all():
        raise ValueError('Curah hujan harus >= 0 mm dan kelembapan harus 0–100%.')
    d['bulan'] = d.bulan.astype(int)

    if 'tahun' in d:
        if not d.tahun.between(1, 9999).all() or not d.tahun.eq(np.floor(d.tahun)).all():
            raise ValueError('Tahun harus berupa bilangan bulat 1–9999.')
        d['tahun'] = d.tahun.astype(int)
        if d.duplicated(['tahun', 'bulan']).any():
            raise ValueError('Terdapat kombinasi tahun dan bulan yang duplikat pada lokasi yang dipilih.')
        d = d.sort_values(['tahun', 'bulan']).reset_index(drop=True)
        urutan = d.tahun * 12 + d.bulan
        if not urutan.diff().dropna().eq(1).all():
            idx = int(urutan.diff().gt(1).idxmax())
            bulan = int(d.at[idx - 1, "bulan"]) % 12 + 1
            tahun = int(d.at[idx - 1, "tahun"]) + (bulan == 1)
            raise ValueError(f'Bulan {BULAN[bulan]} {tahun} terlewat. Lengkapi data agar semua bulan berurutan.')
    else:
        if len(d) != 12 or sorted(d.bulan.tolist()) != list(range(1, 13)):
            raise ValueError('Tanpa kolom tahun, CSV harus berisi 12 bulan unik Januari–Desember. '
                             'Tambahkan kolom tahun untuk data parsial atau lintas tahun.')
        d = d.sort_values('bulan').reset_index(drop=True)
    return d


def label_bulan(data):
    """Label waktu unik pada grafik dan tabel (termasuk tahun bila tersedia)."""
    label = data.bulan.map(BULAN)
    if 'tahun' in data:
        label = label + ' ' + data.tahun.astype(str)
    return label


def kategori_hujan(x):
    return np.select([x > 200, x < 100], ['BB', 'BK'], default='BL')


def kelas_suhu(x):
    return np.select([x.between(24, 29), x.between(22, 32), x.between(18, 35)], ['S1', 'S2', 'S3'], default='N')


def kelas_kelembapan(x):
    return np.select([x.between(33, 90), x.between(30, 33)], ['S1', 'S2'], default='S3')


def matching(data, provinsi=None):
    """Adaptasi bulanan kriteria Oldeman dan Ritung et al. (2011)."""
    d = validasi_input(data, provinsi=provinsi)
    d['kategori_hujan'] = kategori_hujan(d.curah_hujan)
    d['kelas_suhu'] = kelas_suhu(d.suhu)
    d['kelas_kelembapan'] = kelas_kelembapan(d.kelembapan)
    d['kelas_iklim'] = d[['kelas_suhu', 'kelas_kelembapan']].apply(lambda s: s.map(SKOR)).min(axis=1).map(KELAS)
    return d


def rekomendasi(data, durasi=4, provinsi=None):
    """Peringkat kandidat pada rangkaian bulan berurutan, termasuk lintas tahun."""
    return _peringkat(matching(data, provinsi=provinsi), durasi)


def _peringkat(d, durasi):
    if durasi not in (3, 4, 5):
        raise ValueError('Durasi harus 3, 4, atau 5 bulan.')
    if len(d) < durasi:
        raise ValueError(f'Data harus memiliki minimal {durasi} bulan berurutan sesuai durasi tanam.')
    label = label_bulan(d)
    hasil = []
    # Jendela bergerak mengikuti urutan kronologis, bukan nomor bulan 1–12.
    for awal in range(len(d) - durasi + 1):
        akhir = awal + durasi - 1
        g = d.iloc[awal:akhir + 1]
        hujan, iklim = g.kategori_hujan, g.kelas_iklim
        alasan = []
        if hujan.iloc[0] != 'BB': alasan.append('Awal bukan bulan basah')
        if (hujan == 'BK').any(): alasan.append('Terdapat bulan kering')
        if (iklim == 'N').any(): alasan.append('Terdapat suhu tidak sesuai')
        periode = {'bulan_awal': int(d.at[awal, 'bulan']), 'bulan_akhir': int(d.at[akhir, 'bulan'])}
        if 'tahun' in d:
            periode.update(tahun_awal=int(d.at[awal, 'tahun']), tahun_akhir=int(d.at[akhir, 'tahun']))
        if 'provinsi' in d:
            periode['provinsi'] = d.at[awal, 'provinsi']
        hasil.append({**periode, 'periode': f'{label.iloc[awal]}–{label.iloc[akhir]}',
                      'BB': int((hujan == 'BB').sum()), 'BL': int((hujan == 'BL').sum()), 'BK': int((hujan == 'BK').sum()),
                      'kelas_terburuk': int(iklim.map(SKOR).min()), 'jumlah_S1': int((iklim == 'S1').sum()),
                      'lolos': not alasan, 'alasan': ' · '.join(alasan) or 'Memenuhi aturan', '_urutan': awal})
    h = pd.DataFrame(hasil).sort_values(['lolos', 'BB', 'kelas_terburuk', 'jumlah_S1', '_urutan'], ascending=[False, False, False, False, True]).reset_index(drop=True)
    h['peringkat'] = pd.Series(pd.NA, index=h.index, dtype='Int64')
    k = h.loc[h.lolos, ['BB', 'kelas_terburuk', 'jumlah_S1']].apply(tuple, axis=1)
    if len(k):
        h.loc[h.lolos, 'peringkat'] = k.map({v: i+1 for i, v in enumerate(dict.fromkeys(k))}).astype('Int64')
    h['kelas_terburuk'] = h.kelas_terburuk.map(KELAS)
    return h.drop(columns='_urutan')


def analisis_data(data, durasi=4, provinsi=None):
    """Analisis satu lokasi dari DataFrame, tanpa membuat atau mengisi data iklim."""
    bulanan = matching(data, provinsi=provinsi)
    kandidat = _peringkat(bulanan, durasi)
    terbaik = kandidat.loc[kandidat.peringkat.eq(1).fillna(False)].reset_index(drop=True)
    return bulanan, kandidat, terbaik


def baca_csv(file):
    """Baca CSV UTF-8, termasuk ekspor Excel dengan pemisah titik koma."""
    if isinstance(file, (str, Path)):
        content = Path(file).read_bytes()
    elif hasattr(file, 'getvalue'):
        content = file.getvalue()
    else:
        content = file.read()
    if isinstance(content, bytes):
        content = content.decode('utf-8-sig')
    content = content.lstrip('\ufeff').strip()
    if not content:
        raise ValueError('File CSV kosong.')
    delimiter = ';' if ';' in content.splitlines()[0] else ','
    rows = csv.reader(StringIO(content), delimiter=delimiter, strict=True)
    try:
        header = [name.strip().lower() for name in next(rows)]
        if len(set(header)) != len(header):
            raise ValueError('Nama kolom duplikat. Gunakan satu kolom untuk setiap variabel.')
        records = []
        for row in rows:
            if not row:
                continue
            if len(row) != len(header):
                raise ValueError(f'Jumlah kolom pada baris {rows.line_num} berbeda dari judul kolom.')
            records.append(row)
    except csv.Error as exc:
        raise ValueError('Periksa tanda kutip dan pemisah kolom CSV.') from exc
    data = pd.DataFrame(records, columns=header)
    if not records:
        raise ValueError('CSV tidak memiliki baris data.')
    if delimiter == ';':
        for col in set(KOLOM + ['tahun']).intersection(header):
            data[col] = data[col].str.replace(',', '.', regex=False)
    return normalisasi_kolom(data)


def analisis_csv(file, durasi=4, provinsi=None):
    return analisis_data(baca_csv(file), durasi=durasi, provinsi=provinsi)
