<!-- completed-study -->
# HW2: rezultate experimentale măsurate

Campania din `../study-2026-11-27`. Raportul folosește HP-Laptop, victus. 47,026 repetări verificate, 2,742 grupuri agregate. 0 erori și 0 timeout-uri.

Cardurile de planificare au fost înlocuite cu rezultatele experimentelor colectate între 27 noiembrie și 4 decembrie 2026.

Campania suplimentară pentru HP-Laptop: 560/560 configurații încheiate; 560 configurații incluse. Grupurile intră în grafice după încheierea tuturor seed-urilor planificate. Celulele fără măsurători rămân goale.

## Platforme și metodologie

HP-Laptop: Intel(R) Core(TM) i7-7500U CPU @ 2.70GHz; 4 CPU logice disponibile; GCC 13.3, `-O3 -std=c11 -fopenmp`. Governor: powersave. Load 1 min la început/final: 1.27/3.84.

victus: 12th Gen Intel(R) Core(TM) i5-12500H; 16 CPU logice disponibile; GCC 13.3, `-O3 -std=c11 -fopenmp`. Governor: powersave. Load 1 min la început/final: 0.06/3.00.

Timpii măsoară apelul nucleului cu `omp_get_wtime()`, inclusiv costurile OpenMP. Generarea, alocarea matricilor, transpunerea B și verificarea sunt în afara timerului. Aritmetică `uint64_t` modulo 2⁶⁴. `OMP_WAIT_POLICY=PASSIVE`, `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=FALSE`.

Media se calculează întâi pe repetările fiecărui seed, apoi pe seed-uri cu ponderi egale. Campania originală are cinci repetări. În campania suplimentară, configurațiile încheiate păstrează cele cinci repetări, iar configurațiile rămase folosesc trei repetări. Campania suplimentară folosește seed-urile random 1001, 1002 și 1003. Campania originală folosește seed-urile 1001 la 1005, cu excepția campaniilor synchronization, layout_large și dimensions_large, care folosesc seed 1001. Zeros și max folosesc câte un seed. GP este produsul echipelor active; seq folosește un fir. Barele de eroare arată deviația standard a repetărilor, nu intervale de încredere.

Planul salvat, identificatorii tuturor configurațiilor și repetările verificate au fost validate înaintea agregării. Sistemul nu a fost izolat de celelalte aplicații. Diferențele mici și măsurătorile cu CV mare cer prudență.

## Acoperirea campaniilor

| Mașină | Campanie | Configurații | Repetări verificate |
| --- | --- | --- | --- |
| HP-Laptop | allocation | 1522 | 7166 |
| HP-Laptop | dimensions | 832 | 3968 |
| HP-Laptop | dimensions_large | 6 | 30 |
| HP-Laptop | geometry | 75 | 375 |
| HP-Laptop | input_values | 21 | 105 |
| HP-Laptop | layout | 154 | 726 |
| HP-Laptop | layout_large | 6 | 30 |
| HP-Laptop | scaling | 85 | 425 |
| HP-Laptop | schedules | 679 | 3235 |
| HP-Laptop | schedules_large | 105 | 525 |
| HP-Laptop | size_sweep | 140 | 700 |
| HP-Laptop | synchronization | 37 | 185 |
| HP-Laptop | threads | 581 | 2741 |
| victus | allocation | 1270 | 6350 |
| victus | dimensions | 728 | 3640 |
| victus | dimensions_large | 6 | 30 |
| victus | geometry | 75 | 375 |
| victus | input_values | 21 | 105 |
| victus | layout | 130 | 650 |
| victus | layout_large | 6 | 30 |
| victus | scaling | 325 | 1625 |
| victus | schedules | 595 | 2975 |
| victus | schedules_large | 105 | 525 |
| victus | size_sweep | 140 | 700 |
| victus | synchronization | 37 | 185 |
| victus | threads | 1925 | 9625 |

## Dimensiuni și alegerea variantei

HP-Laptop: Forme n×m×r: 10×10×10, 20×40×1000, 20×1000×40, 20×1000×800, 40×80×60, 100×100×100, 1000×20×40, 1000×20×800. Variante: collapse_ij, collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 10×10×10, 20×40×1000, 20×1000×40, 20×1000×800, 40×80×60, 100×100×100, 1000×20×40, 1000×20×800. Variante: collapse_ij, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Dimensiuni și alegerea variantei](../../figures/study-completed/HP-Laptop/dimensions.png)

### Constatări pentru HP-Laptop

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 10×10×10 | 1,000 | seq | 0.00090068 | 1.000 | 25.5% |
| 40×80×60 | 192,000 | collapse_ij | 0.13729 | 1.153 | 22.8% |
| 20×40×1000 | 800,000 | collapse_ij | 0.50701 | 1.375 | 21.3% |
| 20×1000×40 | 800,000 | parallel_i | 0.52701 | 1.567 | 19.9% |
| 1000×20×40 | 800,000 | parallel_i | 0.42827 | 1.364 | 22.3% |
| 100×100×100 | 1,000,000 | collapse_ij | 0.57374 | 1.463 | 18.1% |
| 20×1000×800 | 16,000,000 | seq | 33.379 | 1.000 | 3.9% |
| 1000×20×800 | 16,000,000 | parallel_i | 7.1068 | 1.777 | 23.4% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 10×10×10 | 1,000 | seq | 0.00098816 | 1.000 | 6.4% |
| 40×80×60 | 192,000 | collapse_ij | 0.11501 | 1.309 | 28.0% |
| 20×40×1000 | 800,000 | parallel_i | 0.25868 | 2.540 | 13.6% |
| 20×1000×40 | 800,000 | parallel_i | 0.47295 | 1.536 | 13.0% |
| 1000×20×40 | 800,000 | collapse_ij | 0.26105 | 1.651 | 16.0% |
| 100×100×100 | 1,000,000 | collapse_ij | 0.33217 | 2.220 | 6.8% |
| 20×1000×800 | 16,000,000 | parallel_i | 6.5607 | 3.092 | 14.9% |
| 1000×20×800 | 16,000,000 | collapse_ij | 4.0811 | 2.127 | 18.2% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Dimensiunea schimbă avantajul paralelizării

HP-Laptop: Forme n×m×r: 10×10×10, 20×40×1000, 20×1000×40, 20×1000×800, 40×80×60, 100×100×100, 1000×20×40, 1000×20×800. Variante: collapse_ij, collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 10×10×10, 20×40×1000, 20×1000×40, 20×1000×800, 40×80×60, 100×100×100, 1000×20×40, 1000×20×800. Variante: collapse_ij, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Dimensiunea schimbă avantajul paralelizării](../../figures/study-completed/HP-Laptop/dimension_lines.png)

### Constatări pentru HP-Laptop

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 10×10×10 | 1,000 | seq | 0.00090068 | 1.000 | 25.5% |
| 40×80×60 | 192,000 | collapse_ij | 0.13729 | 1.153 | 22.8% |
| 20×40×1000 | 800,000 | collapse_ij | 0.50701 | 1.375 | 21.3% |
| 20×1000×40 | 800,000 | parallel_i | 0.52701 | 1.567 | 19.9% |
| 1000×20×40 | 800,000 | parallel_i | 0.42827 | 1.364 | 22.3% |
| 100×100×100 | 1,000,000 | collapse_ij | 0.57374 | 1.463 | 18.1% |
| 20×1000×800 | 16,000,000 | seq | 33.379 | 1.000 | 3.9% |
| 1000×20×800 | 16,000,000 | parallel_i | 7.1068 | 1.777 | 23.4% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 10×10×10 | 1,000 | seq | 0.00098816 | 1.000 | 6.4% |
| 40×80×60 | 192,000 | collapse_ij | 0.11501 | 1.309 | 28.0% |
| 20×40×1000 | 800,000 | parallel_i | 0.25868 | 2.540 | 13.6% |
| 20×1000×40 | 800,000 | parallel_i | 0.47295 | 1.536 | 13.0% |
| 1000×20×40 | 800,000 | collapse_ij | 0.26105 | 1.651 | 16.0% |
| 100×100×100 | 1,000,000 | collapse_ij | 0.33217 | 2.220 | 6.8% |
| 20×1000×800 | 16,000,000 | parallel_i | 6.5607 | 3.092 | 14.9% |
| 1000×20×800 | 16,000,000 | collapse_ij | 4.0811 | 2.127 | 18.2% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Dimensiuni cu raport fix 2:3:4

HP-Laptop: Forme n×m×r: 20×30×40, 40×60×80, 80×120×160, 160×240×320, 320×480×640, 640×960×1280, 800×1200×1600. Variante: collapse_ij, nested_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×30×40, 40×60×80, 80×120×160, 160×240×320, 320×480×640, 640×960×1280, 800×1200×1600. Variante: collapse_ij, nested_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Dimensiuni cu raport fix 2:3:4](../../figures/study-completed/HP-Laptop/size_sweep.png)

### Constatări pentru HP-Laptop

În secvența cu raport fix, prima dimensiune la care o variantă paralelă are media minimă este 80×120×160, cu parallel_i. Aceasta este o observație pe dimensiunile măsurate, nu un prag universal.

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 20×30×40 | 24,000 | seq | 0.017855 | 1.000 | 21.5% |
| 40×60×80 | 192,000 | seq | 0.14222 | 1.000 | 10.5% |
| 80×120×160 | 1,536,000 | parallel_i | 0.9229 | 1.391 | 21.9% |
| 160×240×320 | 12,288,000 | collapse_ij | 7.7096 | 1.653 | 16.1% |
| 320×480×640 | 98,304,000 | collapse_ij | 85.752 | 2.017 | 4.7% |
| 640×960×1280 | 786,432,000 | parallel_i | 1683.8 | 1.291 | 3.5% |
| 800×1200×1600 | 1,536,000,000 | collapse_ij | 3317.9 | 1.117 | 3.3% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

În secvența cu raport fix, prima dimensiune la care o variantă paralelă are media minimă este 40×60×80, cu collapse_ij. Aceasta este o observație pe dimensiunile măsurate, nu un prag universal.

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 20×30×40 | 24,000 | seq | 0.020097 | 1.000 | 6.8% |
| 40×60×80 | 192,000 | collapse_ij | 0.11168 | 1.326 | 31.2% |
| 80×120×160 | 1,536,000 | collapse_ij | 0.51965 | 2.118 | 11.6% |
| 160×240×320 | 12,288,000 | collapse_ij | 4.9125 | 2.299 | 21.0% |
| 320×480×640 | 98,304,000 | collapse_ij | 31.553 | 3.799 | 6.7% |
| 640×960×1280 | 786,432,000 | collapse_ij | 679.18 | 3.882 | 0.9% |
| 800×1200×1600 | 1,536,000,000 | parallel_i | 607.79 | 4.277 | 2.8% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Forme dreptunghiulare cu volum egal

HP-Laptop: Forme n×m×r: 80×1200×400, 400×80×1200, 1200×80×400. Variante: collapse_ij, nested_ij, parallel_i, parallel_j, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 80×1200×400, 400×80×1200, 1200×80×400. Variante: collapse_ij, nested_ij, parallel_i, parallel_j, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Forme dreptunghiulare cu volum egal](../../figures/study-completed/HP-Laptop/measured_geometry.png)

### Constatări pentru HP-Laptop

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 80×1200×400 | 38,400,000 | seq | 60.404 | 1.000 | 9.9% |
| 400×80×1200 | 38,400,000 | parallel_i | 15.64 | 2.209 | 14.1% |
| 1200×80×400 | 38,400,000 | collapse_ij | 16.728 | 2.026 | 12.9% |

collapse_ij: 1200×80×400 are timpul minim; 80×1200×400 durează de 4.29 ori mai mult la același număr de produse.

nested_ij: 400×80×1200 are timpul minim; 80×1200×400 durează de 2.25 ori mai mult la același număr de produse.

parallel_i: 400×80×1200 are timpul minim; 80×1200×400 durează de 4.42 ori mai mult la același număr de produse.

parallel_j: 400×80×1200 are timpul minim; 80×1200×400 durează de 3.14 ori mai mult la același număr de produse.

seq: 1200×80×400 are timpul minim; 80×1200×400 durează de 1.78 ori mai mult la același număr de produse.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 80×1200×400 | 38,400,000 | parallel_j | 12.226 | 3.530 | 21.9% |
| 400×80×1200 | 38,400,000 | collapse_ij | 8.2873 | 3.474 | 14.4% |
| 1200×80×400 | 38,400,000 | collapse_ij | 7.6651 | 3.706 | 18.4% |

collapse_ij: 1200×80×400 are timpul minim; 80×1200×400 durează de 1.60 ori mai mult la același număr de produse.

nested_ij: 400×80×1200 are timpul minim; 1200×80×400 durează de 1.78 ori mai mult la același număr de produse.

parallel_i: 400×80×1200 are timpul minim; 80×1200×400 durează de 1.65 ori mai mult la același număr de produse.

parallel_j: 400×80×1200 are timpul minim; 1200×80×400 durează de 1.74 ori mai mult la același număr de produse.

seq: 1200×80×400 are timpul minim; 80×1200×400 durează de 1.52 ori mai mult la același număr de produse.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Cazurile cu dimensiunea 10000

HP-Laptop: Forme n×m×r: 50×10000×80, 10000×20×10000. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 50×10000×80, 10000×20×10000. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Cazurile cu dimensiunea 10000](../../figures/study-completed/HP-Laptop/measured_dimensions_large.png)

### Constatări pentru HP-Laptop

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 50×10000×80 | 40,000,000 | seq | 114.82 | 1.000 | 1.8% |
| 10000×20×10000 | 2,000,000,000 | parallel_i | 869.91 | 1.731 | 17.8% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Formă | Produse | Minim observat | Timp ms | Tseq / Tmin | CV |
| --- | --- | --- | --- | --- | --- |
| 50×10000×80 | 40,000,000 | collapse_ij | 19.106 | 3.793 | 0.4% |
| 10000×20×10000 | 2,000,000,000 | collapse_ij | 307.96 | 3.798 | 1.2% |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Bugetul de thread-uri

HP-Laptop: Forme n×m×r: 80×120×100. Variante: collapse_ij, collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction. GP: 1, 2, 3, 4, 5, 6, 7, 8. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 80×120×100. Variante: collapse_ij, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction. GP: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Bugetul de thread-uri](../../figures/study-completed/HP-Laptop/threads.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este collapse_ij, GP=4, Ti,Tj,Tk=4,1,1, static / static / static: 0.4478 ms, CV 27.3%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B row | 0.44776 | 27.3% | 1.685 |
| collapse_ijk_atomic | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B row | 3.7722 | 16.1% | 0.200 |
| collapse_ijk_critical | GP=1; Ti,Tj,Tk=1,1,1; static / static / static; B row | 17.452 | 13.2% | 0.043 |
| collapse_ijk_reduction | GP=6; Ti,Tj,Tk=6,1,1; static / static / static; B row | 1.1064 | 20.1% | 0.682 |
| collapse_jk_reduction | GP=1; Ti,Tj,Tk=1,1,1; static / static / static; B row | 1.903 | 10.4% | 0.396 |
| hybrid_i_jk_reduction | GP=7; Ti,Tj,Tk=7,1,1; static / static / static; B row | 1.105 | 13.8% | 0.683 |
| hybrid_ij_k_reduction | GP=7; Ti,Tj,Tk=7,1,1; static / static / static; B row | 7.8983 | 23.0% | 0.096 |
| nested_ij | GP=3; Ti,Tj,Tk=3,1,1; static / static / static; B row | 0.58645 | 13.9% | 1.286 |
| nested_ijk_atomic | GP=7; Ti,Tj,Tk=7,1,1; static / static / static; B row | 11.247 | 5.9% | 0.067 |
| nested_ijk_critical | GP=1; Ti,Tj,Tk=1,1,1; static / static / static; B row | 30.745 | 11.3% | 0.025 |
| nested_ijk_reduction | GP=5; Ti,Tj,Tk=5,1,1; static / static / static; B row | 7.6601 | 15.1% | 0.098 |
| nested_ik_reduction | GP=7; Ti,Tj,Tk=7,1,1; static / static / static; B row | 7.8496 | 5.7% | 0.096 |
| nested_jk_reduction | GP=3; Ti,Tj,Tk=1,3,1; static / static / static; B row | 10.009 | 17.3% | 0.075 |
| parallel_i | GP=5; Ti,Tj,Tk=5,1,1; static / static / static; B row | 0.49292 | 20.1% | 1.531 |
| parallel_j | GP=1; Ti,Tj,Tk=1,1,1; static / static / static; B row | 0.72589 | 12.6% | 1.039 |
| parallel_k_reduction | GP=1; Ti,Tj,Tk=1,1,1; static / static / static; B row | 8.5721 | 11.7% | 0.088 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este collapse_ij, GP=15, Ti,Tj,Tk=15,1,1, static / static / static: 0.1832 ms, CV 29.6%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=15; Ti,Tj,Tk=15,1,1; static / static / static; B row | 0.18319 | 29.6% | 4.213 |
| collapse_ijk_reduction | GP=10; Ti,Tj,Tk=10,1,1; static / static / static; B row | 0.36109 | 17.5% | 2.138 |
| collapse_jk_reduction | GP=5; Ti,Tj,Tk=1,5,1; static / static / static; B row | 1.3061 | 5.7% | 0.591 |
| hybrid_i_jk_reduction | GP=11; Ti,Tj,Tk=11,1,1; static / static / static; B row | 0.34495 | 10.8% | 2.238 |
| hybrid_ij_k_reduction | GP=13; Ti,Tj,Tk=13,1,1; static / static / static; B row | 0.73675 | 8.0% | 1.048 |
| nested_ij | GP=13; Ti,Tj,Tk=13,1,1; static / static / static; B row | 0.19972 | 16.4% | 3.865 |
| nested_ijk_reduction | GP=13; Ti,Tj,Tk=13,1,1; static / static / static; B row | 0.76287 | 11.4% | 1.012 |
| nested_ik_reduction | GP=13; Ti,Tj,Tk=13,1,1; static / static / static; B row | 0.76931 | 7.1% | 1.003 |
| nested_jk_reduction | GP=11; Ti,Tj,Tk=1,11,1; static / static / static; B row | 2.1046 | 17.5% | 0.367 |
| parallel_i | GP=16; Ti,Tj,Tk=16,1,1; static / static / static; B row | 0.18929 | 31.5% | 4.078 |
| parallel_j | GP=1; Ti,Tj,Tk=1,1,1; static / static / static; B row | 0.63448 | 15.5% | 1.217 |
| parallel_k_reduction | GP=1; Ti,Tj,Tk=1,1,1; static / static / static; B row | 3.117 | 0.8% | 0.248 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Scalare pe matrici mai mari

HP-Laptop: Forme n×m×r: 240×360×280. Variante: collapse_ij, parallel_i, seq. GP: 1, 2, 3, 4, 5, 6, 7, 8. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 240×360×280. Variante: collapse_ij, parallel_i, seq. GP: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32. Schedule i/j/k: static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Scalare pe matrici mai mari](../../figures/study-completed/HP-Laptop/speedup.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este parallel_i, GP=5, Ti,Tj,Tk=5,1,1, static / static / static: 10.54 ms, CV 13.4%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=2; Ti,Tj,Tk=2,1,1; static / static / static; B row | 11.24 | 21.2% | 1.902 |
| parallel_i | GP=5; Ti,Tj,Tk=5,1,1; static / static / static; B row | 10.542 | 13.4% | 2.027 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este parallel_i, GP=14, Ti,Tj,Tk=14,1,1, static / static / static: 2.611 ms, CV 8.4%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=15; Ti,Tj,Tk=15,1,1; static / static / static; B row | 2.8102 | 30.8% | 6.695 |
| parallel_i | GP=14; Ti,Tj,Tk=14,1,1; static / static / static; B row | 2.6109 | 8.4% | 7.206 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Schedule pe produsul mic

HP-Laptop: Forme n×m×r: 80×120×100. Variante: collapse_ij, collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction. GP: 4. Schedule i/j/k: dynamic:1 / dynamic:1 / dynamic:1; dynamic:8 / dynamic:8 / dynamic:8; guided:1 / guided:1 / guided:1; guided:8 / guided:8 / guided:8; static / static / static; static:1 / static:1 / static:1; static:8 / static:8 / static:8. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 80×120×100. Variante: collapse_ij, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction. GP: 4. Schedule i/j/k: dynamic:1 / dynamic:1 / dynamic:1; dynamic:8 / dynamic:8 / dynamic:8; guided:1 / guided:1 / guided:1; guided:8 / guided:8 / guided:8; static / static / static; static:1 / static:1 / static:1; static:8 / static:8 / static:8. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Schedule pe produsul mic](../../figures/study-completed/HP-Laptop/schedules.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este collapse_ij, GP=4, Ti,Tj,Tk=4,1,1, guided:8 / guided:8 / guided:8: 0.4093 ms, CV 13.7%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; guided:8 / guided:8 / guided:8; B row | 0.40925 | 13.7% | 1.855 |
| collapse_ijk_atomic | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B row | 4.103 | 21.6% | 0.185 |
| collapse_ijk_critical | GP=4; Ti,Tj,Tk=4,1,1; guided:1 / guided:1 / guided:1; B row | 109.31 | 27.5% | 0.007 |
| collapse_ijk_reduction | GP=4; Ti,Tj,Tk=4,1,1; guided:1 / guided:1 / guided:1; B row | 1.0217 | 11.3% | 0.743 |
| collapse_jk_reduction | GP=4; Ti,Tj,Tk=1,4,1; static / static / static; B row | 2.1832 | 16.7% | 0.348 |
| hybrid_i_jk_reduction | GP=4; Ti,Tj,Tk=2,2,1; guided:1 / guided:1 / guided:1; B row | 3.3633 | 15.7% | 0.226 |
| hybrid_ij_k_reduction | GP=4; Ti,Tj,Tk=2,1,2; dynamic:8 / dynamic:8 / dynamic:8; B row | 243.72 | 12.1% | 0.003 |
| nested_ij | GP=4; Ti,Tj,Tk=2,2,1; dynamic:1 / dynamic:1 / dynamic:1; B row | 2.5546 | 10.5% | 0.297 |
| nested_ijk_atomic | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B row | 13.437 | 11.7% | 0.057 |
| nested_ijk_critical | GP=4; Ti,Tj,Tk=2,2,1; guided:8 / guided:8 / guided:8; B row | 100.67 | 11.5% | 0.008 |
| nested_ijk_reduction | GP=4; Ti,Tj,Tk=2,2,1; dynamic:8 / dynamic:8 / dynamic:8; B row | 9.4884 | 13.8% | 0.080 |
| nested_ik_reduction | GP=4; Ti,Tj,Tk=2,1,2; guided:1 / guided:1 / guided:1; B row | 251.38 | 11.1% | 0.003 |
| nested_jk_reduction | GP=4; Ti,Tj,Tk=1,2,2; static / static / static; B row | 250.43 | 12.4% | 0.003 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; guided:1 / guided:1 / guided:1; B row | 0.4225 | 10.9% | 1.797 |
| parallel_j | GP=4; Ti,Tj,Tk=1,4,1; guided:1 / guided:1 / guided:1; B row | 1.1885 | 14.1% | 0.639 |
| parallel_k_reduction | GP=4; Ti,Tj,Tk=1,1,4; guided:8 / guided:8 / guided:8; B row | 135.93 | 16.9% | 0.006 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este collapse_ij, GP=4, Ti,Tj,Tk=4,1,1, guided:8 / guided:8 / guided:8: 0.2428 ms, CV 6.8%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; guided:8 / guided:8 / guided:8; B row | 0.24283 | 6.8% | 3.107 |
| collapse_ijk_reduction | GP=4; Ti,Tj,Tk=4,1,1; guided:1 / guided:1 / guided:1; B row | 0.5959 | 7.9% | 1.266 |
| collapse_jk_reduction | GP=4; Ti,Tj,Tk=1,4,1; static / static / static; B row | 1.3486 | 8.1% | 0.560 |
| hybrid_i_jk_reduction | GP=4; Ti,Tj,Tk=2,2,1; guided:8 / guided:8 / guided:8; B row | 1.6968 | 9.7% | 0.445 |
| hybrid_ij_k_reduction | GP=4; Ti,Tj,Tk=2,1,2; dynamic:1 / dynamic:1 / dynamic:1; B row | 113.92 | 10.1% | 0.007 |
| nested_ij | GP=4; Ti,Tj,Tk=2,2,1; guided:1 / guided:1 / guided:1; B row | 1.353 | 7.4% | 0.558 |
| nested_ijk_reduction | GP=4; Ti,Tj,Tk=2,2,1; guided:1 / guided:1 / guided:1; B row | 3.1051 | 8.4% | 0.243 |
| nested_ik_reduction | GP=4; Ti,Tj,Tk=2,1,2; dynamic:1 / dynamic:1 / dynamic:1; B row | 100.24 | 4.3% | 0.008 |
| nested_jk_reduction | GP=4; Ti,Tj,Tk=1,2,2; dynamic:1 / dynamic:1 / dynamic:1; B row | 110.76 | 11.9% | 0.007 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; dynamic:1 / dynamic:1 / dynamic:1; B row | 0.25129 | 15.6% | 3.003 |
| parallel_j | GP=4; Ti,Tj,Tk=1,4,1; guided:8 / guided:8 / guided:8; B row | 0.84612 | 4.9% | 0.892 |
| parallel_k_reduction | GP=4; Ti,Tj,Tk=1,1,4; static / static / static; B row | 59.459 | 6.7% | 0.013 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Schedule pe produsul mare

HP-Laptop: Forme n×m×r: 240×360×280. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: dynamic:1 / dynamic:1 / dynamic:1; dynamic:8 / dynamic:8 / dynamic:8; guided:1 / guided:1 / guided:1; guided:8 / guided:8 / guided:8; static / static / static; static:1 / static:1 / static:1; static:8 / static:8 / static:8. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 240×360×280. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: dynamic:1 / dynamic:1 / dynamic:1; dynamic:8 / dynamic:8 / dynamic:8; guided:1 / guided:1 / guided:1; guided:8 / guided:8 / guided:8; static / static / static; static:1 / static:1 / static:1; static:8 / static:8 / static:8. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Schedule pe produsul mare](../../figures/study-completed/HP-Laptop/measured_schedules_large.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este parallel_i, GP=4, Ti,Tj,Tk=4,1,1, dynamic:1 / dynamic:1 / dynamic:1: 10.67 ms, CV 15.5%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; guided:1 / guided:1 / guided:1; B row | 11.099 | 13.8% | 1.901 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; dynamic:1 / dynamic:1 / dynamic:1; B row | 10.669 | 15.5% | 1.977 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este collapse_ij, GP=4, Ti,Tj,Tk=4,1,1, guided:8 / guided:8 / guided:8: 4.623 ms, CV 6.3%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; guided:8 / guided:8 / guided:8; B row | 4.6233 | 6.3% | 4.073 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; guided:1 / guided:1 / guided:1; B row | 4.8019 | 7.5% | 3.921 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Efectul stocării matricei B asupra timpului de calcul

HP-Laptop: Forme n×m×r: 80×120×100. Variante: collapse_ij, collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row, transposed. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 80×120×100. Variante: collapse_ij, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row, transposed. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală pentru timp, aceleași gradații și aceeași ordine a variantelor. Barele mai joase indică timpi mai mici. Spațiile fără bare indică lipsa măsurătorilor.

![Efectul stocării matricei B asupra timpului de calcul](../../figures/study-completed/HP-Laptop/measured_layout.png)

### Constatări pentru HP-Laptop

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 0.37595 | 26.4% | 1.758 |
| collapse_ijk_atomic | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 4.7799 | 17.0% | 0.138 |
| collapse_ijk_critical | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B row | 131.08 | 14.4% | 0.006 |
| collapse_ijk_reduction | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B row | 1.282 | 21.2% | 0.592 |
| collapse_jk_reduction | GP=4; Ti,Tj,Tk=1,4,1; static / static / static; B transposed | 2.2046 | 12.0% | 0.300 |
| hybrid_i_jk_reduction | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B row | 3.3319 | 17.5% | 0.228 |
| hybrid_ij_k_reduction | GP=4; Ti,Tj,Tk=2,1,2; static / static / static; B row | 276.35 | 13.5% | 0.003 |
| nested_ij | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B transposed | 3.2361 | 10.1% | 0.204 |
| nested_ijk_atomic | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B transposed | 12.738 | 13.0% | 0.052 |
| nested_ijk_critical | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B transposed | 108.47 | 12.3% | 0.006 |
| nested_ijk_reduction | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B transposed | 10.382 | 11.6% | 0.064 |
| nested_ik_reduction | GP=4; Ti,Tj,Tk=2,1,2; static / static / static; B row | 252.76 | 11.5% | 0.003 |
| nested_jk_reduction | GP=4; Ti,Tj,Tk=1,2,2; static / static / static; B transposed | 277.27 | 15.9% | 0.002 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 0.41151 | 21.9% | 1.606 |
| parallel_j | GP=4; Ti,Tj,Tk=1,4,1; static / static / static; B row | 1.4731 | 13.4% | 0.515 |
| parallel_k_reduction | GP=4; Ti,Tj,Tk=1,1,4; static / static / static; B row | 146.26 | 16.2% | 0.005 |

collapse_ij: Trow / Ttransposed = 1.310. Pregătirea transpunerii nu intră în timp.

collapse_ijk_atomic: Trow / Ttransposed = 1.000. Pregătirea transpunerii nu intră în timp.

collapse_ijk_critical: Trow / Ttransposed = 0.981. Pregătirea transpunerii nu intră în timp.

collapse_ijk_reduction: Trow / Ttransposed = 0.752. Pregătirea transpunerii nu intră în timp.

collapse_jk_reduction: Trow / Ttransposed = 1.157. Pregătirea transpunerii nu intră în timp.

hybrid_i_jk_reduction: Trow / Ttransposed = 0.875. Pregătirea transpunerii nu intră în timp.

hybrid_ij_k_reduction: Trow / Ttransposed = 0.961. Pregătirea transpunerii nu intră în timp.

nested_ij: Trow / Ttransposed = 1.070. Pregătirea transpunerii nu intră în timp.

nested_ijk_atomic: Trow / Ttransposed = 1.274. Pregătirea transpunerii nu intră în timp.

nested_ijk_critical: Trow / Ttransposed = 1.107. Pregătirea transpunerii nu intră în timp.

nested_ijk_reduction: Trow / Ttransposed = 1.075. Pregătirea transpunerii nu intră în timp.

nested_ik_reduction: Trow / Ttransposed = 0.988. Pregătirea transpunerii nu intră în timp.

nested_jk_reduction: Trow / Ttransposed = 1.065. Pregătirea transpunerii nu intră în timp.

parallel_i: Trow / Ttransposed = 1.305. Pregătirea transpunerii nu intră în timp.

parallel_j: Trow / Ttransposed = 0.645. Pregătirea transpunerii nu intră în timp.

parallel_k_reduction: Trow / Ttransposed = 0.987. Pregătirea transpunerii nu intră în timp.

seq: Trow / Ttransposed = 1.149. Pregătirea transpunerii nu intră în timp.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 0.25559 | 11.9% | 2.647 |
| collapse_ijk_reduction | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B row | 0.62876 | 5.5% | 1.316 |
| collapse_jk_reduction | GP=4; Ti,Tj,Tk=1,4,1; static / static / static; B row | 1.3692 | 4.2% | 0.604 |
| hybrid_i_jk_reduction | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B row | 1.9247 | 6.7% | 0.430 |
| hybrid_ij_k_reduction | GP=4; Ti,Tj,Tk=2,1,2; static / static / static; B row | 123.29 | 8.4% | 0.007 |
| nested_ij | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B transposed | 1.7155 | 6.4% | 0.394 |
| nested_ijk_reduction | GP=4; Ti,Tj,Tk=2,2,1; static / static / static; B transposed | 3.5225 | 7.0% | 0.192 |
| nested_ik_reduction | GP=4; Ti,Tj,Tk=2,1,2; static / static / static; B transposed | 121.6 | 10.5% | 0.006 |
| nested_jk_reduction | GP=4; Ti,Tj,Tk=1,2,2; static / static / static; B row | 119.73 | 4.8% | 0.007 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 0.27468 | 19.4% | 2.463 |
| parallel_j | GP=4; Ti,Tj,Tk=1,4,1; static / static / static; B transposed | 0.89105 | 7.6% | 0.759 |
| parallel_k_reduction | GP=4; Ti,Tj,Tk=1,1,4; static / static / static; B row | 58.749 | 4.8% | 0.014 |

collapse_ij: Trow / Ttransposed = 1.305. Pregătirea transpunerii nu intră în timp.

collapse_ijk_reduction: Trow / Ttransposed = 0.930. Pregătirea transpunerii nu intră în timp.

collapse_jk_reduction: Trow / Ttransposed = 0.961. Pregătirea transpunerii nu intră în timp.

hybrid_i_jk_reduction: Trow / Ttransposed = 0.978. Pregătirea transpunerii nu intră în timp.

hybrid_ij_k_reduction: Trow / Ttransposed = 0.972. Pregătirea transpunerii nu intră în timp.

nested_ij: Trow / Ttransposed = 1.035. Pregătirea transpunerii nu intră în timp.

nested_ijk_reduction: Trow / Ttransposed = 1.055. Pregătirea transpunerii nu intră în timp.

nested_ik_reduction: Trow / Ttransposed = 1.023. Pregătirea transpunerii nu intră în timp.

nested_jk_reduction: Trow / Ttransposed = 0.941. Pregătirea transpunerii nu intră în timp.

parallel_i: Trow / Ttransposed = 1.193. Pregătirea transpunerii nu intră în timp.

parallel_j: Trow / Ttransposed = 1.015. Pregătirea transpunerii nu intră în timp.

parallel_k_reduction: Trow / Ttransposed = 0.955. Pregătirea transpunerii nu intră în timp.

seq: Trow / Ttransposed = 1.223. Pregătirea transpunerii nu intră în timp.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Layout B pe produsul mare

HP-Laptop: Forme n×m×r: 800×1200×900. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row, transposed. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 800×1200×900. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row, transposed. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Layout B pe produsul mare](../../figures/study-completed/HP-Laptop/layout.png)

### Constatări pentru HP-Laptop

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 326.43 | 4.8% | 1.915 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 304.96 | 8.2% | 2.050 |

collapse_ij: Trow / Ttransposed = 5.179. Pregătirea transpunerii nu intră în timp.

parallel_i: Trow / Ttransposed = 5.659. Pregătirea transpunerii nu intră în timp.

seq: Trow / Ttransposed = 2.720. Pregătirea transpunerii nu intră în timp.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ij | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 105.56 | 0.3% | 3.896 |
| parallel_i | GP=4; Ti,Tj,Tk=4,1,1; static / static / static; B transposed | 103.01 | 1.2% | 3.992 |

collapse_ij: Trow / Ttransposed = 1.944. Pregătirea transpunerii nu intră în timp.

parallel_i: Trow / Ttransposed = 2.005. Pregătirea transpunerii nu intră în timp.

seq: Trow / Ttransposed = 2.110. Pregătirea transpunerii nu intră în timp.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Valori de intrare pe 100×100×100

HP-Laptop: Forme n×m×r: 100×100×100. Variante: collapse_ij, collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: max, random, zeros. Seed-uri per grup: 1, 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 100×100×100. Variante: collapse_ij, collapse_ijk_reduction, collapse_jk_reduction, hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction, parallel_i, parallel_j, parallel_k_reduction, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: max, random, zeros. Seed-uri per grup: 1, 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Valori de intrare pe 100×100×100](../../figures/study-completed/HP-Laptop/inputs.png)

### Constatări pentru HP-Laptop

collapse_ij: zeros are media minimă, 0.5557 ms; max are media maximă, 0.5786 ms. Diferența este 0.15 ori dispersia combinată a repetărilor. CV la minim/maxim: 18.3% / 20.9%.

collapse_ijk_atomic: random are media minimă, 4.361 ms; zeros are media maximă, 5.624 ms. Diferența este 1.08 ori dispersia combinată a repetărilor. CV la minim/maxim: 22.0% / 11.7%.

collapse_ijk_critical: max are media minimă, 93.75 ms; random are media maximă, 135.4 ms. Diferența este 1.34 ori dispersia combinată a repetărilor. CV la minim/maxim: 10.3% / 21.8%.

collapse_ijk_reduction: max are media minimă, 1.099 ms; zeros are media maximă, 1.377 ms. Diferența este 0.73 ori dispersia combinată a repetărilor. CV la minim/maxim: 10.3% / 26.3%.

collapse_jk_reduction: max are media minimă, 2.314 ms; zeros are media maximă, 2.89 ms. Diferența este 1.77 ori dispersia combinată a repetărilor. CV la minim/maxim: 4.6% / 10.6%.

hybrid_i_jk_reduction: random are media minimă, 4.199 ms; max are media maximă, 5.396 ms. Diferența este 0.84 ori dispersia combinată a repetărilor. CV la minim/maxim: 19.1% / 21.9%.

hybrid_ij_k_reduction: max are media minimă, 277.5 ms; zeros are media maximă, 367.2 ms. Diferența este 2.27 ori dispersia combinată a repetărilor. CV la minim/maxim: 8.9% / 8.4%.

nested_ij: random are media minimă, 3.566 ms; zeros are media maximă, 6.699 ms. Diferența este 3.19 ori dispersia combinată a repetărilor. CV la minim/maxim: 14.0% / 12.7%.

nested_ijk_atomic: max are media minimă, 15.1 ms; random are media maximă, 37.68 ms. Diferența este 0.73 ori dispersia combinată a repetărilor. CV la minim/maxim: 7.0% / 82.6%.

nested_ijk_critical: zeros are media minimă, 116.6 ms; random are media maximă, 122.2 ms. Diferența este 0.21 ori dispersia combinată a repetărilor. CV la minim/maxim: 7.6% / 20.6%.

nested_ijk_reduction: max are media minimă, 10.86 ms; random are media maximă, 14.19 ms. Diferența este 3.33 ori dispersia combinată a repetărilor. CV la minim/maxim: 4.4% / 6.2%.

nested_ik_reduction: zeros are media minimă, 265.5 ms; max are media maximă, 335.9 ms. Diferența este 5.00 ori dispersia combinată a repetărilor. CV la minim/maxim: 4.9% / 1.6%.

nested_jk_reduction: zeros are media minimă, 267.2 ms; random are media maximă, 323.9 ms. Diferența este 1.12 ori dispersia combinată a repetărilor. CV la minim/maxim: 1.8% / 15.6%.

parallel_i: max are media minimă, 0.5378 ms; random are media maximă, 0.6816 ms. Diferența este 0.44 ori dispersia combinată a repetărilor. CV la minim/maxim: 18.5% / 46.1%.

parallel_j: random are media minimă, 2.098 ms; zeros are media maximă, 2.172 ms. Diferența este 0.16 ori dispersia combinată a repetărilor. CV la minim/maxim: 21.4% / 1.6%.

parallel_k_reduction: random are media minimă, 195.3 ms; max are media maximă, 254.6 ms. Diferența este 1.10 ori dispersia combinată a repetărilor. CV la minim/maxim: 5.9% / 20.7%.

seq: max are media minimă, 0.6543 ms; random are media maximă, 0.8393 ms. Diferența este 1.17 ori dispersia combinată a repetărilor. CV la minim/maxim: 0.7% / 18.9%.

Dispersia combinată este rădăcina sumei varianțelor, nu un interval de încredere. Diferențele nu dovedesc un efect cauzal al valorilor de intrare.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

collapse_ij: random are media minimă, 0.3322 ms; zeros are media maximă, 0.3533 ms. Diferența este 0.42 ori dispersia combinată a repetărilor. CV la minim/maxim: 6.8% / 12.7%.

collapse_ijk_reduction: random are media minimă, 0.617 ms; zeros are media maximă, 0.6433 ms. Diferența este 0.45 ori dispersia combinată a repetărilor. CV la minim/maxim: 8.8% / 3.0%.

collapse_jk_reduction: random are media minimă, 1.516 ms; zeros are media maximă, 1.604 ms. Diferența este 1.06 ori dispersia combinată a repetărilor. CV la minim/maxim: 4.9% / 2.3%.

hybrid_i_jk_reduction: zeros are media minimă, 2.191 ms; max are media maximă, 2.537 ms. Diferența este 1.52 ori dispersia combinată a repetărilor. CV la minim/maxim: 8.5% / 5.1%.

hybrid_ij_k_reduction: random are media minimă, 147.6 ms; max are media maximă, 166.6 ms. Diferența este 1.63 ori dispersia combinată a repetărilor. CV la minim/maxim: 7.1% / 3.1%.

nested_ij: zeros are media minimă, 1.97 ms; random are media maximă, 2.105 ms. Diferența este 0.49 ori dispersia combinată a repetărilor. CV la minim/maxim: 4.0% / 12.5%.

nested_ijk_reduction: zeros are media minimă, 4.224 ms; random are media maximă, 4.387 ms. Diferența este 0.34 ori dispersia combinată a repetărilor. CV la minim/maxim: 5.8% / 9.6%.

nested_ik_reduction: zeros are media minimă, 143.6 ms; max are media maximă, 148.8 ms. Diferența este 1.19 ori dispersia combinată a repetărilor. CV la minim/maxim: 1.5% / 2.6%.

nested_jk_reduction: zeros are media minimă, 149 ms; random are media maximă, 153.9 ms. Diferența este 0.32 ori dispersia combinată a repetărilor. CV la minim/maxim: 5.6% / 8.7%.

parallel_i: max are media minimă, 0.3136 ms; random are media maximă, 0.3378 ms. Diferența este 0.73 ori dispersia combinată a repetărilor. CV la minim/maxim: 4.6% / 8.8%.

parallel_j: max are media minimă, 1.119 ms; zeros are media maximă, 1.223 ms. Diferența este 1.92 ori dispersia combinată a repetărilor. CV la minim/maxim: 3.6% / 2.9%.

parallel_k_reduction: zeros are media minimă, 68.24 ms; random are media maximă, 77.65 ms. Diferența este 1.50 ori dispersia combinată a repetărilor. CV la minim/maxim: 4.3% / 7.1%.

seq: max are media minimă, 0.7304 ms; zeros are media maximă, 0.7752 ms. Diferența este 0.38 ori dispersia combinată a repetărilor. CV la minim/maxim: 12.8% / 9.5%.

Dispersia combinată este rădăcina sumei varianțelor, nu un interval de încredere. Diferențele nu dovedesc un efect cauzal al valorilor de intrare.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Valori de intrare pe 240×360×280

HP-Laptop: Forme n×m×r: 240×360×280. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: max, random, zeros. Seed-uri per grup: 1, 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 240×360×280. Variante: collapse_ij, parallel_i, seq. GP: 1, 4. Schedule i/j/k: static / static / static. B: row. Intrări: max, random, zeros. Seed-uri per grup: 1, 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Valori de intrare pe 240×360×280](../../figures/study-completed/HP-Laptop/measured_input_values.png)

### Constatări pentru HP-Laptop

collapse_ij: random are media minimă, 10.72 ms; zeros are media maximă, 15.89 ms. Diferența este 1.44 ori dispersia combinată a repetărilor. CV la minim/maxim: 15.4% / 20.0%.

parallel_i: zeros are media minimă, 9.454 ms; max are media maximă, 12.14 ms. Diferența este 1.66 ori dispersia combinată a repetărilor. CV la minim/maxim: 9.1% / 11.3%.

seq: random are media minimă, 19.35 ms; max are media maximă, 22.36 ms. Diferența este 1.12 ori dispersia combinată a repetărilor. CV la minim/maxim: 13.0% / 4.3%.

Dispersia combinată este rădăcina sumei varianțelor, nu un interval de încredere. Diferențele nu dovedesc un efect cauzal al valorilor de intrare.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

collapse_ij: random are media minimă, 5.329 ms; max are media maximă, 6.37 ms. Diferența este 1.13 ori dispersia combinată a repetărilor. CV la minim/maxim: 16.1% / 5.4%.

parallel_i: random are media minimă, 5.264 ms; zeros are media maximă, 6.02 ms. Diferența este 0.90 ori dispersia combinată a repetărilor. CV la minim/maxim: 15.2% / 4.6%.

seq: random are media minimă, 18.61 ms; max are media maximă, 18.94 ms. Diferența este 0.52 ori dispersia combinată a repetărilor. CV la minim/maxim: 2.4% / 2.4%.

Dispersia combinată este rădăcina sumei varianțelor, nu un interval de încredere. Diferențele nu dovedesc un efect cauzal al valorilor de intrare.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Repartizarea thread-urilor la GP=8, 20×1200×40, politici uniforme

HP-Laptop: Forme n×m×r: 20×1200×40. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×1200×40. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Repartizarea thread-urilor la GP=8, 20×1200×40, politici uniforme](../../figures/study-completed/HP-Laptop/allocation_20x1200x40_uniform.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, static / static / static: 0.8204 ms, CV 20.5%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 1.2582 | 31.6% | 0.811 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 1.4897 | 4.4% | 0.685 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 0.82041 | 20.5% | 1.244 |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 5.3188 | 17.6% | 0.192 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 71.673 | 20.7% | 0.014 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 1.7511 | 18.6% | 0.583 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 1.6935 | 29.1% | 0.602 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; guided:8 / guided:8 / guided:8; B row | 2.4939 | 23.8% | 0.409 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este hybrid_ij_k_reduction, GP=8, Ti,Tj,Tk=8,1,1, guided:8 / guided:8 / guided:8: 0.3611 ms, CV 19.1%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 0.4524 | 9.2% | 1.587 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 0.36109 | 19.1% | 1.988 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 0.4756 | 15.4% | 1.510 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 0.56823 | 9.2% | 1.263 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 0.51845 | 21.1% | 1.385 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; static / static / static; B row | 0.71373 | 19.6% | 1.006 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Repartizarea thread-urilor la GP=8, 20×1200×40, politici mixte, grupa 1

HP-Laptop: Forme n×m×r: 20×1200×40. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:1 / guided:2 / static:2; static:8 / dynamic:8 / guided:8. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×1200×40. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:1 / guided:2 / static:2; static:8 / dynamic:8 / guided:8. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Repartizarea thread-urilor la GP=8, 20×1200×40, politici mixte, grupa 1](../../figures/study-completed/HP-Laptop/allocation_20x1200x40_mixed_a.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, dynamic:1 / guided:2 / static:2: 0.7027 ms, CV 10.2%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 1.1649 | 36.3% | 0.876 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 1.4176 | 21.0% | 0.720 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 0.70267 | 10.2% | 1.452 |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 5.4242 | 13.2% | 0.188 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; static:8 / dynamic:8 / guided:8; B row | 75.776 | 17.5% | 0.013 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 1.4126 | 10.1% | 0.722 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 1.3817 | 6.7% | 0.738 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; dynamic:1 / guided:2 / static:2; B row | 2.4369 | 10.5% | 0.419 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, dynamic:1 / guided:2 / static:2: 0.316 ms, CV 20.7%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 0.44912 | 10.7% | 1.599 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 0.3629 | 17.8% | 1.978 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 0.31597 | 20.7% | 2.272 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 0.38225 | 14.0% | 1.878 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 0.416 | 14.3% | 1.726 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; dynamic:1 / guided:2 / static:2; B row | 0.60874 | 19.1% | 1.179 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Repartizarea thread-urilor la GP=8, 20×1200×40, politici mixte, grupa 2

HP-Laptop: Forme n×m×r: 20×1200×40. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / guided:8 / static:8; guided:8 / static:8 / dynamic:8. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×1200×40. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / guided:8 / static:8; guided:8 / static:8 / dynamic:8. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Repartizarea thread-urilor la GP=8, 20×1200×40, politici mixte, grupa 2](../../figures/study-completed/HP-Laptop/allocation_20x1200x40_mixed_b.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, guided:8 / static:8 / dynamic:8: 0.7571 ms, CV 13.5%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 1.3786 | 21.0% | 0.740 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 1.4699 | 20.3% | 0.694 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / static:8 / dynamic:8; B row | 0.75713 | 13.5% | 1.347 |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / static:8 / dynamic:8; B row | 6.3968 | 18.3% | 0.159 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / static:8 / dynamic:8; B row | 66.047 | 21.1% | 0.015 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 1.6719 | 18.6% | 0.610 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 1.7361 | 18.5% | 0.588 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; dynamic:8 / guided:8 / static:8; B row | 2.7021 | 13.9% | 0.378 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este hybrid_ij_k_reduction, GP=8, Ti,Tj,Tk=8,1,1, dynamic:8 / guided:8 / static:8: 0.3416 ms, CV 17.2%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=4,2,1; dynamic:8 / guided:8 / static:8; B row | 0.84863 | 10.6% | 0.846 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 0.34158 | 17.2% | 2.102 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / static:8 / dynamic:8; B row | 0.57215 | 36.7% | 1.255 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 1.0764 | 21.9% | 0.667 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 0.89306 | 20.5% | 0.804 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; dynamic:8 / guided:8 / static:8; B row | 0.79215 | 17.6% | 0.906 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Repartizarea thread-urilor la GP=8, 100×2400×160, politici uniforme

HP-Laptop: Forme n×m×r: 100×2400×160. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 100×2400×160. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Repartizarea thread-urilor la GP=8, 100×2400×160, politici uniforme](../../figures/study-completed/HP-Laptop/allocation_100x2400x160_uniform.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, guided:8 / guided:8 / guided:8: 37.18 ms, CV 14.3%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 56.179 | 20.3% | 1.425 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 58.417 | 10.5% | 1.371 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 37.177 | 14.3% | 2.154 |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 145.55 | 14.5% | 0.550 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / dynamic:8 / dynamic:8; B row | 4532.4 | 11.8% | 0.018 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 57.82 | 10.8% | 1.385 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 55.997 | 15.2% | 1.430 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; guided:8 / guided:8 / guided:8; B row | 59.007 | 12.1% | 1.357 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, dynamic:8 / dynamic:8 / dynamic:8: 9.898 ms, CV 12.1%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 13.128 | 4.3% | 3.452 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 10.636 | 18.8% | 4.260 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / dynamic:8 / dynamic:8; B row | 9.8978 | 12.1% | 4.578 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 11.46 | 7.8% | 3.954 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 11.571 | 8.4% | 3.916 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; guided:8 / guided:8 / guided:8; B row | 13.546 | 8.2% | 3.345 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Repartizarea thread-urilor la GP=8, 100×2400×160, politici mixte, grupa 1

HP-Laptop: Forme n×m×r: 100×2400×160. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:1 / guided:2 / static:2; static:8 / dynamic:8 / guided:8. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 100×2400×160. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:1 / guided:2 / static:2; static:8 / dynamic:8 / guided:8. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Repartizarea thread-urilor la GP=8, 100×2400×160, politici mixte, grupa 1](../../figures/study-completed/HP-Laptop/allocation_100x2400x160_mixed_a.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, dynamic:1 / guided:2 / static:2: 38.82 ms, CV 14.8%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 57.38 | 11.0% | 1.395 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 49.196 | 2.6% | 1.628 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 38.82 | 14.8% | 2.063 |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 177.3 | 31.1% | 0.452 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; static:8 / dynamic:8 / guided:8; B row | 4117.1 | 14.7% | 0.019 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 48.475 | 11.9% | 1.652 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 57.841 | 9.4% | 1.384 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; dynamic:1 / guided:2 / static:2; B row | 62.772 | 18.6% | 1.276 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, dynamic:1 / guided:2 / static:2: 8.773 ms, CV 5.3%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 12.329 | 2.7% | 3.676 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; static:8 / dynamic:8 / guided:8; B row | 15.39 | 12.3% | 2.944 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 8.7733 | 5.3% | 5.165 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 9.1557 | 4.1% | 4.949 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:1 / guided:2 / static:2; B row | 9.3448 | 4.6% | 4.849 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; static:8 / dynamic:8 / guided:8; B row | 12.528 | 9.3% | 3.617 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Repartizarea thread-urilor la GP=8, 100×2400×160, politici mixte, grupa 2

HP-Laptop: Forme n×m×r: 100×2400×160. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / guided:8 / static:8; guided:8 / static:8 / dynamic:8. B: row. Intrări: random. Seed-uri per grup: 3, 5. Repetări per seed: 3, 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 100×2400×160. Variante: hybrid_i_jk_reduction, hybrid_ij_k_reduction, nested_ij, nested_ijk_reduction, nested_ik_reduction, nested_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / guided:8 / static:8; guided:8 / static:8 / dynamic:8. B: row. Intrări: random. Seed-uri per grup: 5. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Repartizarea thread-urilor la GP=8, 100×2400×160, politici mixte, grupa 2](../../figures/study-completed/HP-Laptop/allocation_100x2400x160_mixed_b.png)

### Constatări pentru HP-Laptop

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, guided:8 / static:8 / dynamic:8: 41.77 ms, CV 14.2%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 59.633 | 11.4% | 1.343 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 50.963 | 14.5% | 1.571 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / static:8 / dynamic:8; B row | 41.773 | 14.2% | 1.917 |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 162.11 | 11.9% | 0.494 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 4170 | 20.7% | 0.019 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 60.275 | 6.1% | 1.328 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 55.094 | 15.1% | 1.453 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; dynamic:8 / guided:8 / static:8; B row | 66.227 | 7.9% | 1.209 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

Minimul observat în acest panou este nested_ij, GP=8, Ti,Tj,Tk=8,1,1, dynamic:8 / guided:8 / static:8: 9.996 ms, CV 21.1%.

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| hybrid_i_jk_reduction | GP=8; Ti,Tj,Tk=4,2,1; dynamic:8 / guided:8 / static:8; B row | 15.212 | 5.4% | 2.979 |
| hybrid_ij_k_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 10.077 | 8.8% | 4.497 |
| nested_ij | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 9.996 | 21.1% | 4.533 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 11.613 | 15.5% | 3.902 |
| nested_ik_reduction | GP=8; Ti,Tj,Tk=8,1,1; dynamic:8 / guided:8 / static:8; B row | 10.092 | 11.4% | 4.490 |
| nested_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; dynamic:8 / guided:8 / static:8; B row | 13.63 | 6.0% | 3.325 |

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Sincronizare, parallel_k

HP-Laptop: Forme n×m×r: 20×80×30. Variante: parallel_k_atomic, parallel_k_critical, parallel_k_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×80×30. Variante: parallel_k_atomic, parallel_k_critical, parallel_k_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Sincronizare, parallel_k](../../figures/study-completed/HP-Laptop/synchronization_parallel_k.png)

### Constatări pentru HP-Laptop

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| parallel_k_atomic | GP=8; Ti,Tj,Tk=1,1,8; guided:8 / guided:8 / guided:8; B row | 34.905 | 11.3% | 0.001 |
| parallel_k_critical | GP=8; Ti,Tj,Tk=1,1,8; static / static / static; B row | 27.899 | 5.6% | 0.001 |
| parallel_k_reduction | GP=8; Ti,Tj,Tk=1,1,8; guided:8 / guided:8 / guided:8; B row | 31.934 | 7.0% | 0.001 |

În acest panou, minimul este parallel_k_critical, static / static / static. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| parallel_k_atomic | GP=8; Ti,Tj,Tk=1,1,8; dynamic:8 / dynamic:8 / dynamic:8; B row | 6.8 | 1.6% | 0.006 |
| parallel_k_critical | GP=8; Ti,Tj,Tk=1,1,8; dynamic:8 / dynamic:8 / dynamic:8; B row | 10.487 | 7.2% | 0.004 |
| parallel_k_reduction | GP=8; Ti,Tj,Tk=1,1,8; static / static / static; B row | 7.1189 | 0.5% | 0.006 |

În acest panou, minimul este parallel_k_atomic, dynamic:8 / dynamic:8 / dynamic:8. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Sincronizare, collapse_jk

HP-Laptop: Forme n×m×r: 20×80×30. Variante: collapse_jk_atomic, collapse_jk_critical, collapse_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×80×30. Variante: collapse_jk_atomic, collapse_jk_critical, collapse_jk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Sincronizare, collapse_jk](../../figures/study-completed/HP-Laptop/synchronization_collapse_jk.png)

### Constatări pentru HP-Laptop

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_jk_atomic | GP=8; Ti,Tj,Tk=1,8,1; static / static / static; B row | 1.7364 | 8.0% | 0.018 |
| collapse_jk_critical | GP=8; Ti,Tj,Tk=1,8,1; static / static / static; B row | 7.4772 | 4.3% | 0.004 |
| collapse_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; static / static / static; B row | 0.91093 | 3.4% | 0.034 |

În acest panou, minimul este collapse_jk_reduction, static / static / static. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_jk_atomic | GP=8; Ti,Tj,Tk=1,8,1; static / static / static; B row | 0.5167 | 20.9% | 0.078 |
| collapse_jk_critical | GP=8; Ti,Tj,Tk=1,8,1; static / static / static; B row | 3.9066 | 4.7% | 0.010 |
| collapse_jk_reduction | GP=8; Ti,Tj,Tk=1,8,1; static / static / static; B row | 0.26615 | 2.5% | 0.152 |

În acest panou, minimul este collapse_jk_reduction, static / static / static. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Sincronizare, collapse_ijk

HP-Laptop: Forme n×m×r: 20×80×30. Variante: collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×80×30. Variante: collapse_ijk_atomic, collapse_ijk_critical, collapse_ijk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Sincronizare, collapse_ijk](../../figures/study-completed/HP-Laptop/synchronization_collapse_ijk.png)

### Constatări pentru HP-Laptop

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 0.32097 | 9.8% | 0.097 |
| collapse_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 5.8454 | 16.4% | 0.005 |
| collapse_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 0.12234 | 7.1% | 0.256 |

În acest panou, minimul este collapse_ijk_reduction, guided:8 / guided:8 / guided:8. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| collapse_ijk_atomic | GP=8; Ti,Tj,Tk=8,1,1; guided:8 / guided:8 / guided:8; B row | 0.12183 | 24.6% | 0.332 |
| collapse_ijk_critical | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 3.213 | 4.1% | 0.013 |
| collapse_ijk_reduction | GP=8; Ti,Tj,Tk=8,1,1; static / static / static; B row | 0.12391 | 17.7% | 0.326 |

În acest panou, minimul este collapse_ijk_atomic, guided:8 / guided:8 / guided:8. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Sincronizare, nested_ijk

HP-Laptop: Forme n×m×r: 20×80×30. Variante: nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

victus: Forme n×m×r: 20×80×30. Variante: nested_ijk_atomic, nested_ijk_critical, nested_ijk_reduction. GP: 8. Schedule i/j/k: dynamic:8 / dynamic:8 / dynamic:8; guided:8 / guided:8 / guided:8; static / static / static. B: row. Intrări: random. Seed-uri per grup: 1. Repetări per seed: 5; o încălzire. Limită 300 s per invocare. Politicile și echipele buclelor secvențiale nu se aplică.

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Sincronizare, nested_ijk](../../figures/study-completed/HP-Laptop/synchronization_nested_ijk.png)

### Constatări pentru HP-Laptop

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=2,2,2; guided:8 / guided:8 / guided:8; B row | 15.03 | 6.2% | 0.002 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=2,2,2; guided:8 / guided:8 / guided:8; B row | 19.397 | 5.0% | 0.002 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=2,2,2; guided:8 / guided:8 / guided:8; B row | 18.703 | 2.7% | 0.002 |

În acest panou, minimul este nested_ijk_atomic, guided:8 / guided:8 / guided:8. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

### Constatări pentru victus

| Variantă | Configurație cu minim observat | Timp ms | CV | Tseq / Tpar |
| --- | --- | --- | --- | --- |
| nested_ijk_atomic | GP=8; Ti,Tj,Tk=2,2,2; guided:8 / guided:8 / guided:8; B row | 7.374 | 4.3% | 0.005 |
| nested_ijk_critical | GP=8; Ti,Tj,Tk=2,2,2; guided:8 / guided:8 / guided:8; B row | 7.835 | 4.8% | 0.005 |
| nested_ijk_reduction | GP=8; Ti,Tj,Tk=2,2,2; dynamic:8 / dynamic:8 / dynamic:8; B row | 7.8387 | 6.0% | 0.005 |

În acest panou, minimul este nested_ijk_atomic, guided:8 / guided:8 / guided:8. Metodele se compară numai pentru același aranjament și aceeași politică.

Minimele sunt descriptive și se referă numai la configurațiile din acest grafic. CV este deviația standard a repetărilor împărțită la medie.

## Date și reproducere

[Rezumat CSV](summary.csv). [Selecția surselor](report-data.json). Datele brute și metadatele rămân în directorul campaniei, fără modificări.

Regenerare din HW2:

```bash
uv run --with matplotlib --with numpy --with markdown-it-py python measured_report.py
```
