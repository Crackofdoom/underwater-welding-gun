# Su altı kaynak tabancası / Underwater Welding Gun

![Render](renders/hero.png)

Tetikle elektrot süren, teleskopik gövdeli su altı kaynak tabancası tasarımı. Elektrot eridikçe tetiğe basılır; teleskobun en arkadaki silindiri öne çekilir ve kademeler sabit ön silindirin içine toplanır. Öndeki kaşık biçimli koruma eli içine alır.

*Trigger-fed underwater stick-welding gun with a telescopic electrode carrier. As the electrode burns, each trigger pull draws the rear tube forward until all stages nest in the fixed front tube. A spoon-shaped guard encloses the hand.*

> [!CAUTION]
> **Bu bir tasarım ve mekanizma prototipidir. 3D baskı parçalarla akım vermeyin, suya sokup kaynak yapmayın.** Yalıtım, akım yolu, ısı ve dalgıç güvenliği test edilmedi ve hiçbir standarda göre belgelenmedi.
>
> *Design prototype. Never energise the printed version. Insulation, current path, heat and diver safety are untested and uncertified.*

## Galeri

### Animasyon

![Tetik çekildikçe teleskop kapanıyor](renders/feed_animation.gif)

[MP4](renders/feed_animation.mp4)

### Render

<table>
<tr>
<td align="center" width="50%"><a href="renders/hero.png"><img src="renders/hero.png" alt="Genel görünüm"></a><br><b>Genel görünüm</b></td>
<td align="center" width="50%"><a href="renders/side.png"><img src="renders/side.png" alt="Yandan"></a><br><b>Yandan</b></td>
</tr>
<tr>
<td align="center" width="50%"><a href="renders/back.png"><img src="renders/back.png" alt="Arkadan, kaşık korumanın içi"></a><br><b>Arkadan, kaşık korumanın içi</b></td>
<td align="center" width="50%"><a href="renders/retracted.png"><img src="renders/retracted.png" alt="Teleskop kapalı"></a><br><b>Teleskop kapalı</b></td>
</tr>
<tr>
<td align="center" width="50%"><a href="renders/mechanism.png"><img src="renders/mechanism.png" alt="İç mekanizma"></a><br><b>İç mekanizma</b></td>
<td align="center" width="50%"><a href="renders/exploded.png"><img src="renders/exploded.png" alt="Patlatılmış görünüm"></a><br><b>Patlatılmış görünüm</b></td>
</tr>
</table>

### Teknik çizim

<table>
<tr>
<td align="center" width="50%"><a href="drawings/png/sheet-1.png"><img src="drawings/png/sheet-1.png" alt="1. Genel montaj"></a><br><b>1. Genel montaj</b></td>
<td align="center" width="50%"><a href="drawings/png/sheet-2.png"><img src="drawings/png/sheet-2.png" alt="2. Kesit: açık ve kapalı"></a><br><b>2. Kesit: açık ve kapalı</b></td>
</tr>
<tr>
<td align="center" width="50%"><a href="drawings/png/sheet-3.png"><img src="drawings/png/sheet-3.png" alt="3. Sürme mekanizması"></a><br><b>3. Sürme mekanizması</b></td>
<td align="center" width="50%"><a href="drawings/png/sheet-4.png"><img src="drawings/png/sheet-4.png" alt="4. Teleskop tüpleri"></a><br><b>4. Teleskop tüpleri</b></td>
</tr>
<tr>
<td align="center" width="50%"><a href="drawings/png/sheet-5.png"><img src="drawings/png/sheet-5.png" alt="5. Gövde, sağ yarı"></a><br><b>5. Gövde, sağ yarı</b></td>
<td align="center" width="50%"><a href="drawings/png/sheet-6.png"><img src="drawings/png/sheet-6.png" alt="6. Kabza"></a><br><b>6. Kabza</b></td>
</tr>
<tr>
<td align="center" width="50%"><a href="drawings/png/sheet-7.png"><img src="drawings/png/sheet-7.png" alt="7. Kaşık koruma"></a><br><b>7. Kaşık koruma</b></td>
<td align="center" width="50%"><a href="drawings/png/sheet-8.png"><img src="drawings/png/sheet-8.png" alt="8. Mekanizma parçaları"></a><br><b>8. Mekanizma parçaları</b></td>
</tr>
</table>

### Eskizler

<table>
<tr>
<td align="center" width="50%"><a href="docs/sketches/concept_new_line_sketch.jpg"><img src="docs/sketches/concept_new_line_sketch.jpg" alt="Yeni eskiz (modelin formu)"></a><br><b>Yeni eskiz (modelin formu)</b></td>
<td align="center" width="50%"><a href="docs/sketches/concept_old_marker.jpg"><img src="docs/sketches/concept_old_marker.jpg" alt="Eski sürüm (renkler)"></a><br><b>Eski sürüm (renkler)</b></td>
</tr>
</table>

## Nasıl çalışıyor

![Mekanizma](renders/mechanism.png)

1. Tetik 17,1° döner ve çekme çubuğunu 4,16 mm geri çeker.
2. Çubuk, tahrik kolunu 24° çevirir. Kol üzerindeki tırnak 30 dişli mandalı 2 diş ilerletir.
3. Pirinç sürme tekerleği elektrodu **7,5 mm** öne iter. İkinci tırnak geri kaçmayı önler.
4. Elektrodun çıplak ucu arka kapağa sıkılıdır; elektrot ilerledikçe teleskop kapanır.
5. Turuncu kol kaldırılınca baskı makarası elektrodu bırakır; yeni elektrot takılır.

| Değer | |
|---|---|
| Elektrot | Ø4,0 × 350 mm, örtü Ø6,4 mm |
| Teleskop | 1 sabit + 5 hareketli kademe, Ø35 → Ø11 mm |
| Teleskop stroku | 190 mm |
| Tam strok | yaklaşık 25 tetik çekişi |
| Ölçü (kablosuz, açık) | 359 × 90 × 265 mm |

## Dosyalar

| Klasör | İçerik |
|---|---|
| `step/` | Fusion 360, SolidWorks, FreeCAD için montaj (açık ve kapalı) ve tek tek parçalar |
| `stl/`, `3mf/` | Baskı yönüne çevrilmiş 22 parça, en büyüğü 246 mm |
| `drawings/` | 8 sayfa teknik çizim (PDF) |
| `blender/` | Malzemeli, kameralı ve animasyonlu `.blend` (Blender 5.3) |
| `glb/` | Web ve AR için model |
| `src/` | Parametrik kaynak kod (build123d); tüm ölçüler `torch_model.py` başında |
| `docs/` | Baskı listesi ve eskizler |

**Fusion 360:** File → Open → `step/underwater_welding_gun_assembly.step`. Parçalar isimli bileşenler olarak gelir; STEP, Fusion zaman çizelgesi taşımaz.

## 3D baskı

Tabla en az 256 × 256 mm. 0,4 mm nozül, 0,2 mm katman. Ayrıntılı liste: [`docs/print_list.csv`](docs/print_list.csv).

| Parça | Adet | Malzeme | Destek |
|---|---|---|---|
| `shell_right` | 1 | PETG / ASA | var |
| `shell_left` | 1 | PETG / ASA | var |
| `grip` | 1 | PETG / ASA | var |
| `guard_upper` | 1 | PETG / ASA | var |
| `guard_lower` | 1 | PETG / ASA | var |
| `grip_pad_right` | 1 | TPU 95A | yok |
| `grip_pad_left` | 1 | TPU 95A | yok |
| `nozzle` | 1 | PETG | var |
| `trigger` | 1 | PETG / PA | var |
| `pull_rod` | 1 | PETG / PA | yok |
| `drive_arm` | 1 | PETG / PA | yok |
| `pawl` | 2 | PETG / PA | yok |
| `feed_wheel` | 1 | PETG / PA | yok |
| `pressure_lever` | 1 | PETG / PA | var |
| `idler` | 1 | PETG | yok |
| `end_cap` | 1 | PETG | yok |
| `stage_0` | 1 | PETG | yok |
| `stage_1` | 1 | PETG | yok |
| `stage_2` | 1 | PETG | yok |
| `stage_3` | 1 | PETG | yok |
| `stage_4` | 1 | PETG | yok |
| `stage_5` | 1 | PETG | yok |

Donanım:

- 8 × M3 × 45–50 cıvata + somun (gövde), 3 × M3 × 12 + somun (koruma ek yeri), 1 × M3 × 4 setskur (arka kapak)
- 4 × M4 × 14–16 cıvata + sıcak gömme insert (Ø5,6 delik)
- Pimler: Ø6 × 50, Ø5 × 45, Ø4 × 43, Ø3 × 21,6, Ø3 × 17, Ø3 × 11, 2 × Ø3 × 9,6
- Baskı yayı: Ø9 dış, 28 mm serbest boy. Tırnaklar için küçük burulma yayları
- 10 × 1,8 mm bakır şerit

**Montaj:** Kademeleri 5'ten 1'e, her birini bir büyüğün ön ağzından geçirerek takın. Mekanizmayı sağ gövdeye dizin, teleskobu yatağa koyun, sol gövdeyi kapatın. Sonra kabza ve kaşık koruma.

## Bilinen açık noktalar

- **Koçan uzun kalıyor.** Strok bittiğinde arka kapak ile nozul ucu arasında yaklaşık 134 mm elektrot kalır. 350 mm elektrodun yaklaşık 200 mm'si kullanılır.
- **Akım yolu sadece taslak.** Kablo → bakır şerit → teleskop → arka kapak yolu, pirinç tüpler ve kayar kontak gerektirir. Deniz suyunda dış yalıtım ayrıca çözülmeli.
- **Tırnak yayları ve baskı kolu yayı modellenmedi.**
- Mukavemet analizi yapılmadı. Boşluklar (0,3 mm) yazıcıya göre ayarlanmalı.

## Yeniden üretme

```bash
pip install build123d trimesh lxml networkx
python src/export_all.py                 # STEP, STL, 3MF, GLB
uv tool install cad && cad run src/drawings.py
blender -b --python src/blender_scene.py -- . blender/underwater_welding_gun.blend
```

Tasarım: Mert Şeftali
