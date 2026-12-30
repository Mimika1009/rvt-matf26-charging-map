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

- Automatsko osvežavanje podataka na svakih sat vremena.
- Pretraga punjača po gradu.
- Podrška za latinicu i ćirilicu.
- Normalizacija naziva gradova.
- Interaktivna mapa sa markerima.
- Prikaz osnovnih informacija o punjačima.
- Prikaz broja rezultata.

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
  izvršava na svakih sat vremena.
- `getChargers` – vraća podatke iz DynamoDB baze na
  osnovu HTTP zahteva korisnika.

Za pretragu punjača po gradu koristi se DynamoDB
operacija Query nad globalnim sekundarnim indeksom
TownIndex. Za prikaz svih punjača koristi se Scan.

Frontend aplikacije je postavljen na S3 bucket i
komunicira sa backendom putem API Gateway-a.

## Pokretanje projekta

### Preduslovi

- Docker
- Docker Compose
- Open Charge Map API ključ
- Internet konekcija

### 1. Konfiguracija API ključa

Kopirati `.env.example` u `.env`:

```bash
cp .env.example .env
```

U `.env` fajl uneti sopstveni API ključ:

```env
OCM_API_KEY=your-api-key
```

API ključ se čuva lokalno i nije deo repozitorijuma.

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

Komanda automatski izvršava deploy infrastrukture,
početnu sinhronizaciju podataka i postavljanje
web stranice na S3.

Nakon izvršavanja komande, u terminalu će biti
ispisana adresa web aplikacije.

StackDeck konzola dostupna je na:

http://localhost:4577

## Dodatne komande

| Komanda | Opis |
|---|---|
| `./bin/npm run deploy` | Postavljanje infrastrukture |
| `./bin/npm run invoke -- syncChargers` | Ručna sinhronizacija podataka |
| `./bin/npm run upload` | Postavljanje frontenda na S3 |
| `./bin/npm run url` | Prikaz adrese API-ja |
| `./bin/npm run logs -- syncChargers` | Prikaz logova sinhronizacije |
| `docker compose down` | Zaustavljanje okruženja |

## Struktura projekta

- `functions/` – Lambda funkcije i pomoćni Python moduli
- `web/` – frontend aplikacije
- `scripts/` – skripta za postavljanje frontenda
- `bin/` – pomoćne skripte za izvršavanje npm komandi
- `docs/` – dokumentacija i dijagram arhitekture
- `serverless.yml` – definicija AWS infrastrukture
- `docker-compose.yml` – konfiguracija lokalnog okruženja

## Ograničenja

Tačnost podataka zavisi od podataka dostupnih na
Open Charge Map servisu. Nazivi gradova se normalizuju,
ali se ne vrši potpuno geografsko određivanje grada
na osnovu koordinata.

## Izvor podataka

[Open Charge Map](https://openchargemap.org/)