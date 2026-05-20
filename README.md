# Haber Agent

RSS ve NewsAPI kaynaklarından haber toplayıp günlük özet e-postası gönderen bir agent.

## Kurulum

### 1. Bağımlılıkları yükle

```bash
cd news_agent
pip install -r requirements.txt
```

### 2. Ortam değişkenlerini ayarla

```bash
cp .env.example .env
```

`.env` dosyasını düzenle:

| Değişken | Açıklama |
|---|---|
| `NEWS_API_KEY` | [newsapi.org](https://newsapi.org/register) adresinden ücretsiz kayıt |
| `GMAIL_SENDER` | Gönderici Gmail adresi |
| `GMAIL_APP_PASSWORD` | Gmail App Password (aşağıya bak) |
| `GMAIL_RECIPIENT` | Alıcı e-posta adresi (kendiniz olabilir) |
| `SEND_HOUR` | Gönderim saati (24 saat, örn: `08`) |
| `SEND_MINUTE` | Gönderim dakikası (örn: `00`) |

### Gmail App Password nasıl alınır?

1. [myaccount.google.com/security](https://myaccount.google.com/security) adresine git
2. **2 Adımlı Doğrulama**'yı etkinleştir (zorunlu)
3. Arama kutusuna "App passwords" yaz → **Uygulama şifreleri**
4. Uygulama: **Mail**, Cihaz: **Other (Custom)** → `news-agent` yaz
5. Oluşturulan 16 haneli şifreyi `GMAIL_APP_PASSWORD` olarak kullan

### 3. Agent'ı çalıştır

```bash
python news_agent.py
```

İlk çalıştırmada hemen bir e-posta gönderir (test amaçlı), ardından her gün belirtilen saatte çalışır.

### Arka planda çalıştırma (macOS)

```bash
nohup python news_agent.py > /dev/null 2>&1 &
```

Durdurmak için:
```bash
pkill -f news_agent.py
```

## Haber Kaynakları

### RSS Feeds
- **Teknoloji**: TechCrunch, The Verge, Wired, Ars Technica, MIT Tech Review
- **Dünya**: BBC World, Reuters, Al Jazeera, NY Times World
- **Finans**: Bloomberg, CNBC, Financial Times, MarketWatch

### NewsAPI
- Technology, General (World), Business kategorileri

## Özelleştirme

`rss_sources.py` dosyasını düzenleyerek kendi haber kaynaklarınızı ekleyebilirsiniz.
