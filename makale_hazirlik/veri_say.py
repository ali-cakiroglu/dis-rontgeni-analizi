"""Makalenin veri sayıları: makale/veri_ozeti.csv dosyasını üretir (Hafta 2-B).

Her bölümdeki röntgen sayısını ve etiket dosyalarındaki kutu sayılarını sayar; metindeki
\\sonuc{veri.*}, \\sonuc{car.*}, \\sonuc{end.*} makroları bu dosyadan gelir (sonuc_uret.py).

Kullanım (proje kökünden):  .venv\\Scripts\\python.exe makale_hazirlik\\veri_say.py
"""

import csv
import sys
from pathlib import Path

BURASI = Path(__file__).resolve().parent
KOK = BURASI.parent
sys.path.insert(0, str(KOK))

import config  # noqa: E402

UZANTI = {".jpg", ".jpeg", ".png"}
D = config.DATASET_DIR
BOLUMLER = {
    "egitim": D / "train",
    "dogrulama": D / "valid",
    "test": D / "test",
    "dis": D / "test_alte_cabinete" / "Ext-validation",
}
EK = config.DATA_DIR / "ek_veri"            # 5.059 röntgen; sınıflar 0 çürük, 1 periapikal, 2 gömülü


def say(img_dir: Path, lbl_dir: Path, adlar):
    resimler = [p for p in img_dir.iterdir() if p.suffix.lower() in UZANTI]
    kutu = {a: 0 for a in adlar}
    for p in resimler:
        e = lbl_dir / f"{p.stem}.txt"
        if e.exists():
            for s in e.read_text(encoding="utf-8", errors="ignore").splitlines():
                if s.strip():
                    kutu[adlar[int(float(s.split()[0]))]] += 1
    return len(resimler), kutu


def main():
    S = {}
    for ad, k in BOLUMLER.items():
        n, kutu = say(k / "images", k / "labels", config.CLASS_CODES)
        S[f"veri.{ad}"] = n
        S[f"car.{ad}"] = kutu["CAR"]
        S[f"end.{ad}"] = kutu["END"]
        S[f"kutu.{ad}"] = sum(kutu.values())
    S["veri.kayit"] = S["veri.egitim"] + S["veri.dogrulama"] + S["veri.test"]
    S["veri.sinif"] = len(config.CLASS_CODES)
    n, kutu = say(EK / "images" / "train", EK / "labels" / "train", ["CAR", "API", "IMT"])
    S["veri.ek"] = n
    S["ek.car"] = kutu["CAR"]
    adlar = [p.name for p in (EK / "images" / "train").iterdir() if p.suffix.lower() in UZANTI]
    S["ek.oral"] = sum(a.startswith("oral_") for a in adlar)       # OralXrays-9 kaynaklı
    S["ek.dentex"] = sum(a.startswith("train_") for a in adlar)    # DENTEX kaynaklı
    S["ek.toplam"] = 9928                                          # koleksiyonun README'sindeki train sayısı
    # İndirme yarıda kaldı (.cache/huggingface/download'da .incomplete dosyalar, images/val hiç yok);
    # etiket dosyası inmemiş röntgenleri kütüphane "arka plan" (kutusuz) diye kullandı.
    S["ek.etiketsiz"] = sum(not (EK / "labels" / "train" / f"{Path(a).stem}.txt").exists() for a in adlar)
    S["veri.havuz"] = S["veri.egitim"] + S["veri.dogrulama"] + S["veri.ek"]   # kopya kontrolündeki havuz
    yol = KOK / "makale" / "veri_ozeti.csv"
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["anahtar", "deger"])
        w.writerows(S.items())
    for k, v in S.items():
        print(f"{k:<16} {v}")
    print("Yazıldı:", yol)


if __name__ == "__main__":
    main()
