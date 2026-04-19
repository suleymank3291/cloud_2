# Akıllı Otobüs Takip Sistemi 🚌

Bulut Bilişim dersi dönem projesi. AWS üzerinde çalışan, gerçek zamanlı otobüs takibi yapan bir sistem kurdum. Arayüzde harita var, otobüsler gerçekten hareket ediyor, durakta kaç kişi beklediği yazıyor vs.

Canlı site: **http://108.131.224.136:5000**

---

## Ne yaptım kısaca

Önce planı çıkardım. IoT sensörü simüle eden bir şey yazacaktım, o veriyi Amazon'a yollayacaktım, Amazon işleyecekti, sonra web arayüzüne gelecekti. Kağıtta çok basit görünüyordu ama gerçekte her adımda bir şeyler çıktı.

Projeyi 3 büyük parçaya böldüm:
1. Veri üretici (simülatör)
2. AWS altyapısı (SQS, Lambda, DynamoDB)
3. Web arayüzü (Flask + harita)

---

## Kullanılan teknolojiler

### Python tarafı
- **asyncio + websockets** — Otobüs verisi üreten simülatörü asenkron yazdım çünkü hem WebSocket sunucusu açması hem de her saniye veri broadcast etmesi lazımdı
- **boto3** — Amazon'un Python kütüphanesi, bununla SQS'e mesaj atıyorum ve DynamoDB'ye yazıyorum
- **Flask** — Backend API ve HTML sayfasını serve etmek için

### Amazon AWS
- **SQS (Simple Queue Service)** — Mesaj kuyruğu. Simülatörden gelen veriyi önce buraya atıyorum
- **Lambda** — SQS'e mesaj düşünce otomatik tetikleniyor, veriyi işleyip DynamoDB'ye yazıyor. Sunucu kurmadan çalışıyor bu, harika bir şey
- **DynamoDB** — NoSQL veritabanı. İki tablo var: otobüsler için bir tane, duraklar için bir tane
- **EC2** — Uygulamanın çalıştığı sanal sunucu (Ubuntu, t3.micro)
- **IAM** — Lambda'nın DynamoDB'ye yazabilmesi için rol tanımladım

### Frontend
- **Vanilla JS + SVG** — Haritayı sıfırdan SVG ile çizdim, otobüsler ve duraklar JS ile dinamik olarak güncelleniyor
- **D3.js** — Haritada zoom ve sürükleme için ekledim

---

## Sistem nasıl çalışıyor

```
Simülatör → WebSocket → Producer → SQS → Lambda → DynamoDB → Flask API → Tarayıcı
```

Simülatör her saniye 6 otobüs ve 13 durağın verisini üretiyor (konum, yolcu sayısı, hız vs.). Producer bu veriyi WebSocket üzerinden alıp SQS kuyruğuna atıyor. Lambda kuyruğu izliyor, mesaj gelince devreye giriyor ve DynamoDB'ye yazıyor. Tarayıcı da 2 saniyede bir Flask API'yi çekiyor ve haritayı güncelliyor.

---

## Proje yapısı

```
cloud_2/
├── simulator/
│   ├── config.py          # Rotalar, duraklar, otobüsler
│   ├── generator.py       # Veri üretme mantığı
│   └── sensor_simulator.py # WebSocket sunucusu
├── producer/
│   └── producer.py        # SQS'e mesaj atan client
├── lambda_fn/
│   └── lambda_handler.py  # AWS Lambda fonksiyonu
├── backend/
│   ├── app.py             # Flask API
│   └── templates/
│       └── index.html     # Harita arayüzü
├── tests/                 # Unit testler
└── deploy.sh              # AWS kurulum betiği
```

---

## Arayüzde neler var

- Haritada 3 rota (kırmızı, mavi, yeşil hat) ve bunlar üzerinde hareket eden 6 otobüs
- Her otobüsün üzerinde `B1(32/50)` şeklinde anlık doluluk yazıyor
- Durakların yanında `Park(8)` gibi bekleyen yolcu sayısı görünüyor
- Haritaya mouse ile zoom yapılabiliyor, sürüklenebiliyor
- Sağ panelde her otobüsün hızı, yolcu değişimi (`+5` veya `-3` gibi) ve durak listesi var
- Simülasyon hızı ayarlanabiliyor: 0.5x'ten 50x'e kadar seçenek var

---

## Kurulum (lokal)

```bash
git clone <repo>
cd cloud_2
python3 -m venv venv && source venv/bin/activate
pip install flask boto3 websockets aiohttp

# AWS kimlik bilgilerini ayarla
aws configure

# Üç terminal aç:
python -m simulator.sensor_simulator   # Terminal 1
python -m producer.producer            # Terminal 2
cd backend && python app.py            # Terminal 3
```

Sonra `http://localhost:5000` adresine git.

---

## AWS kurulumu

```bash
chmod +x deploy.sh
./deploy.sh
```

Bu betik sırasıyla şunları yapıyor: DynamoDB tablolarını oluşturuyor, IAM rolü tanımlıyor, SQS kuyruğunu açıyor, Lambda fonksiyonunu deploy ediyor ve kuyruğu Lambda'ya bağlıyor.

---

## Geliştirme sürecinde takıldığım yerler

**Kinesis çalışmadı:** Başta mesaj kuyruğu için Kinesis kullanmayı planlamıştım ama yeni AWS hesabımda abonelik hatası verdi. SQS'e geçtim, aynı işi yapıyor zaten.

**Lambda timeout:** Lambda'nın varsayılan timeout'u 3 saniyeydi, DynamoDB'ye toplu yazma bunu aşıyordu. 15 saniyeye çektim, düzeldi.

**Sistem saati:** AWS API istekleri imzalanırken sistem saati ile AWS'nin saati arasında 3 saat fark vardı, tüm istekler reddediliyordu. `sudo date -s "3 hours ago"` ile düzelttim.

**Systemd ve AWS kimlik bilgileri:** Servisi systemd'ye bağlayınca `~/.aws/credentials` dosyasını göremedi. Kimlik bilgilerini servis dosyasına `Environment=` satırı olarak eklemek zorunda kaldım.

**Flask sadece localhost dinliyordu:** EC2'de deploy edince dışarıdan erişemedim çünkü Flask `127.0.0.1`'i dinliyordu. `host="0.0.0.0"` ekleyince çözüldü.

---

## Notlar

- EC2 örneği ücretsiz tier limitlerinde (t3.micro, 750 saat/ay)
- DynamoDB PAY_PER_REQUEST modunda, düşük trafikte neredeyse sıfır maliyet
- Lambda da ücretsiz katmanda (ayda 1 milyon istek bedava)
