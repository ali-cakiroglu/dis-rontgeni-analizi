"""../makale_hazirlik/eslesmis_test.json -> sekiller/Figure_2.pdf
(Şekil 1 govde.tex içindeki TikZ akış diyagramıdır; dosya numarası PDF'teki şekil numarasıdır.)
Çalıştırma (makale klasöründen): ..\\.venv\\Scripts\\python.exe sekil_uret.py
PROJE UYARLAMASI (10 Aralık 2026): iskeletteki örnek (sonuclar.csv, baseline/onerilen) yerine eşleştirilmiş testin
çıktısı çizilir. (a) her modelin çürük AP50'si, iç test ve dış set; (b) eşleştirilmiş önyükleme farkları ve %95 GA.
Şekil bu betikle çizilir; şekil ya da görüntü yapay zekâya ürettirilmedi (betik yapay zekâ asistanıyla uyarlandı;
beyanda yazılı). Dergi ölçüsü: tek sütun genişliği (88 mm), 8 pt yazı, vektör PDF, gömülü yazı tipi, şekil içinde başlık yok."""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({'font.size': 8, 'font.family': 'serif', 'pdf.fonttype': 42, 'axes.linewidth': 0.6})
E = json.load(open(os.path.join('..', 'makale_hazirlik', 'eslesmis_test.json'), encoding='utf-8'))
BOL = (('test', 'Internal test', 'o', '#2a78d6'), ('external', 'External set', 's', '#eb6834'))
AD = {'baseline': r'$M_0$', 'karisik': r'$M_1$', 'yontem': r'$M_2$', 'ablasyon': r'$M_\mathrm{A}$'}
KAR = {'yontem-baseline': r'$M_2-M_0$', 'yontem-karisik': r'$M_2-M_1$',
       'yontem-ablasyon': r'$M_2-M_\mathrm{A}$', 'ablasyon-baseline': r'$M_\mathrm{A}-M_0$'}
modeller = [m for m in AD if m in E['bolumler']['test']['AP50']]
karlar = [k for k in KAR if k in E['bolumler']['test']['karsilastirma']]

fig, (a1, a2) = plt.subplots(1, 2, figsize=(160 / 25.4, 62 / 25.4), gridspec_kw={'width_ratios': [1, 1.25]})
for j, (bol, et, mk, renk) in enumerate(BOL):
    v = E['bolumler'][bol]
    x = [i + (j - 0.5) * 0.22 for i in range(len(modeller))]
    a1.scatter(x, [v['AP50'][m] for m in modeller], marker=mk, s=18, color=renk, label=et, zorder=2)
    for i, k in enumerate(karlar):
        c = v['karsilastirma'][k]
        y = i + (j - 0.5) * 0.28
        a2.plot(c['GA95'], [y, y], color=renk, lw=1.0, zorder=1)
        a2.scatter([c['fark']], [y], marker=mk, s=18, color=renk, zorder=2)
a1.set_xticks(range(len(modeller)), [AD[m] for m in modeller])
a1.set_ylabel(r'Caries AP$_{50}$ (unitless)')
a1.set_ylim(0, max(0.6, a1.get_ylim()[1]))
a1.legend(frameon=False, loc='lower right')
a1.set_title('(a)', loc='left', fontsize=8)
a2.axvline(0, color='0.3', lw=0.6, ls='--', zorder=0)
a2.set_yticks(range(len(karlar)), [KAR[k] for k in karlar])
a2.invert_yaxis()
a2.set_xlabel(r'Paired difference in caries AP$_{50}$ (95% CI)')
a2.set_title('(b)', loc='left', fontsize=8)
for ax in (a1, a2):
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='x' if ax is a2 else 'y', lw=0.3, color='0.88')
    ax.set_axisbelow(True)
fig.tight_layout(pad=0.4)
os.makedirs('sekiller', exist_ok=True)
fig.savefig(os.path.join('sekiller', 'Figure_2.pdf'))
print('sekiller/Figure_2.pdf: tamam', modeller, karlar)
