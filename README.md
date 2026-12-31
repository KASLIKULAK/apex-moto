# APEX MOTO — 3D Motosiklet Yarış Oyunu

Forza tarzı, tarayıcıda çalışan 3D motosiklet yarış oyunu.

- **40 motosiklet:** 10 yol motoru (KTM, Kawasaki, Yamaha, Suzuki, Honda, Aprilia, BMW, Ducati) + 30 arazi/e-moto modeli (Stark, Sur-Ron, Talaria, KAYO, E-Ride Pro, Segway, 79Bike, Rfn).
- **4 pist:**
  - **Asfalt GP:** Saf yüksek hızlı MotoGP pisti (akrobasi rampasız).
  - **Arazi Motokros (MX):** 5 büyük asimetrik FMX rampası + 2 kicker rampa + whoops — **akrobasi hareketleri ve kombo sistemi sadece bu pistte aktiftir**.
  - **Orman Downhill MTB:** Zirveden vadiye (`118 m → 0 m`) çam ormanı dağ inişi, kök geçişleri ve North Shore ahşap köprü dropları.
  - **Kanyon Downhill MTB:** Zirveden vadiye (`146 m → 0 m`) dik kızıl kanyon sırtı, kaya bahçeleri (rock garden) ve ahşap uçurum dropları.
- **Tek Teker, Stoppie, Endo & Lastik Yakma (Tüm Pistlerde):**
  - **Tek Teker (Wheelie):** `Space` (veya `Ctrl`) + `W` ile gerçek arka teker temas noktası etrafında denge, `+E` ile **Ayakta Tek Teker**, `50°+` açıda kuyruk sürtme kıvılcımları (**Kıvılcımlı Tek Teker**), `S` ile arka fren dengeleme ve yüksek güçlü motorlarda doğal **Power Wheelie**.
  - **Stoppie & Endo Pivot:** Hızlı giderken `Q + S` (veya `Q`) ile ön teker üzerinde uzun mesafe **Stoppie**; düşük hızda/dururken `Q + S` ile **Endo** ve `A / D` ile ön teker etrafında **180° Endo Dönüş (Pivot)**.
  - **Lastik Yakma & 360° Donut:** Düşük hızda `W + S` basılı tutarak ön tekeri kilitleyip dumanlı **Lastik Yakma (Burnout)**, `A / D` ile **360° Donut**. Tüm zemin hareketleri canlı denge çubuğu gösterir ve ekstra **Nitro** doldurur.
- **Gerçek 3D Çift Akslı Süspansiyon:** Ön çatal ve arka amortisör yay-sönümleyici fiziği; fren dalışı (brake dive), gaz/Nitro çökmesi (squat), kök/kaya bahçesi titreşimi, sert inişlerde dibe vurma (`DİBE VURDU!`), canlı HUD süspansiyon göstergesi ve Garaj'da **Süspansiyonu Test Et** önizlemesi.
- **MX Hava Akrobasisi:** Sadece **Arazi Motokros (MX)** pistinde havada ters/ön takla, 360° dönüş, Moto Whip, Superman ve Eller Serbest hareketleriyle kombo puanı, Nitro yenileme ve yarış sonu CR bonusu.
- **Gerçekçi Blender v2 Prosedürel 3D Modeller (`11k–16k` üçgen/motor):** Anatomik yarış/MX sürücüsü (AGV tarzı vizörlü ve spoiler'lı yol kaskı, güneşlikli ve gözlüklü MX kaskı, koruma zırhı, eldiven, çizme), 5-Y alaşım ve 24 çapraz tel jantlar, 3D dişli arazi lastikleri, delikli dalgalı fren diskleri, radyal Brembo kaliperler, altın zincir-dişli mekanizması, sarmal yaylı arka amortisör, tek kollu maşa (Ducati V4 S, Ninja H2), açık dövme şasili Sur-Ron/Talaria/E-Ride batarya paketi, 2 zamanlı KAYO KT250 genleşme odası (expansion chamber) ve Rfn Dakar ralli kulesi.
- **Dinamik Hava & Zaman + PBR Yansıma (`N` tuşu):** **Gündüz**, **Gün Batımı**, **Gece (Projektörlü pist aydınlatması + gerçek 3D motosiklet far ışığı ve hacimsel far huzmeleri)** ve **Yağmurlu (3D yağmur damlaları, ıslak ayna yansımalı asfalt, su spreyi ve ıslak zemin tutuş fiziği)** + `PMREMGenerator` küp harita yansımaları.
- **3 Sürüş Modu:** **Şampiyona Yarışı**, **Zamana Karşı (3D Holografik Hayalet Motor + Sektör 1/2 Delta Zamanları + Pist Rekorları)** ve **Serbest Sürüş (Sınırsız tur/iniş + mesafe & akrobasi ödülü)**.
- **Hava Koridoru (Slipstream), 3D Lastik İzleri & Egzoz Patlamaları:** Rakiplerin arkasında aerodinamik hava koridoru (`+Hız` ve `+Nitro`), sert fren/stoppie/burnout anında kalıcı 3D lastik izleri, yüksek devir vites geçişlerinde egzoz alev/patlama efektleri ve çok harmonikli ses motoru v2 (4 silindir çığlığı, V4/CP3 homurtusu, 2T tınısı, elektrikli inverter sesi, lastik çığlığı ve rüzgar uğultusu).
- **Garaj Dinamometresi & Fotoğraf Modu (`P`):** Garajda canlı **BG & Tork Eğrisi (Dinamometre)**, yarışta **4 farklı kamera açısı (`C`: Takip, Aksiyon, Kokpit, TV/Sinematik)** ve serbest açılı `PNG İNDİR` destekli **Fotoğraf Modu (`P`)**.
- **Motion Blur:** Hız, viraj, Nitro ve uçuşa göre ölçeklenen WebGL post-processing hareket bulanıklığı (`B` ile aç/kapat).
- **Garaj & Modifikasyon:** 7 performans kategorisi, ince ayar kaydırıcıları, renk/jant/numara özelleştirme, PI sınıfları (D/C/B/A/S/X).

## Kontroller
| Tuş | İşlev |
| --- | --- |
| `W` / `↑` | Gaz |
| `S` / `↓` | Fren / Tek Teker Dengeleme / (MX'te Havada) Ters Takla |
| `A` `D` / `←` `→` | Yön / Endo Pivot & Donut / (MX'te Havada) 360° & Whip |
| `Space` (veya `Ctrl`) | (Yerde) Tek Teker / (MX'te Havada) Superman |
| `Space` + `E` | (Yerde) Ayakta Tek Teker / `E` (MX'te Havada) Eller Serbest |
| `Q` + `S` (veya hızda `Q`) | (Yerde) Stoppie (hızlı) & Endo (yavaş) / `Q` (MX'te Havada) Ön Takla |
| `W` + `S` (düşük hızda) | Lastik Yakma (Burnout) & `A`/`D` ile 360° Donut |
| `Shift` | Nitro |
| `C` | Kamera (Takip / Aksiyon / Kokpit / TV-Sinematik) |
| `N` | Hava & Zaman değiştir (Gündüz / Gün Batımı / Gece / Yağmur) |
| `P` | Fotoğraf Modu (Açı/Zoom + PNG İndir) |
| `F` | Serbest Sürüşü bitir ve ödülü al |
| `B` | Motion Blur aç / kapat |
| `R` | Pist'e dön |
| `M` | Ses aç / kapat |
| `Esc` | Duraklat |

## Çok Oyunculu
**ODA KUR** → ekrandaki 5 haneli oda kodunu arkadaşına gönder → arkadaşın **KATIL** bölümüne kodu yazsın. Host pisti ve tur sayısını seçip **YARIŞI BAŞLAT** tuşuna basar (PeerJS / WebRTC P2P, 2–6 oyuncu).

> Not: İsimler eğlence amaçlı kullanıldı, teknik değerler yaklaşık ve 3D modeller stilize prosedürel modellerdir.
