# HW2: Metodologia studiului experimental

[Utilizare și algoritmi](README.md) · [Rezultate și concluzii](report.md) · [CSV agregat](results/summary.csv)

## Acoperirea cerințelor

| Cerință | Implementare / date |
| --- | --- |
| 10 variante OpenMP | `matmul.c`: i, j, k; collapse ij/jk/ijk; nested ij/jk/ik/ijk |
| 2 combinații bonus | hybrid ij/k și i/jk |
| Referință secvențială și corectitudine | verificarea fiecărui element după fiecare încălzire/repetare; teste cu oracle Python |
| Măsurare doar calcule | timer în jurul apelului nucleului; pregătirea datelor și verificarea sunt separate |
| Dimensiuni pe scară logaritmică | cuburi 10³ și 100³; forme inegale până la dimensiunea 10000 |
| n mult mai mare decât m | (1000,20,40), (1000,20,800), (10000,20,10000) |
| m mult mai mare decât n | (20,1000,40), (20,1000,800), (50,10000,80) |
| r mult mai mare decât n,m | (20,40,1000) |
| 5 serii aleatoare | seed-uri 1001–1005; aceleași perechi pentru variante/platforme |
| Intrări „best” și „worst” | zeros și UINT64_MAX în campaniile dimensiuni și schedule |
| Repetări și medii | 5 repetări după o încălzire; media repetărilor, apoi media pe seed-uri |
| GP consecutiv și oversubscription | 1–32 pe Victus, 1–8 pe HP-Laptop |
| Static/dynamic/guided, diverse chunk-uri | static implicit, static:1, static:8, dynamic:1, dynamic:8, guided:1, guided:8 |
| Parametri independenți per buclă | `--threads I,J,K`, `--schedule-i/-j/-k`; campania allocation |
| Memorie B pe coloane | layout row vs transposed, aceeași B logică |
| Comparația platformelor | rulări separate pe Victus și HP-Laptop; metadate CPU/RAM/OS/toolchain |
| Date tabelare și grafice | CSV brut/agregat, PNG/SVG, raport Markdown și prezentare HTML |
| Concluzii | minime observate, speedup/eficiență și limite statistice în raport |

## Alegerea spațiului de explorare

Enunțul cere o submulțime reprezentativă a unui domeniu de parametri foarte mare. Profilul implicit `study` separă factorii; nu pretinde că măsoară produsul cartezian al tuturor dimensiunilor, bugetelor, politicilor și layout-urilor.

| Campanie | Forme (n,m,r) | Variante | GP | Intrări | Alte variabile |
| --- | --- | --- | --- | --- | --- |
| dimensions | (10,10,10), (100,100,100), (40,80,60), (1000,20,40), (1000,20,800), (20,1000,40), (20,1000,800), (20,40,1000) | toate 12 + seq, reducere pentru k | 4 | 5 random + zeros + max | static, B row |
| dimensions_large | (10000,20,10000), (50,10000,80) | i, collapse ij + seq | 4 | 1 random | static, B row |
| synchronization | (20,80,30) | parallel k, collapse jk, collapse ijk, nested ijk, fiecare cu atomic/reduction/critical + seq | 8 | 1 random | static, dynamic:8, guided:8 |
| threads | (80,120,100) | toate 12 + seq | consecutiv 1–2×CPU logice, minimum 8 | 5 random | static, B row |
| scaling | (240,360,280) | i, collapse ij + seq | aceeași plajă consecutivă | 5 random | static, B row |
| schedules | (80,120,100) | toate 12 + seq | 4 | 5 random + zeros + max | cele 7 schedule-uri |
| schedules_large | (240,360,280) | i, collapse ij + seq | 4 | 5 random + zeros + max | cele 7 schedule-uri |
| layout | (80,120,100) | toate 12 + seq | 4 | 5 random | B row/transposed |
| layout_large | (800,1200,900) | i, collapse ij + seq | 4 | 1 random | B row/transposed |
| allocation | (20,1200,40), (100,2400,160) | cele 6 variante nested/hybrid + seq | total 8 | 5 random | 3 repartizări × 7 configurații schedule |
| size_sweep | (20,30,40), (40,60,80), (80,120,160), (160,240,320), (320,480,640), (640,960,1280), (800,1200,1600) | i, collapse ij, nested ij + seq | 4 | 5 random | static, B row, raport fix 2:3:4 |
| geometry | (1200,80,400), (80,1200,400), (400,80,1200) | i, j, collapse ij, nested ij + seq | 4 | 5 random | static, B row, 38,4 milioane de produse |
| input_values | (240,360,280) | i, collapse ij + seq | 4 | 5 random + zeros + max | static, B row |

Pentru allocation, politicile i/j/k sunt static/static/static, dynamic:8/dynamic:8/dynamic:8, guided:8/guided:8/guided:8, dynamic:1/guided:2/static:2, static:8/dynamic:8/guided:8, guided:8/static:8/dynamic:8 și dynamic:8/guided:8/static:8. Graficele separă politicile uniforme și două grupuri mixte, apoi separă formele. Barele de dispersie reprezintă deviația standard a repetărilor, nu intervale de încredere. Pentru două niveluri testăm 8×1, 1×8, 4×2; pentru trei niveluri, 8×1×1, 1×1×8, 2×2×2.

Raportul HTML include carduri cu configurațiile planificate, separat de graficele existente. Toate dimensiunile planificate sunt multipli de 10. Noua vedere pe dimensiuni reutilizează toate formele din datele vechi, ordonate după n×m×r, cu timpi în milisecunde pe axă logaritmică. Graficele includ toate variantele, grilă, legendă și evidențiere la hover; cardurile nu afirmă rezultate viitoare. Recomandăm un pilot cu `--series 1` înaintea colectării complete. Limita de 300 s este per invocare, nu per campanie.

Variantele cu k paralel folosesc reducere OpenMP în campaniile generale. Doar `synchronization` compară cele trei metode de sincronizare. Bugetul 8 permite câte două fire pe fiecare nivel din nested ijk. Profilul `smoke` include și aceste metode pe matrici mici; `full` folosește cele 12 variante generale pe formele cerute.

Cazurile mari folosesc numai variantele cu celule independente și referința secvențială. Astfel evităm echipe per celulă și copiile private ale întregii matrice C. La (10000,20,10000), C și referința ocupă împreună aproximativ 1,6 GB. Aceste cazuri sunt planificate, dar nu au fost încă măsurate. Raportul existent descrie colectarea anterioară.

La fiecare configurație sunt cinci repetări ale aceleiași perechi de matrici, distincte de cele cinci seed-uri. Seed-urile sunt fixe pentru reproducere, dar diferite între seriile aleatoare. Configurațiile sunt amestecate într-o ordine pseudoaleatoare reproductibilă (seed 2026); experimentele nu rulează simultan, iar cele două calculatoare sunt parcurse consecutiv. Matricile de aceeași formă/distribuție/seed sunt identice între variante, bugete și schedule-uri.

Matricile mici permit explorarea bugetelor și a variantelor cu echipe interioare. Campaniile mari folosesc i și collapse(ij), iar limitele de execuție păstrează studiul finit.

## Protocol și timeout-uri

Pentru fiecare configurație:

1. Se alocă/gene­rează A și B, se pregătesc layout-ul și paginile rezultatului.
2. Se dezactivează ajustarea dinamică a echipelor și se activează maximum trei niveluri OpenMP.
3. Se probează echipele cerute, în afara măsurării; se salvează min/max realizate pe nivel.
4. Se construiește B logică pe linii și se calculează referința independentă.
5. Se face o încălzire verificată.
6. Pentru fiecare repetare se resetează C, se măsoară nucleul, se verifică toate elementele și se emite o înregistrare JSON.

Benchmark-ul folosește implicit o limită de 300 s, adică 5 minute, pentru fiecare invocare, inclusiv cazurile mari. Limita include pregătirea, referința, încălzirea și repetările. Nu este un prag pentru timpul unui singur nucleu. Opțiunile `--timeout` și `--large-timeout` permit alte limite; `--timeout 0 --large-timeout 0` dezactivează ambele limite. Datele existente au fost colectate cu limitele istorice de 3 s, respectiv 30 s. Pentru noua colectare se folosește alt director `--output`, deoarece setările și scriptul s-au schimbat.

Se păstrează ieșirea completă deja emisă înainte de întrerupere. Un seed care nu a finalizat toate cele cinci repetări nu contribuie deloc la medie. Dacă un grup are doar o parte dintre seed-uri complete, este marcat PARTIAL și exclus din clasamente/grafice. Timeout-ul nu este înlocuit cu valoarea numerică a limitei. O eroare de calcul oprește colectarea cu eroare, în loc să devină un timp valid.

## Statisticile și interpretarea

Pentru timpii t[s,q], unde s este seed-ul și q repetarea:

```text
media_seed[s] = sum(t[s,q], q=1..5) / 5
media_configurație = sum(media_seed[s], s=1..5) / 5
speedup = media_seq / media_paralel
eficiență = speedup / GP
CV = 100 × deviația_standard_a_repetărilor / media_configurație
```

Pentru zeros/max există o singură pereche și cinci repetări. Se păstrează media, mediana, minimul, maximul, deviația standard a repetărilor și deviația standard a mediilor pe seed-uri. Media pe seed-uri are ponderi egale; nu se combină selectiv repetări rapide din configurații întrerupte. CSV-ul agregat include `series_expected`, `series_complete`, `samples`, `timeouts` și `status`.

Referințele `seq` pentru speedup sunt măsurate separat în fiecare campanie și pentru fiecare formă, seed, distribuție și layout. Referința folosită pentru verificarea unui proces paralel nu este tratată drept o repetare suplimentară a benchmark-ului. Pentru o configurație cu mai multe seed-uri, speedup este raportul mediilor, nu media rapoartelor.

„GP optim” și „schedule optim” înseamnă minimum observat în grila dată. Diferențele mici, comparabile cu variația măsurării, nu demonstrează superioritate stabilă. Studiul nu estimează un minim global al spațiului infinit de parametri și nu susține că un singur algoritm este optim în toate cazurile.

## Reproducere și grile suplimentare

Din `HW2`:

```bash
# Colectare pe ambele calculatoare; apoi raport din aceleași date:
python3 benchmark.py --hosts local HP-Laptop --collect-only
python3 analyze.py --input results

# Aceeași durată maximă pentru toate procesele; director nou:
python3 benchmark.py --timeout 10 --large-timeout 10 --collect-only \
  --output results/study_uniform_timeout

# Produs cartezian explicit al dimensiunilor, bugetelor, politicilor și intrărilor:
python3 benchmark.py --profile full --shapes 10x10x10 100x100x100 \
  --max-threads 8 --schedules static static:8 dynamic:1 guided:8 \
  --layouts row transposed --series 5 --repeats 5 --collect-only \
  --output results/full_small

# O singură familie de factori, fără a modifica studiul existent:
python3 benchmark.py --campaigns scaling --max-threads 8 --collect-only \
  --output results/scaling_repeat
```

Profilul `full` adaugă referințele seq o singură dată pentru fiecare formă/layout/intrare. Planul exact este salvat în `plan.json`. Pentru o mașină nouă, instalează GCC/OpenMP și Python, apoi folosește `--hosts nume-ssh` sau copiază directorul HW2 și rulează local. `--collect-only` nu necesită Matplotlib/NumPy.

Reexecutarea unei colectări locale o reia din `runs.jsonl`. Scriptul refuză amestecarea datelor cu surse, plan, mediu OpenMP sau setări diferite. Dacă o invocare a fost întreruptă extern înainte de a finaliza sau marca TIMEOUT, probele ei incomplete sunt eliminate la reluare. Datele dintr-o colectare remote întreruptă rămân în directorul temporar indicat în mesajul de eroare și pot fi recuperate prin SSH/SCP.

## Organizarea datelor pe calculator

Toate măsurătorile active folosite în raport sunt în `results/HP-Laptop/` și `results/victus/`. Pentru fiecare calculator există un singur `plan.json`, `metadata.json`, `runs.jsonl` și `runs.csv`.

Rulările atomic/critical colectate ulterior pe HP-Laptop sunt incluse în aceleași fișiere. Planul conține numai configurațiile active. `repeats_by_config` din metadate declară numărul de repetări pentru fiecare configurație, trei sau cinci. Agregarea păstrează ponderi egale între seed-uri și nu tratează o configurație de trei repetări drept incompletă.

În `HP-Laptop/collection-history/` sunt păstrate planurile și metadatele inițiale, precum și jurnalul complet al colectării ulterioare, inclusiv configurațiile inactive. Aceste fișiere documentează proveniența măsurătorilor și nu intră separat în agregare. Nu există măsurători Victus suplimentare de mutat.

Raportul se regenerează din directorul unic al studiului, fără colectare nouă:

```bash
uv run --with matplotlib --with numpy --with markdown-it-py python measured_report.py
```

Pe Victus, `python3 benchmark.py --profile sync-extension --max-threads 8 --collect-only` adaugă configurațiile atomic/critical lipsă direct în `results/victus/`. Limitează comparația la GP=8, păstrează măsurătorile existente și declară trei repetări numai pentru configurațiile noi. Reluarea sare peste configurațiile încheiate. Scriptul folosește subdirectorul calculatorului curent și verifică sursa nucleului, mediul OpenMP și limitele de timp; nu creează un director separat. Planul și metadatele anterioare sunt păstrate în `collection-history/`.

## Limite asumate

- Aritmetica este uint64_t modulo 2⁶⁴. Nu se măsoară precizie arbitrară și nu se compară mai multe tipuri numerice; acestea sunt extensii opționale în enunț.
- Sunt folosite două platforme fizice accesibile, cu servicii obișnuite active. Metadatele conțin load-ul și guvernorii CPU; nu se pretinde un mediu exclusiv perfect.
- B transpus exclude costul pregătirii din măsurare, conform cerinței de a cronometra calculele propriu-zise.
- Numărul de page faults este înregistrat. Nu există un experiment controlat care să separe cache misses, paginare, frecvență și încărcarea externă.
- Nu se schimbă configurația gazdelor, SMT, guvernorii CPU sau serviciile sistemului. Comparațiile Docker/VM și cu HT dezactivat nu sunt efectuate.
- Cazurile TIMEOUT indică limita bugetului de colectare, fără a stabili un timp precis sau clasamentul între variantele întrerupte.

## Fișiere rezultate

| Fișier | Conținut |
| --- | --- |
| `results/<host>/runs.jsonl` | toate repetările verificate și evenimentele terminale |
| `results/<host>/runs.csv` | aceleași date în format importabil într-un spreadsheet |
| `results/<host>/metadata.json` | hardware, software, mediu, load, momente, hash-uri |
| `results/<host>/plan.json` | fiecare configurație solicitată |
| `results/summary.csv` | agregare pe factori, statisticile și speedup/eficiență |
| `results/failures.csv` | timeout-uri și eventuale erori, fără timpi inventați |
| `report.md` | tabelele măsurate și concluziile |
| `results/dashboard.html` | prezentare autonomă cu imagini încorporate |
| `figures/study/*.png`, `*.svg` | șapte comparații vizuale, pentru prezentare și export |

CSV-urile pot fi importate direct în LibreOffice/Excel, cu separator virgulă și punct zecimal. Raportul se regenerează exclusiv din datele salvate, fără relansarea experimentelor.
