<!-- completed-study -->
# Înmulțirea matricilor cu OpenMP

Campania din `results`. Raportul folosește HP-Laptop, victus. 47,026 repetări verificate, 2,742 grupuri agregate. 0 erori și 0 timeout-uri.

Comparăm strategiile de paralelizare pe două calculatoare. Fiecare secțiune explică ce măsurăm, apoi arată rezultatele și concluzia pentru fiecare calculator.

<details>
<summary>Cum am măsurat și pe ce calculatoare</summary>

HP-Laptop: Intel(R) Core(TM) i7-7500U CPU @ 2.70GHz; 4 CPU logice disponibile; GCC 13.3, `-O3 -std=c11 -fopenmp`. Governor: powersave. Load 1 min la început/final: 1.27/3.84.

victus: 12th Gen Intel(R) Core(TM) i5-12500H; 16 CPU logice disponibile; GCC 13.3, `-O3 -std=c11 -fopenmp`. Governor: powersave. Load 1 min la început/final: 0.06/3.00.

Timpii măsoară apelul nucleului cu `omp_get_wtime()`, inclusiv costurile OpenMP. Generarea, alocarea matricilor, transpunerea B și verificarea sunt în afara timerului. Aritmetică `uint64_t` modulo 2⁶⁴. `OMP_WAIT_POLICY=PASSIVE`, `OMP_DYNAMIC=FALSE`, `OMP_PROC_BIND=FALSE`.

Media se calculează întâi pe repetările fiecărui seed, apoi pe seed-uri cu ponderi egale. Datele sunt reunite în câte un director pentru fiecare calculator. Numărul de repetări per configurație este păstrat în metadata.json: cinci pentru rulările inițiale, trei sau cinci pentru completările atomic/critical. Aceste completări folosesc seed-urile random 1001, 1002 și 1003. Celelalte rulări folosesc seed-urile 1001 la 1005, cu excepția campaniilor synchronization, layout_large și dimensions_large, care folosesc seed 1001. Zeros și max folosesc câte un seed. GP este produsul echipelor active; seq folosește un fir. Barele de eroare arată deviația standard a repetărilor, nu intervale de încredere.

Planul salvat, identificatorii tuturor configurațiilor și repetările verificate au fost validate înaintea agregării. Sistemul nu a fost izolat de celelalte aplicații. Diferențele mici și măsurătorile cu CV mare cer prudență.

</details>

## Ce variantă alegem pentru fiecare formă?

Căutăm varianta cea mai rapidă pentru fiecare formă a matricilor. Harta arată dacă aceeași strategie câștigă peste tot sau dacă alegerea depinde de problemă.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `10x10x10`, `20x40x1000`, `20x1000x40`, `20x1000x800`, `40x80x60`, `100x100x100`, `1000x20x40`, `1000x20x800`
- Variante: `collapse_ij`, `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `10x10x10`, `20x40x1000`, `20x1000x40`, `20x1000x800`, `40x80x60`, `100x100x100`, `1000x20x40`, `1000x20x800`
- Variante: `collapse_ij`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Ce variantă alegem pentru fiecare formă?](figures/study-completed/HP-Laptop/dimensions.png)

### Ce observăm pe HP-Laptop

`collapse_ij` are cel mai mic timp în 3 din cele 8 forme testate. Alegerea variantei trebuie verificată pentru forma concretă a problemei.

### Ce observăm pe victus

`collapse_ij` are cel mai mic timp în 4 din cele 8 forme testate. Alegerea variantei trebuie verificată pentru forma concretă a problemei.

## Când ajută paralelizarea?

Urmărim cât durează fiecare variantă pe probleme de forme și mărimi diferite. Astfel vedem unde paralelizarea reduce timpul și unde costul ei depășește câștigul.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `10x10x10`, `20x40x1000`, `20x1000x40`, `20x1000x800`, `40x80x60`, `100x100x100`, `1000x20x40`, `1000x20x800`
- Variante: `collapse_ij`, `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `10x10x10`, `20x40x1000`, `20x1000x40`, `20x1000x800`, `40x80x60`, `100x100x100`, `1000x20x40`, `1000x20x800`
- Variante: `collapse_ij`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Când ajută paralelizarea?](figures/study-completed/HP-Laptop/dimension_lines.png)

### Ce observăm pe HP-Laptop

`collapse_ij` are cel mai mic timp în 3 din cele 8 forme testate. Alegerea variantei trebuie verificată pentru forma concretă a problemei.

### Ce observăm pe victus

`collapse_ij` are cel mai mic timp în 4 din cele 8 forme testate. Alegerea variantei trebuie verificată pentru forma concretă a problemei.

## De la ce mărime merită paralelizarea?

Mărim treptat problema, păstrând proporțiile matricilor. Căutăm punctul de la care paralelizarea începe să merite.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `20x30x40`, `40x60x80`, `80x120x160`, `160x240x320`, `320x480x640`, `640x960x1280`, `800x1200x1600`
- Variante: `collapse_ij`, `nested_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `20x30x40`, `40x60x80`, `80x120x160`, `160x240x320`, `320x480x640`, `640x960x1280`, `800x1200x1600`
- Variante: `collapse_ij`, `nested_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![De la ce mărime merită paralelizarea?](figures/study-completed/HP-Laptop/size_sweep.png)

### Ce observăm pe HP-Laptop

Prima mărime testată la care paralelizarea câștigă este 80×120×160, cu `parallel_i`. Pragul poate fi diferit pentru alte forme sau alte calculatoare.

### Ce observăm pe victus

Prima mărime testată la care paralelizarea câștigă este 40×60×80, cu `collapse_ij`. Pragul poate fi diferit pentru alte forme sau alte calculatoare.

## Contează forma la același volum de calcul?

Păstrăm același număr de operații, dar schimbăm forma matricilor. Testul separă efectul formei de efectul volumului de calcul.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `80x1200x400`, `400x80x1200`, `1200x80x400`
- Variante: `collapse_ij`, `nested_ij`, `parallel_i`, `parallel_j`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `80x1200x400`, `400x80x1200`, `1200x80x400`
- Variante: `collapse_ij`, `nested_ij`, `parallel_i`, `parallel_j`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Contează forma la același volum de calcul?](figures/study-completed/HP-Laptop/measured_geometry.png)

### Ce observăm pe HP-Laptop

Forma matricilor contează chiar și la același număr de operații. Graficul arată cum se schimbă timpul fiecărei variante când mutăm lucrul între bucle.

### Ce observăm pe victus

Forma matricilor contează chiar și la același număr de operații. Graficul arată cum se schimbă timpul fiecărei variante când mutăm lucrul între bucle.

## Ce se întâmplă când o dimensiune este foarte mare?

Testăm forme cu o latură foarte lungă. Vrem să vedem ce buclă merită paralelizată când lucrul este distribuit inegal între dimensiuni.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `50x10000x80`, `10000x20x10000`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `1`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `50x10000x80`, `10000x20x10000`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `1`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Ce se întâmplă când o dimensiune este foarte mare?](figures/study-completed/HP-Laptop/measured_dimensions_large.png)

### Ce observăm pe HP-Laptop

`seq` are cel mai mic timp în 1 din cele 2 forme testate. Alegerea variantei trebuie verificată pentru forma concretă a problemei.

### Ce observăm pe victus

`collapse_ij` are cel mai mic timp în 2 din cele 2 forme testate. Alegerea variantei trebuie verificată pentru forma concretă a problemei.

## Câte fire merită folosite?

Variem numărul de fire pentru a vedea când scade timpul și când firele suplimentare adaugă mai mult cost decât ajutor.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `80x120x100`
- Variante: `collapse_ij`, `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`
- Buget de fire GP: `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `80x120x100`
- Variante: `collapse_ij`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`
- Buget de fire GP: `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`, `14`, `15`, `16`, `17`, `18`, `19`, `20`, `21`, `22`, `23`, `24`, `25`, `26`, `27`, `28`, `29`, `30`, `31`, `32`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Câte fire merită folosite?](figures/study-completed/HP-Laptop/threads.png)

### Ce observăm pe HP-Laptop

Cel mai mic timp observat este 0.448 ms, cu `collapse_ij` și un buget de 4 fire. Această configurație este de 1.68 ori mai rapidă decât varianta secvențială.

### Ce observăm pe victus

Cel mai mic timp observat este 0.183 ms, cu `collapse_ij` și un buget de 15 fire. Această configurație este de 4.21 ori mai rapidă decât varianta secvențială.

## Cât câștigăm pe o problemă mai mare?

Măsurăm câștigul față de execuția secvențială pe o problemă mai mare. Un raport peste 1 înseamnă că paralelizarea este mai rapidă.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `240x360x280`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `240x360x280`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `2`, `3`, `4`, `5`, `6`, `7`, `8`, `9`, `10`, `11`, `12`, `13`, `14`, `15`, `16`, `17`, `18`, `19`, `20`, `21`, `22`, `23`, `24`, `25`, `26`, `27`, `28`, `29`, `30`, `31`, `32`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Cât câștigăm pe o problemă mai mare?](figures/study-completed/HP-Laptop/speedup.png)

### Ce observăm pe HP-Laptop

Cel mai mic timp observat este 10.5 ms, cu `parallel_i` și un buget de 5 fire. Această configurație este de 2.03 ori mai rapidă decât varianta secvențială.

### Ce observăm pe victus

Cel mai mic timp observat este 2.61 ms, cu `parallel_i` și un buget de 14 fire. Această configurație este de 7.21 ori mai rapidă decât varianta secvențială.

## Cum împărțim lucrul pe o problemă mică?

Comparăm felul în care OpenMP împarte iterațiile între fire pe o problemă mică. Aici costul planificării poate conta mai mult decât calculul.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `80x120x100`
- Variante: `collapse_ij`, `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`
- Buget de fire GP: `4`
- Planificare i / j / k: `dynamic:1 / dynamic:1 / dynamic:1`, `dynamic:8 / dynamic:8 / dynamic:8`, `guided:1 / guided:1 / guided:1`, `guided:8 / guided:8 / guided:8`, `static / static / static`, `static:1 / static:1 / static:1`, `static:8 / static:8 / static:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `80x120x100`
- Variante: `collapse_ij`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`
- Buget de fire GP: `4`
- Planificare i / j / k: `dynamic:1 / dynamic:1 / dynamic:1`, `dynamic:8 / dynamic:8 / dynamic:8`, `guided:1 / guided:1 / guided:1`, `guided:8 / guided:8 / guided:8`, `static / static / static`, `static:1 / static:1 / static:1`, `static:8 / static:8 / static:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Cum împărțim lucrul pe o problemă mică?](figures/study-completed/HP-Laptop/schedules.png)

### Ce observăm pe HP-Laptop

Cel mai mic timp observat este 0.409 ms, cu `collapse_ij` folosind `guided:8 / guided:8 / guided:8`. Această configurație este de 1.86 ori mai rapidă decât varianta secvențială.

### Ce observăm pe victus

Cel mai mic timp observat este 0.243 ms, cu `collapse_ij` folosind `guided:8 / guided:8 / guided:8`. Această configurație este de 3.11 ori mai rapidă decât varianta secvențială.

## Cum împărțim lucrul pe o problemă mare?

Repetăm comparația politicilor de planificare cu mai mult calcul. Verificăm dacă alegerea bună pentru problema mică rămâne bună și aici.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `240x360x280`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `dynamic:1 / dynamic:1 / dynamic:1`, `dynamic:8 / dynamic:8 / dynamic:8`, `guided:1 / guided:1 / guided:1`, `guided:8 / guided:8 / guided:8`, `static / static / static`, `static:1 / static:1 / static:1`, `static:8 / static:8 / static:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `240x360x280`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `dynamic:1 / dynamic:1 / dynamic:1`, `dynamic:8 / dynamic:8 / dynamic:8`, `guided:1 / guided:1 / guided:1`, `guided:8 / guided:8 / guided:8`, `static / static / static`, `static:1 / static:1 / static:1`, `static:8 / static:8 / static:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Cum împărțim lucrul pe o problemă mare?](figures/study-completed/HP-Laptop/measured_schedules_large.png)

### Ce observăm pe HP-Laptop

Cel mai mic timp observat este 10.7 ms, cu `parallel_i` folosind `dynamic:1 / dynamic:1 / dynamic:1`. Această configurație este de 1.98 ori mai rapidă decât varianta secvențială.

### Ce observăm pe victus

Cel mai mic timp observat este 4.62 ms, cu `collapse_ij` folosind `guided:8 / guided:8 / guided:8`. Această configurație este de 4.07 ori mai rapidă decât varianta secvențială.

## Ajută transpunerea matricei B?

Comparăm calculul cu B stocat pe linii și cu B transpus. Testul măsoară efectul accesului la memorie, fără timpul necesar transpunerii.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `80x120x100`
- Variante: `collapse_ij`, `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`, `transposed`
- Valori de intrare: `random`
- Seed-uri per grup: `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `80x120x100`
- Variante: `collapse_ij`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`, `transposed`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală pentru timp, aceleași gradații și aceeași ordine a variantelor. Barele mai joase indică timpi mai mici. Spațiile fără bare indică lipsa măsurătorilor.

![Ajută transpunerea matricei B?](figures/study-completed/HP-Laptop/measured_layout.png)

### Ce observăm pe HP-Laptop

Cel mai mare raport între timpul cu B pe linii și timpul cu B transpus este 1.31, la `collapse_ij`. Comparația măsoară doar calculul. Costul transpunerii trebuie adăugat dacă B nu este deja transpus.

### Ce observăm pe victus

Cel mai mare raport între timpul cu B pe linii și timpul cu B transpus este 1.30, la `collapse_ij`. Comparația măsoară doar calculul. Costul transpunerii trebuie adăugat dacă B nu este deja transpus.

## Ajută transpunerea și pe o problemă mare?

Verificăm efectul stocării lui B pe o problemă mai mare, unde accesul la memorie poate avea un cost mai vizibil. Transpunerea nu intră în timpul afișat.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `800x1200x900`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`, `transposed`
- Valori de intrare: `random`
- Seed-uri per grup: `1`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `800x1200x900`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`, `transposed`
- Valori de intrare: `random`
- Seed-uri per grup: `1`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Ajută transpunerea și pe o problemă mare?](figures/study-completed/HP-Laptop/layout.png)

### Ce observăm pe HP-Laptop

Cel mai mare raport între timpul cu B pe linii și timpul cu B transpus este 5.66, la `parallel_i`. Comparația măsoară doar calculul. Costul transpunerii trebuie adăugat dacă B nu este deja transpus.

### Ce observăm pe victus

Cel mai mare raport între timpul cu B pe linii și timpul cu B transpus este 2.11, la `seq`. Comparația măsoară doar calculul. Costul transpunerii trebuie adăugat dacă B nu este deja transpus.

## Contează valorile din matrici?

Schimbăm valorile de intrare și păstrăm aceeași problemă. Verificăm dacă timpii diferă între zerouri, valori maxime și valori aleatoare.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `100x100x100`
- Variante: `collapse_ij`, `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `max`, `random`, `zeros`
- Seed-uri per grup: `1`, `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `100x100x100`
- Variante: `collapse_ij`, `collapse_ijk_reduction`, `collapse_jk_reduction`, `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`, `parallel_i`, `parallel_j`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `max`, `random`, `zeros`
- Seed-uri per grup: `1`, `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Contează valorile din matrici?](figures/study-completed/HP-Laptop/inputs.png)

### Ce observăm pe HP-Laptop

Comparația arată timpii pentru zerouri, valori maxime și valori aleatoare. Diferențele dintre medii nu dovedesc singure că valorile schimbă performanța, mai ales când barele de eroare sunt mari.

### Ce observăm pe victus

Comparația arată timpii pentru zerouri, valori maxime și valori aleatoare. Diferențele dintre medii nu dovedesc singure că valorile schimbă performanța, mai ales când barele de eroare sunt mari.

## Contează valorile și pe o problemă mai mare?

Repetăm testul valorilor de intrare pe o problemă mai mare. Comparăm diferențele de timp cu variația dintre repetări.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `240x360x280`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `max`, `random`, `zeros`
- Seed-uri per grup: `1`, `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `240x360x280`
- Variante: `collapse_ij`, `parallel_i`, `seq`
- Buget de fire GP: `1`, `4`
- Planificare i / j / k: `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `max`, `random`, `zeros`
- Seed-uri per grup: `1`, `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Contează valorile și pe o problemă mai mare?](figures/study-completed/HP-Laptop/measured_input_values.png)

### Ce observăm pe HP-Laptop

Comparația arată timpii pentru zerouri, valori maxime și valori aleatoare. Diferențele dintre medii nu dovedesc singure că valorile schimbă performanța, mai ales când barele de eroare sunt mari.

### Ce observăm pe victus

Comparația arată timpii pentru zerouri, valori maxime și valori aleatoare. Diferențele dintre medii nu dovedesc singure că valorile schimbă performanța, mai ales când barele de eroare sunt mari.

## Cum împărțim cele opt fire? 20×1200×40, toate politicile

Fiecare variantă grupează trei distribuții ale firelor i, j, k. Fiecare distribuție are șapte bare, câte una pentru fiecare combinație de politici din legendă. Comparăm timpii folosind aceeași scară pe ambele calculatoare.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `20x1200x40`
- Variante: `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`
- Buget de fire GP: `8`
- Planificare i / j / k: `dynamic:1 / guided:2 / static:2`, `dynamic:8 / dynamic:8 / dynamic:8`, `dynamic:8 / guided:8 / static:8`, `guided:8 / guided:8 / guided:8`, `guided:8 / static:8 / dynamic:8`, `static / static / static`, `static:8 / dynamic:8 / guided:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `20x1200x40`
- Variante: `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`
- Buget de fire GP: `8`
- Planificare i / j / k: `dynamic:1 / guided:2 / static:2`, `dynamic:8 / dynamic:8 / dynamic:8`, `dynamic:8 / guided:8 / static:8`, `guided:8 / guided:8 / guided:8`, `guided:8 / static:8 / dynamic:8`, `static / static / static`, `static:8 / dynamic:8 / guided:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Cum împărțim cele opt fire? 20×1200×40, toate politicile](figures/study-completed/HP-Laptop/allocation_20x1200x40_combined.png)

### Ce observăm pe HP-Laptop

Cel mai mic timp observat este 0.703 ms, cu `nested_ij` și un buget de 8 fire. Această configurație este de 1.45 ori mai rapidă decât varianta secvențială.

### Ce observăm pe victus

Cel mai mic timp observat este 0.316 ms, cu `nested_ij` și un buget de 8 fire. Această configurație este de 2.27 ori mai rapidă decât varianta secvențială.

## Cum împărțim cele opt fire? 100×2400×160, toate politicile

Fiecare variantă grupează trei distribuții ale firelor i, j, k. Fiecare distribuție are șapte bare, câte una pentru fiecare combinație de politici din legendă. Comparăm timpii folosind aceeași scară pe ambele calculatoare.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `100x2400x160`
- Variante: `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`
- Buget de fire GP: `8`
- Planificare i / j / k: `dynamic:1 / guided:2 / static:2`, `dynamic:8 / dynamic:8 / dynamic:8`, `dynamic:8 / guided:8 / static:8`, `guided:8 / guided:8 / guided:8`, `guided:8 / static:8 / dynamic:8`, `static / static / static`, `static:8 / dynamic:8 / guided:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `3`, `5`
- Repetări per seed: `3`, `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `100x2400x160`
- Variante: `hybrid_i_jk_reduction`, `hybrid_ij_k_reduction`, `nested_ij`, `nested_ijk_reduction`, `nested_ik_reduction`, `nested_jk_reduction`
- Buget de fire GP: `8`
- Planificare i / j / k: `dynamic:1 / guided:2 / static:2`, `dynamic:8 / dynamic:8 / dynamic:8`, `dynamic:8 / guided:8 / static:8`, `guided:8 / guided:8 / guided:8`, `guided:8 / static:8 / dynamic:8`, `static / static / static`, `static:8 / dynamic:8 / guided:8`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `5`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Cum împărțim cele opt fire? 100×2400×160, toate politicile](figures/study-completed/HP-Laptop/allocation_100x2400x160_combined.png)

### Ce observăm pe HP-Laptop

Cel mai mic timp observat este 37.2 ms, cu `nested_ij` și un buget de 8 fire. Această configurație este de 2.15 ori mai rapidă decât varianta secvențială.

### Ce observăm pe victus

Cel mai mic timp observat este 8.77 ms, cu `nested_ij` și un buget de 8 fire. Această configurație este de 5.17 ori mai rapidă decât varianta secvențială.

## Cum combinăm rezultatele?

Fiecare variantă grupează trei distribuții ale firelor i, j, k. Fiecare distribuție are șapte bare, câte una pentru fiecare combinație de politici din legendă. Comparăm timpii folosind aceeași scară pe ambele calculatoare.

<details>
<summary>Configurațiile măsurate</summary>

### HP-Laptop

- Dimensiuni n × m × r: `20x80x30`
- Variante: `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_atomic`, `collapse_jk_critical`, `collapse_jk_reduction`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `parallel_k_atomic`, `parallel_k_critical`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `8`
- Planificare i / j / k: `dynamic:8 / dynamic:8 / dynamic:8`, `guided:8 / guided:8 / guided:8`, `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `1`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

### victus

- Dimensiuni n × m × r: `20x80x30`
- Variante: `collapse_ijk_atomic`, `collapse_ijk_critical`, `collapse_ijk_reduction`, `collapse_jk_atomic`, `collapse_jk_critical`, `collapse_jk_reduction`, `nested_ijk_atomic`, `nested_ijk_critical`, `nested_ijk_reduction`, `parallel_k_atomic`, `parallel_k_critical`, `parallel_k_reduction`, `seq`
- Buget de fire GP: `1`, `8`
- Planificare i / j / k: `dynamic:8 / dynamic:8 / dynamic:8`, `guided:8 / guided:8 / guided:8`, `static / static / static`
- Stocarea lui B: `row`
- Valori de intrare: `random`
- Seed-uri per grup: `1`
- Repetări per seed: `5`. O rulare de încălzire; limită de 300 s per invocare.

Politicile și echipele buclelor secvențiale nu se aplică.

</details>

Panourile HP-Laptop și Victus folosesc aceeași scară verticală și aceleași gradații. Hărțile termice folosesc și aceeași scară de culori.

![Cum combinăm rezultatele?](figures/study-completed/HP-Laptop/synchronization_combined.png)

### Ce observăm pe HP-Laptop

- Pentru `parallel_k`, cel mai mic timp observat este 27.9 ms, cu `critical` și `static`.
- Pentru `collapse_jk`, cel mai mic timp observat este 0.911 ms, cu `reduction` și `static`.
- Pentru `collapse_ijk`, cel mai mic timp observat este 0.122 ms, cu `reduction` și `guided:8`.
- Pentru `nested_ijk`, cel mai mic timp observat este 15 ms, cu `atomic` și `guided:8`.

Acestea sunt minimele dintre configurațiile testate. Diferențele mici pot ține de variația măsurătorilor.

### Ce observăm pe victus

- Pentru `parallel_k`, cel mai mic timp observat este 6.8 ms, cu `atomic` și `dynamic:8`.
- Pentru `collapse_jk`, cel mai mic timp observat este 0.266 ms, cu `reduction` și `static`.
- Pentru `collapse_ijk`, cel mai mic timp observat este 0.122 ms, cu `atomic` și `guided:8`.
- Pentru `nested_ijk`, cel mai mic timp observat este 7.37 ms, cu `atomic` și `guided:8`.

Acestea sunt minimele dintre configurațiile testate. Diferențele mici pot ține de variația măsurătorilor.

## Concluzii

Alegerea variantei, a numărului de fire și a planificării depinde de forma problemei și de calculator. Minimele de mai jos sunt cele observate pe grila testată, nu garanții pentru alte sarcini.

- Paralelizarea nu compensează întotdeauna costul OpenMP. În seria cu proporții fixe, primul avantaj față de `seq` apare pe HP-Laptop, de la 80×120×160, cu `parallel_i`; pe victus, de la 40×60×80, cu `collapse_ij`. Acesta este primul punct testat favorabil, nu un prag exact.

- Mai multe fire nu garantează un timp mai mic. Cele mai mici medii din campania de scalare sunt HP-Laptop: 240×360×280, `parallel_i`, GP=5, 10.5 ms, speedup 2.03×; victus: 240×360×280, `parallel_i`, GP=14, 2.61 ms, speedup 7.21×. Bugetul trebuie ales pentru sarcina concretă, nu doar după numărul de CPU logice.

- Politica de planificare trebuie comparată la aceeași problemă și același GP. În campania pentru problema mai mare, minimele observate sunt HP-Laptop: 240×360×280, `parallel_i`, GP=4, `dynamic:1`, 10.7 ms; victus: 240×360×280, `collapse_ij`, GP=4, `guided:8`, 4.62 ms. Aceste rezultate nu stabilesc o politică universal câștigătoare.

- Stocarea lui B poate reduce timpul nucleului. În campania de layout pentru matrici mari, cel mai mare raport Trow/Ttransposed este 5.66× pe HP-Laptop, la 800×1200×900, `parallel_i`, GP=4; 2.11× pe victus, la 800×1200×900, `seq`, GP=1. Costul pregătirii lui B transpus este exclus din măsurare și trebuie adăugat pentru o singură înmulțire.

- La GP=8, repartizarea firelor între niveluri și politicile fiecărei bucle produc timpi diferiți. Același buget total nu implică același cost de creare a echipelor sau de sincronizare.

- Nu există o metodă de sincronizare câștigătoare în toate comparațiile. Alegerea dintre `atomic`, `critical` și `reduction` trebuie făcută pentru aceeași variantă, distribuție a firelor și politică, pe fiecare calculator.

- Diferențele dintre `zeros`, `random` și `max` nu demonstrează singure un efect al valorilor asupra performanței. Se execută aceleași bucle cu aritmetică de lățime fixă; mediile trebuie citite împreună cu deviația standard și CV.

Comparațiile atomic/critical din campaniile extinse nu au încă aceeași acoperire pe ambele calculatoare. Rezultatele disponibile pe HP-Laptop nu înlocuiesc măsurătorile lipsă pe Victus.

Sistemele nu au fost izolate de toate aplicațiile, iar unele medii au variabilitate mare. Pentru diferențe mici sau alegeri de configurație, se verifică CV și se repetă măsurarea în condiții comparabile înainte de a generaliza.


## Date și reproducere

[Rezumat CSV](results/summary.csv). [Selecția surselor](results/report-data.json). Datele brute și metadatele rămân în directorul campaniei, fără modificări.

Regenerare din HW2:

```bash
uv run --with matplotlib --with numpy --with markdown-it-py python measured_report.py
```
