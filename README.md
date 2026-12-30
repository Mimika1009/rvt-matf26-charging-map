# Projekat: EV punjači u Srbiji

Web aplikacija prikazuje punjače iz Open Charge Map (OCM) na interaktivnoj Leaflet mapi.
Korisnik pretražuje grad latinicom ili ćirilicom, vidi broj rezultata i podatke klikom na marker.

## 1. Arhitektura

```text
Open Charge Map    <- HTTPS GET -    syncChargers Lambda <- EventBridge (svaki sat)
                                         |
                                         | BatchWriteItem
                                         v
                               DynamoDB: chargers-local
                               PK: chargerId, GSI: TownIndex(town)
                                         ^
                                         | Query / Scan
                                         |
Browser (Leaflet) -> API Gateway -> getChargers Lambda
       ^
       | HTML + CSS + JS
       |
S3: ev-chargers-web-local
```

API ključ se koristi samo u Lambda funkciji za sinhronizaciju. Browser nikada ne poziva OCM.
MiniStack lokalno emulira AWS servise; nije potreban AWS nalog.

## 2. Pokretanje od nule (Ubuntu)

Preduslovi: Docker i Docker Compose v2 ili noviji, Chrome/Firefox, internet za OCM
i Leaflet/OpenStreetMap, OCM API ključ. Na hostu nije potreban Node.js ni Python.
Sve komande izvršavaju se iz foldera PROJEKAT.

1. Proveriti Docker:

   ```bash
   docker compose version
   docker info
   ```

2. Pripremiti lokalni ključ (ako .env već postoji, nemoj ga prepisati):

   ```bash
   test -f .env || cp .env.example .env
   nano .env
   ```

   U fajlu treba da se nalazi:

   ```dotenv
   OCM_API_KEY=your-key-here
   ```

   Zameniti samo vrednost sopstvenim ključem. Sačuvati u nano: Ctrl+O, Enter,
   Ctrl+X. Fajl .env je već u .gitignore. Provera: `git check-ignore .env`.
   Nikada ne dodavati .env ili .serverless/ u git.

3. Pokrenuti MiniStack i StackDeck (ako su portovi zauzeti, zaustaviti drugi emulator):

   ```bash
   docker compose up -d
   docker compose ps
   ```

4. Instalirati zavisnosti u predviđenom Node 22 kontejneru, a ne preko starog
   Node-a na hostu:

   ```bash
   ./bin/npm ci
   ```

5. Deploy, prvo preuzimanje podataka i postavljanje web stranice jednom komandom:

   ```bash
   ./bin/npm run setup
   ```

   Ova npm skripta automatski izvršava deploy, invoke syncChargers i upload.
   U terminalu će na kraju ispisati punu adresu stranice sa trenutnim API ID-jem.
   Otvoriti baš tu adresu u Firefox-u ili Chrome-u (ne direktno web/index.html).
   Prva pretraga je automatska za Beograd. Ako GSI nakon upisa nakratko ne prikaže
   rezultate, ponoviti pretragu.

StackDeck: http://localhost:4577. U njemu se mogu videti tabela, Lambda funkcije,
S3 bucket i logovi. MiniStack iz ovog projekta koristi isti Compose naziv kao vežbe.

## 3. Komande i demonstracija za odbranu

```bash
./bin/npm run deploy
./bin/npm run invoke -- syncChargers
./bin/npm run logs -- syncChargers
./bin/npm run url
./bin/npm run upload
```

- `deploy`: kreira/ažurira sve resurse iz serverless.yml.
- `invoke`: odmah preuzima podatke sa OCM, ne čeka zakazani interval.
- `logs`: prikazuje rezultat poslednjih izvršavanja.
- `url`: prikazuje adresu GET endpointa /chargers.
- `upload`: automatski šalje index.html, app.js i style.css u S3 i ispisuje link.

Za proveru iz terminala kopirajte adresu koju ispiše npm run url, bez reči GET,
u promenljivu API (ne morate unositi OCM ključ):

```bash
API="http://<id>.execute-api.localhost:4566/chargers"
curl -G "$API" --data-urlencode "town=  БЕОГРАД "
curl -G "$API" --data-urlencode "town=Belgrade"
curl "$API"
```

Očekuje se JSON oblika `{"count": N, "chargers": [...]}`. Broj zavisi od stanja
OCM-a, a obe prve pretrage treba da vrate isti skup ID-jeva.

Zaustavljanje: `docker compose down`. Emulator čuva podatke u memoriji, zato
posle ponovnog pokretanja treba ponoviti `docker compose up -d` i
`./bin/npm run setup` i otvoriti novu ispisanu adresu.

## 4. Funkcionalnosti i odluke

- Sinhronizacija na svakih sat vremena (EventBridge), uz početni ručni invoke.
- Svaki punjač ima jedinstveni chargerId. Ponovljeni upis ažurira isti zapis
  umesto da pravi duplikate. ID-jevi kojih nema u novom validnom odgovoru se brišu.
- Da se ne izgube prethodni podaci, neuspešan HTTP zahtev, prazan odgovor ili
  dostignut limit od 10.000 rezultata prekidaju sinhronizaciju pre upisa.
  Zapisi bez upotrebljivog ID-ja ili koordinata se preskaču. Osvežavanje nije
  transakcija nad celom tabelom; za proizvodnu verziju mogao bi se koristiti
  verzionisani snapshot.
- Normalizacija: mala slova, transliteracija ćirilice, uklanjanje dijakritike,
  višestruki razmaci, poznati dodatni izrazi (municipality) i alias Belgrade.
  Kada nema grada, poštanski broj 11xxx daje približnu klasifikaciju Beograd;
  u ostalim slučajevima se koristi nepoznato. Ovo nije geokodiranje i ne rešava
  proizvoljne pogrešno unete gradove. U popup-u je originalni naziv iz OCM-a.
- Pretraga grada se izvršava na serveru (Query nad TownIndex), ne filtriranjem
  svih punjača u browseru.
- Popup sadrži naziv, adresu, grad, poštanski broj, broj mesta/priključaka
  prema OCM polju NumberOfPoints, status nedavne verifikacije i ID.
  Ako podatak nedostaje, prikazuje se N/A. IsRecentlyVerified nije garancija
  da punjač trenutno radi.
- Dodatak 1: cela Srbija (prazan town, odnosno dugme Cela Srbija) koristi Scan.
  Scan je ovde opravdan jer je cilj da se pročita cela mala tabela.
- Dodatak 2: boje i legenda: zelena za nedavno verifikovan, narandžasta za
  neverifikovan, siva ako podatak nedostaje.
- Paginacija Query i Scan prati LastEvaluatedKey, da se ne izgube rezultati
  kada odgovor pređe ograničenje jedne strane.

## 5. Gde je koji kod i sa kog časa

U ZIP-u su samo postojeći fajlovi, bez novih izvornih fajlova.

| Fajl | Šta radi | Gradivo / izvor pristupa |
|---|---|---|
| serverless.yml | Lambda funkcije, environment, IAM, HTTP API, tabela, GSI, S3, CORS i schedule | 01-Compute-i-IAM.pdf; 03-IaC-API-Gateway-Serverless.pdf; 04-DynamoDB.pdf; 05-serverless; 06/06-cas-1-apigateway; 06/06-cas-2-dynamo. S3/GSI/CORS konkretan šablon iz 07/07-shop. Zakazivanje izvan 1–6. |
| functions/sync_chargers.py | HTTP GET sa OCM-a, pretvaranje podataka, upis i uklanjanje starih ID-jeva | Lambda handler iz 05-serverless (JS primer, ovde Python); DynamoDB upis iz 06-cas-2-dynamo; batch write po uzoru na 07-shop/functions/seedProducts.js. urllib, Decimal i OCM JSON izvan gradiva 1–6. |
| functions/get_chargers.py | Query po gradu ili Scan za sve, JSON odgovor | API Gateway GET i query parametri iz 06-cas-1-apigateway; 04-DynamoDB.pdf (Query/Scan/GSI); Scan iz 06-cas-2-dynamo; 07-shop/functions/listProducts.js. |
| functions/towns.py | Normalizacija imena grada pri upisu i pretrazi | Python unicodedata, transliteracija, regularni izrazi: van gradiva; polazni kostur. |
| functions/db.py | Kreiranje boto3 table objekta, TABLE_NAME | Postojeći fajl nije menjan; ideja environment iz 06-cas-2-dynamo. |
| functions/responses.py | HTTP status i JSON, Decimal konverzija | Postojeći fajl nije menjan; analogno http.js iz 06-cas-1-apigateway. |
| scripts/upload-web.js | PutObject za tri web fajla, automatski pronalazi API ID | 07-shop/scripts/upload-web.js (van traženog opsega, ali dozvoljeno); execFileSync za automatski URL. |
| web/app.js | fetch, Leaflet markeri, popup, fitBounds i boje | JavaScript DOM, HTTP GET, Leaflet (van 1–6), polazni app.js. |
| web/index.html i web/style.css | Forma, mapa, status, legenda, footer | HTML/CSS (polazna struktura, van AWS gradiva). |
| package.json | npm run setup povezuje deploy, invoke i upload | npm skripte i Serverless Framework iz 05-serverless. |
| docker-compose.yml, bin/ | MiniStack, StackDeck i Node u Docker-u | Postojeće okruženje iz vežbi; bez izmene. |
| .env.example i .gitignore | Lokalni API ključ izvan git-a | Polazna struktura; bez izmene. |

Napomena: u priloženom ZIP-u četiri PDF-a nose oznake predavanja 2–4, dok
folderi 05 i 06 predstavljaju praktične vežbe. Networking/VPC iz 02-Networking-VPC.pdf
objašnjava region, mrežu i dostupnost servisa. Ovde nije kreiran poseban VPC
zato što lokalni emulator koristi Docker mrežu, a Lambda nije vezana za privatni subnet.

## 6. Šta treba znati za usmenu odbranu

1. **Zašto dve Lambda funkcije?** Sync je pozadinski posao koji preuzima i
   čuva podatke, dok get samo čita već sačuvane podatke za korisnika.
2. **Zašto GSI?** Glavni ključ je ID punjača, a grad nije jedinstven. Sekundarni
   indeks TownIndex sa partition key town omogućava brzu pretragu grada.
3. **Zašto Query, ne Scan?** Query čita samo vrednost ključa u indeksu. Scan
   prolazi kroz celu tabelu i skuplji je; primenjuje se kad se traže svi punjači.
4. **IAM i CORS nisu isto.** IAM dozvoljava Lambdi operacije nad bazom, CORS
   browseru omogućava da pročita odgovor API-ja sa drugog origin-a.
5. **Gde je ključ?** U lokalnom .env, Serverless ga prosleđuje samo sync
   Lambdi. Ne šalje se web stranici niti se commit-uje.
6. **Šta je IaC?** serverless.yml opisuje infrastrukturu; deploy automatski
   kreira CloudFormation stack, funkcije, tabelu i bucket.
7. **Zašto S3?** Standardni statički web hosting ne zahteva zaseban web server.
8. **Zašto Decimal?** boto3 ne prihvata float u DynamoDB; helper to_number
   vraća Decimal nazad u JSON broj.
9. **Zašto isti normalize_town na oba mesta?** Ključevi su tačni stringovi;
   obe strane moraju proizvesti isti ključ da bi Query našao zapis.

## 7. Problemi i provere

- Port 4566/4577 zauzet: ugasiti raniji emulator.
- Inaccessible host ministack: proveriti `docker compose ps`.
- OCM 401/403: proveriti ključ i logove (kod šalje User-Agent).
- Permission denied za bin skripte: `chmod +x bin/_run bin/node bin/npm bin/npx bin/sls`.
- Failed to fetch: proveriti API ID, adresu stranice i CORS.
- Mapa bez pločica: potreban pristup sajtovima unpkg i tile.openstreetmap.org.
- Ako npm upozori na stare zavisnosti: ne koristiti npm audit fix --force,
  verzije su preuzete iz materijala kursa.

Implementacija je proverena statički, komandom Serverless package (generisani
CloudFormation i Lambda ZIP) i lokalnim testovima sa simuliranim DynamoDB i OCM odgovorima. Nije izvršen pravi Docker/MiniStack deploy u
okruženju u kojem je pripremljen kod (Docker nije dostupan); potrebno je
pokrenuti gore navedene komande na računaru pre odbrane.
