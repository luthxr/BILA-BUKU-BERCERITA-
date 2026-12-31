# Bila Buku Bercerita: video 01, "Dompet Siapa?"
Video 60 saat, 1920x1080. Watak 2D, latar 3D, pengajaran: jujur.

Cara jana semula (dari `sumber/`):
1. `python kampung3d.py gerbang,padang,jalan,rumah ../aset/latar` (juga `pustaka` dan `awan`, satu-satu): latar 3D (Blender `bpy`).
2. `python suara.py <folder VoxCPM2> <folder keluar>`: suara. Fail yang dipakai ada dalam `aset/suara`.
3. `FON=<folder font Baloo 2> node jana.js <folder bingkai> bahagian 0 1`: 1500 bingkai.
4. `python bunyi.py bunyi.wav`, kemudian cantum bingkai dan bunyi dengan ffmpeg (25 bingkai sesaat).

`babak.js` jalan cerita dan gerakan, `rig.js` badan watak. Suara direka dengan VoxCPM2 (Apache-2.0); muzik disintesis sendiri.

# Video 00: perkenalan 24 watak
`bila-buku-bercerita-00-perkenalan-watak.mp4`, 2 minit 33 saat. Suara setiap watak ada dalam `aset/kenal` (nombor fail = nombor watak, 99 = penutup).
Dari `sumber/`: `suara_kenal.py` (suara), `BABAK=perkenalan node jana.js <folder> bahagian 0 1` (bingkai), `node perkenalan.js json masa.json` dan `python bunyi_kenal.py masa.json bunyi.wav` (bunyi).
Suara Nek Som, Nek Yah, Sis Diana dan Makcik Mariam: `suara_tukar.py`, dengan rujukan loghat daripada set data FLEURS `ms_my` (Google, CC-BY 4.0) yang diubah nada dan bentuk suaranya. Gema dibuang dengan `buang_gema.py`. Jika video diterbitkan, beri kredit: "Rujukan loghat: FLEURS (Google), CC-BY 4.0".
