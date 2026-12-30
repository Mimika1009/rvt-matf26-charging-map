# EV punjači u Srbiji

Projekat iz predmeta Razvoj aplikacija u oblaku,
Matematički fakultet, Univerzitet u Beogradu, 2026/2027.

**Autor:** Mihailo Marjanović (116/2019)

## Opis projekta

Web aplikacija za pregled punjača električnih vozila
u Srbiji na interaktivnoj mapi.

Podaci se automatski preuzimaju sa Open Charge Map
servisa i čuvaju u DynamoDB bazi. Korisniku je
omogućena pretraga punjača po gradu, kao i pregled
svih punjača u Srbiji.

## Funkcionalnosti

- Automatsko preuzimanje i osvežavanje podataka na svakih 5 minuta.
- Pretraga punjača po gradu.
- Podrška za latinicu i ćirilicu.
- Normalizacija naziva gradova.
- Interaktivna mapa sa markerima.
- Prikaz osnovnih informacija o punjačima.
- Prikaz broja rezultata pretrage.

### Dodatne funkcionalnosti

- Prikaz svih punjača u Srbiji.
- Bojenje markera prema statusu nedavne verifikacije
  punjača, uz odgovarajuću legendu.

## Tehnologije

- AWS Lambda
- Amazon DynamoDB
- Amazon API Gateway
- Amazon S3
- Amazon EventBridge
- Serverless Framework
- Docker i Docker Compose
- MiniStack i StackDeck
- Python
- JavaScript, HTML i CSS
- Leaflet i OpenStreetMap

## Arhitektura

![Arhitektura projekta](docs/architecture.png)

Aplikacija se sastoji od dve Lambda funkcije:

- `syncChargers` – preuzima podatke sa Open Charge Map
  servisa i ažurira DynamoDB tabelu. Automatski se
  izvršava na svakih 5 minuta.
- `getChargers` – vraća podatke iz DynamoDB baze na
  osnovu HTTP zahteva korisnika.

Za pretragu punjača po gradu koristi se DynamoDB
operacija Query nad globalnim sekundarnim indeksom
TownIndex. Za prikaz svih punjača koristi se operacija
Scan.

Frontend aplikacije je postavljen na S3 bucket i
komunicira sa backendom putem API Gateway-a.

## Pokretanje projekta

### Preduslovi

- Docker
- Docker Compose
- Open Charge Map API ključ
- Internet konekcija

### 1. Konfiguracija API ključa

Ukoliko `.env` fajl sa važećim API ključem već postoji
u glavnom direktorijumu projekta, ovaj korak se može
preskočiti.

U suprotnom, potrebno je kreirati `.env` fajl:

```bash
nano .env
```

U fajl upisati sledeću liniju:

```env
OCM_API_KEY=your-api-key
```

Umesto `your-api-key` potrebno je uneti sopstveni API
ključ dobijen registracijom aplikacije na sajtu
[Open Charge Map](https://openchargemap.org/).

API ključ se čuva lokalno i nije deo Git repozitorijuma.

### 2. Pokretanje lokalnog okruženja

```bash
docker compose up -d
```

### 3. Instalacija zavisnosti

```bash
./bin/npm ci
```

### 4. Postavljanje i pokretanje aplikacije

```bash
./bin/npm run setup
```

Komanda automatski izvršava:

1. Deploy potrebne infrastrukture.
2. Početno preuzimanje i upis podataka u DynamoDB.
3. Postavljanje web stranice na S3 bucket.

Nakon uspešnog izvršavanja komande, u terminalu će
biti ispisana adresa web aplikacije koju je potrebno
otvoriti u browseru.

StackDeck konzola dostupna je na adresi:

http://localhost:4577

## API endpoint

Aplikacija koristi HTTP GET endpoint `/chargers`.

| Zahtev | Opis |
|---|---|
| `GET /chargers?town=Beograd` | Prikaz punjača u Beogradu |
| `GET /chargers?town=Novi%20Sad` | Prikaz punjača u Novom Sadu |
| `GET /chargers?all=true` | Prikaz svih punjača u Srbiji |
| `GET /chargers` | HTTP 400 – nedostaje parametar za pretragu |

Pretraga po gradu koristi DynamoDB Query operaciju nad
indeksom TownIndex, dok prikaz svih punjača koristi
Scan operaciju.

Adresu API Gateway-a moguće je dobiti komandom:

```bash
./bin/npm run url
```

## Dodatne komande

| Komanda | Opis |
|---|---|
| `docker compose up -d` | Pokretanje lokalnog okruženja |
| `./bin/npm run deploy` | Postavljanje infrastrukture |
| `./bin/npm run invoke -- syncChargers` | Ručna sinhronizacija podataka |
| `./bin/npm run upload` | Postavljanje frontenda na S3 |
| `./bin/npm run url` | Prikaz adrese API-ja |
| `./bin/npm run logs -- syncChargers` | Prikaz logova sinhronizacije |
| `docker compose down` | Zaustavljanje okruženja |

Nakon zaustavljanja MiniStack okruženja pomoću
komande `docker compose down`, potrebno je ponovo
pokrenuti okruženje i izvršiti `./bin/npm run setup`,
jer MiniStack podatke čuva u memoriji.

## Struktura projekta

- `functions/` – Lambda funkcije i pomoćni Python moduli.
- `web/` – HTML, CSS i JavaScript fajlovi frontenda.
- `scripts/` – skripta za automatsko postavljanje frontenda.
- `bin/` – pomoćne skripte za izvršavanje npm komandi.
- `docs/` – dokumentacija i dijagram arhitekture.
- `serverless.yml` – definicija AWS infrastrukture.
- `docker-compose.yml` – konfiguracija lokalnog okruženja.
- `package.json` – zavisnosti i npm komande.
- `package-lock.json` – konkretne verzije zavisnosti.
- `.gitignore` – definicija fajlova koji se ne prate kroz Git.

## Ograničenja

Tačnost i potpunost podataka zavise od podataka
dostupnih na Open Charge Map servisu.

Nazivi gradova se normalizuju radi preciznije
pretrage, ali se ne vrši potpuno geografsko
određivanje grada na osnovu koordinata.

Status nedavne verifikacije punjača ne predstavlja
garanciju njegove trenutne dostupnosti.

## Izvor podataka

Podaci o punjačima preuzimaju se sa servisa
[Open Charge Map](https://openchargemap.org/).

Mapa se prikazuje korišćenjem biblioteke Leaflet
i OpenStreetMap podataka.