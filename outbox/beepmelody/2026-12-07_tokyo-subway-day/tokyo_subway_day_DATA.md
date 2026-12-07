# tokyo-subway-day — données (étape 1 co-pilote, 6 déc. 2026)
Fichiers MLIT téléchargés directement (www.mlit.go.jp, HTTP 200) et lus avec openpyxl.
- `tokyo_subway_day_census.csv` ← 001179635.xlsx : 12e Census des transports métropolitains (大都市交通センサス, 2015), région de Tokyo,
  part horaire des montées / descentes en train par motif (通勤 commute, 通学 school, 業務 business, 私事 private, 帰宅 going home, 合計 total), jour ouvré.
  Tout le rail de la région (JR, privés, métro), pas seulement le métro. Note MLIT : les retours non déclarés ne sont pas imputés → le soir est probablement sous-compté.
  Total : montées pic 7h (19,3 %), descentes pic 8h (21,0 %). 48,4 % des trajets domicile-travail finissent entre 8h et 8h59.
- `tokyo_subway_day_tozai.csv` ← 001178999.xlsx : capacité par tranche horaire, Tōzai Kiba→Monzen-nakachō (vers le centre). Capacité ÷ 1 424 places
  (rame de 10 voitures, toutes les valeurs en sont multiples) = trains. 291 trains/jour ; 26 trains/h entre 7h30 et 9h, ~12/h en journée.
- `tokyo_subway_day_peak2025.csv` ← 002015141.pdf (enquête annuelle de congestion MLIT, exercice 2025, source indépendante du Census) :
  l'heure la plus chargée de chaque ligne de métro mesurée commence entre 7h30 et 8h00 et contient toujours 8h00–8h30.
  Tōzai 7h50–8h50 : 27 trains, 64 800 voyageurs pour 40 500 places = 160 %.
- Recoupement Census : rapport « 調査結果の詳細分析 » (001229335.pdf) : 38,1 % des navetteurs commencent le travail entre 8h46 et 9h00.
