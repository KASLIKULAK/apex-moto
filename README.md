# APEX MOTO — 3D Motosiklet Yarış Oyunu

Forza tarzı, tarayıcıda çalışan 3D motosiklet yarış oyunu.

- **40 motosiklet:** 10 yol motoru (KTM, Kawasaki, Yamaha, Suzuki, Honda, Aprilia, BMW, Ducati) + 30 arazi/e-moto modeli (Stark, Sur-Ron, Talaria, KAYO, E-Ride Pro, Segway, 79Bike, Rfn).
- **2 pist:** **Asfalt GP** (4 dev akrobasi rampası) ve **Arazi Motokros** (5 büyük asimetrik FMX rampası + 2 ek kicker rampa + whoops).
- **Rampalar & Akrobasi:** Havada ters/ön takla, 360° dönüş, Moto Whip, Superman ve Eller Serbest hareketleriyle kombo puanı, Nitro yenileme ve yarış sonu CR bonusu.
- **Motion Blur:** Hız, viraj, Nitro ve uçuşa göre ölçeklenen WebGL post-processing hareket bulanıklığı (`B` ile aç/kapat).
- **Garaj & Modifikasyon:** 7 performans kategorisi, ince ayar kaydırıcıları, renk/jant/numara özelleştirme, PI sınıfları (D/C/B/A/S/X).
- **Prosedürel 3D modeller:** Blender Python (`tools/bike_generator.py`) ile üretilip GLB olarak `models.js` içine paketlendi.

## Kontroller
| Tuş | İşlev |
| --- | --- |
| `W` / `↑` | Gaz |
| `S` / `↓` | Fren / (Havada) Ters Takla |
| `A` `D` / `←` `→` | Yön / (Havada) 360° Dönüş & Whip |
| `Q` | (Havada) Ön Takla |
| `Space` | (Havada) Superman |
| `E` | (Havada) Eller Serbest |
| `Shift` | Nitro |
| `C` | Kamera (Takip / Kokpit) |
| `B` | Motion Blur aç / kapat |
| `R` | Pist'e dön |
| `M` | Ses aç / kapat |
| `Esc` | Duraklat |

## Çok Oyunculu
**ODA KUR** → ekrandaki 5 haneli oda kodunu arkadaşına gönder → arkadaşın **KATIL** bölümüne kodu yazsın. Host pisti ve tur sayısını seçip **YARIŞI BAŞLAT** tuşuna basar (PeerJS / WebRTC P2P, 2–6 oyuncu).

> Not: İsimler eğlence amaçlı kullanıldı, teknik değerler yaklaşık ve 3D modeller stilize prosedürel modellerdir.
