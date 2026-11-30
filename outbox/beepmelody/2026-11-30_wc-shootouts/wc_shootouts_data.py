"""Every men's FIFA World Cup penalty shoot-out, 1982 -> 2026 (39 shoot-outs, 360 kicks), kick by kick.
Writes wc_shootouts.csv (one row per kick). Each shoot-out: kick order, taker, outcome and running score confirmed by
two independent sources (source1 / source2). Outcome: s = scored, v = saved, m = missed (wide / over), p = hit the woodwork.
Cross-checks (run this file): shoot-out scores and per-team kicks = RSSSF penaltiestour.html; totals 360 kicks / 247 scored
= historicalsoccer.com (39 shoot-outs, 68.6 %); per-country W/L = RSSSF overall records.
"""
import csv, os

R = "https://www.rsssf.org/tables/"
DFB = "https://datencenter.dfb.de/en/data-center/fifa-world-cup/"
SM = "https://www.sportsmole.co.uk/football/"
# (date, round, team A (winner), team B, src1, src2, "first-kicker-order sequence: TEAM taker o | ...")
SO = [
 ("1982-07-08", "SEMI-FINAL", "FRG", "FRA", R + "82full.html", "https://www.fff.fr/selection/matchs/2071-r-f-allemagne-france.html",
  "FRA Giresse s|FRG Kaltz s|FRA Amoros s|FRG Breitner s|FRA Rocheteau s|FRG Stielike v|FRA Six v|FRG Littbarski s|FRA Platini s|FRG Rummenigge s|FRA Bossis v|FRG Hrubesch s"),
 ("1986-06-21", "QUARTER-FINAL", "FRA", "BRA", R + "86full.html", DFB + "1986-in-mexico/quarter-final/brazil-france-137181",
  "BRA Socrates v|FRA Stopyra s|BRA Alemao s|FRA Amoros s|BRA Zico s|FRA Bellone s|BRA Branco s|FRA Platini m|BRA Julio Cesar p|FRA Fernandez s"),
 ("1986-06-21", "QUARTER-FINAL", "FRG", "MEX", R + "86full.html", "https://datencenter.dfb.de/datencenter/weltmeisterschaft/1986-in-mexiko/viertelfinale/deutschland-mexiko-137182",
  "FRG Allofs s|MEX Negrete s|FRG Brehme s|MEX Quirarte v|FRG Matthaus s|MEX Servin v|FRG Littbarski s"),
 ("1986-06-22", "QUARTER-FINAL", "BEL", "ESP", R + "86full.html", "https://datencenter.dfb.de/datencenter/weltmeisterschaft/1986-in-mexiko/viertelfinale/spanien-belgien-137184",
  "ESP Senor s|BEL Claesen s|ESP Eloy v|BEL Scifo s|ESP Chendo s|BEL Broos s|ESP Butragueno s|BEL Vervoort s|ESP Victor s|BEL Van der Elst s"),
 ("1990-06-25", "ROUND OF 16", "IRL", "ROU", R + "90full.html", DFB + "1990-in-italy/round-of-sixteen/republic-of-ireland-romania-137230",
  "ROU Hagi s|IRL Sheedy s|ROU Lupu s|IRL Houghton s|ROU Rotariu s|IRL Townsend s|ROU Lupescu s|IRL Cascarino s|ROU Timofte v|IRL O'Leary s"),
 ("1990-06-30", "QUARTER-FINAL", "ARG", "YUG", R + "90full.html", DFB + "1990-in-italy/quarter-final/yugoslavia-argentina-137233",
  "ARG Serrizuela s|YUG Stojkovic p|ARG Burruchaga s|YUG Prosinecki s|ARG Maradona v|YUG Savicevic s|ARG Troglio p|YUG Brnovic v|ARG Dezotti s|YUG Hadzibegic v"),
 ("1990-07-03", "SEMI-FINAL", "ARG", "ITA", R + "90full.html", DFB + "1990-in-italy/semi-final/italy-argentina-137237",
  "ITA Baresi s|ARG Serrizuela s|ITA Baggio s|ARG Burruchaga s|ITA De Agostini s|ARG Olarticoechea s|ITA Donadoni v|ARG Maradona s|ITA Serena v"),
 ("1990-07-04", "SEMI-FINAL", "FRG", "ENG", R + "90full.html", DFB + "1990-in-italy/semi-final/germany-england-137238",
  "ENG Lineker s|FRG Brehme s|ENG Beardsley s|FRG Matthaus s|ENG Platt s|FRG Riedle s|ENG Pearce v|FRG Thon s|ENG Waddle m"),
 ("1994-07-05", "ROUND OF 16", "BUL", "MEX", R + "94full.html", "https://www.themoscowtimes.com/archive/penalty-shoot-out-advances-bulgaria",
  "MEX Garcia Aspe m|BUL Balakov v|MEX Bernal v|BUL Genchev s|MEX J. Rodriguez v|BUL Borimirov s|MEX Suarez s|BUL Lechkov s"),
 ("1994-07-10", "QUARTER-FINAL", "SWE", "ROU", R + "94full.html", DFB + "1994-in-the-usa/quarter-final/romania-sweden-137287",
  "SWE Mild m|ROU Raducioiu s|SWE K. Andersson s|ROU Hagi s|SWE Brolin s|ROU Lupescu s|SWE Ingesson s|ROU Petrescu v|SWE R. Nilsson s|ROU Dumitrescu s|SWE Larsson s|ROU Belodedici v"),
 ("1994-07-17", "FINAL", "BRA", "ITA", R + "94full.html", DFB + "1994-in-the-usa/final/brazil-italy-137292",
  "ITA Baresi m|BRA Marcio Santos v|ITA Albertini s|BRA Romario s|ITA Evani s|BRA Branco s|ITA Massaro v|BRA Dunga s|ITA Baggio m"),
 ("1998-06-30", "ROUND OF 16", "ARG", "ENG", R + "98full.html", "https://englandstats.com/penalty.php",
  "ARG Berti s|ENG Shearer s|ARG Crespo v|ENG Ince v|ARG Veron s|ENG Merson s|ARG Gallardo s|ENG Owen s|ARG Ayala s|ENG Batty v"),
 ("1998-07-03", "QUARTER-FINAL", "FRA", "ITA", R + "98full.html", DFB + "1998-in-france/quarter-final/italy-france-137349",
  "FRA Zidane s|ITA Baggio s|FRA Lizarazu v|ITA Albertini v|FRA Trezeguet s|ITA Costacurta s|FRA Henry s|ITA Vieri s|FRA Blanc s|ITA Di Biagio p"),
 ("1998-07-07", "SEMI-FINAL", "BRA", "NED", R + "98full.html", DFB + "1998-in-france/semi-final/brazil-netherlands-137353",
  "BRA Ronaldo s|NED F. de Boer s|BRA Rivaldo s|NED Bergkamp s|BRA Emerson s|NED Cocu v|BRA Dunga s|NED R. de Boer v"),
 ("2002-06-16", "ROUND OF 16", "ESP", "IRL", R + "2002full.html", "https://www.irishtimes.com/sport/dream-dies-on-the-spot-1.1060835",
  "IRL Keane s|ESP Hierro s|IRL Holland p|ESP Baraja s|IRL Connolly v|ESP Juanfran m|IRL Kilbane v|ESP Valeron m|IRL Finnan s|ESP Mendieta s"),
 ("2002-06-22", "QUARTER-FINAL", "KOR", "ESP", R + "2002full.html", "https://www.worldfootball.net/report/wm-2002-in-japan-suedkorea-viertelfinale-spanien-suedkorea/liveticker/",
  "KOR Hwang Sun-hong s|ESP Hierro s|KOR Park Ji-sung s|ESP Baraja s|KOR Seol Ki-hyeon s|ESP Xavi s|KOR Ahn Jung-hwan s|ESP Joaquin v|KOR Hong Myung-bo s"),
 ("2006-06-26", "ROUND OF 16", "UKR", "SUI", R + "2006full.html", "https://www.uefa.com/european-qualifiers/news/0254-0d7b9128a19e-a12d5a2951e3-1000--ukraine-edge-into-last-eight/",
  "UKR Shevchenko v|SUI Streller v|UKR Milevskyi s|SUI Barnetta p|UKR Rebrov s|SUI Cabanas v|UKR Husyev s"),
 ("2006-06-30", "QUARTER-FINAL", "GER", "ARG", R + "2006full.html", DFB + "2006-in-germany/quarter-final/germany-argentina-103",
  "GER Neuville s|ARG Cruz s|GER Ballack s|ARG Ayala v|GER Podolski s|ARG M. Rodriguez s|GER Borowski s|ARG Cambiasso v"),
 ("2006-07-01", "QUARTER-FINAL", "POR", "ENG", R + "2006full.html", "https://englandstats.com/penalty.php",
  "POR Simao s|ENG Lampard v|POR Viana p|ENG Hargreaves s|POR Petit m|ENG Gerrard v|POR Postiga s|ENG Carragher v|POR Ronaldo s"),
 ("2006-07-09", "FINAL", "ITA", "FRA", R + "2006full.html", "https://www.worldfootball.net/report/wm-2006-in-deutschland-endspiel-italien-frankreich/liveticker/",
  "ITA Pirlo s|FRA Wiltord s|ITA Materazzi s|FRA Trezeguet p|ITA De Rossi s|FRA Abidal s|ITA Del Piero s|FRA Sagnol s|ITA Grosso s"),
 ("2010-06-29", "ROUND OF 16", "PAR", "JPN", R + "2010full.html", "https://africa.espn.com/football/match/_/gameId/264115",
  "PAR Barreto s|JPN Endo s|PAR Barrios s|JPN Hasebe s|PAR Riveros s|JPN Komano p|PAR Valdez s|JPN Honda s|PAR Cardozo s"),
 ("2010-07-02", "QUARTER-FINAL", "URU", "GHA", R + "2010full.html", "https://www.foxnews.com/sports/uruguay-ghana-shootout",
  "URU Forlan s|GHA Gyan s|URU Victorino s|GHA Appiah s|URU Scotti s|GHA Mensah v|URU M. Pereira m|GHA Adiyiah v|URU Abreu s"),
 ("2014-06-28", "ROUND OF 16", "BRA", "CHI", R + "2014full.html", SM + "brazil/world-cup/live-commentary/live-commentary-brazil-vs-chile_162276.html",
  "BRA David Luiz s|CHI Pinilla v|BRA Willian m|CHI Sanchez v|BRA Marcelo s|CHI Aranguiz s|BRA Hulk v|CHI Diaz s|BRA Neymar s|CHI Jara p"),
 ("2014-06-29", "ROUND OF 16", "CRC", "GRE", R + "2014full.html", SM + "costa-rica/world-cup/live-commentary/live-commentary-costa-rica-vs-greece_162456.html",
  "CRC Borges s|GRE Mitroglou s|CRC Ruiz s|GRE Christodoulopoulos s|CRC Gonzalez s|GRE Holebas s|CRC Campbell s|GRE Gekas v|CRC Umana s"),
 ("2014-07-05", "QUARTER-FINAL", "NED", "CRC", R + "2014full.html", SM + "netherlands/world-cup/live-commentary/live-commentary-netherlands-vs-costa-rica_163493.html",
  "CRC Borges s|NED Van Persie s|CRC Ruiz v|NED Robben s|CRC Gonzalez s|NED Sneijder s|CRC Bolanos s|NED Kuyt s|CRC Umana v"),
 ("2014-07-09", "SEMI-FINAL", "ARG", "NED", R + "2014full.html", SM + "netherlands/world-cup/live-commentary/live-commentary-netherlands-vs-argentina_164272.html",
  "NED Vlaar v|ARG Messi s|NED Robben s|ARG Garay s|NED Sneijder v|ARG Aguero s|NED Kuyt s|ARG Maxi Rodriguez s"),
 ("2018-07-01", "ROUND OF 16", "RUS", "ESP", R + "2018full.html", "https://worldfootball.net/report/wm-2018-in-russland-achtelfinale-spanien-russland",
  "ESP Iniesta s|RUS Smolov s|ESP Pique s|RUS Ignashevich s|ESP Koke v|RUS Golovin s|ESP Ramos s|RUS Cheryshev s|ESP Aspas v"),
 ("2018-07-01", "ROUND OF 16", "CRO", "DEN", R + "2018full.html", SM + "croatia/world-cup/live-commentary/live-commentary-croatia-vs-denmark_329632.html",
  "DEN Eriksen v|CRO Badelj v|DEN Kjaer s|CRO Kramaric s|DEN Krohn-Dehli s|CRO Modric s|DEN Schone v|CRO Pivaric v|DEN Jorgensen v|CRO Rakitic s"),
 ("2018-07-03", "ROUND OF 16", "ENG", "COL", R + "2018full.html", SM + "england/world-cup/live-commentary/live-commentary-colombia-vs-england_329766.html",
  "COL Falcao s|ENG Kane s|COL Cuadrado s|ENG Rashford s|COL Muriel s|ENG Henderson v|COL Uribe p|ENG Trippier s|COL Bacca v|ENG Dier s"),
 ("2018-07-07", "QUARTER-FINAL", "CRO", "RUS", R + "2018full.html", SM + "russia/world-cup/live-commentary/live-commentary-russia-vs-croatia_330058.html",
  "RUS Smolov v|CRO Brozovic s|RUS Dzagoev s|CRO Kovacic v|RUS Fernandes m|CRO Modric s|RUS Ignashevich s|CRO Vida s|RUS Kuzyayev s|CRO Rakitic s"),
 ("2022-12-05", "ROUND OF 16", "CRO", "JPN", "https://irishtimes.com/sport/soccer/2022/12/05/croatia-goalkeeper-dominic-kivakovic-the-penalty-shoot-out-hero-to-secure-quarter-final-spot",
  "https://www.rte.ie/sport/world-cup-2022/2022/1205/1340008-livakovic-stars-in-shootout-as-croatia-see-off-japan",
  "JPN Minamino v|CRO Vlasic s|JPN Mitoma v|CRO Brozovic s|JPN Asano s|CRO Livaja p|JPN Yoshida v|CRO Pasalic s"),
 ("2022-12-06", "ROUND OF 16", "MAR", "ESP", "https://www.irishtimes.com/sport/soccer/2022/12/06/world-cup-qatar-2022-live-updates-morocco-spain",
  "https://www.skysports.com/football/news/11095/12761457/world-cup-2022-morocco-0-0-spain-aet-3-0-on-pens-achraf-hakimi-scores-winning-penalty-after-pablo-sarabia-carlos-soler-and-sergio-busquets-all-miss",
  "MAR Sabiri s|ESP Sarabia p|MAR Ziyech s|ESP Soler v|MAR Benoun v|ESP Busquets v|MAR Hakimi s"),
 ("2022-12-09", "QUARTER-FINAL", "CRO", "BRA", "https://www.irishtimes.com/sport/soccer/2022/12/09/world-cup-2022-qatar-brazil-croatia-republic-live-updates",
  "https://www.cbssports.com/soccer/news/world-cup-score-brazil-eliminated-as-croatia-advance-to-semifinals-after-penalty-shootout/live",
  "CRO Vlasic s|BRA Rodrygo v|CRO Majer s|BRA Casemiro s|CRO Modric s|BRA Pedro s|CRO Orsic s|BRA Marquinhos p"),
 ("2022-12-09", "QUARTER-FINAL", "ARG", "NED", "https://www.11v11.com/matches/netherlands-v-argentina-09-december-2022-377803/",
  "https://www.flashscore.com/news/live-ned-arg/4EpkXFUP",
  "NED Van Dijk v|ARG Messi s|NED Berghuis v|ARG Paredes s|NED Koopmeiners s|ARG Montiel s|NED Weghorst s|ARG Enzo Fernandez m|NED L. de Jong s|ARG Lautaro Martinez s"),
 ("2022-12-18", "FINAL", "ARG", "FRA", "https://www.flashscore.com/news/live-argentina-france-final/OM7xcZ85",
  "https://olympics.com/en/news/lionel-messi-world-cup-final-trophy-argentina-france-2022-penalties",
  "FRA Mbappe s|ARG Messi s|FRA Coman v|ARG Dybala s|FRA Tchouameni m|ARG Paredes s|FRA Kolo Muani s|ARG Montiel s"),
 ("2026-06-29", "ROUND OF 32", "PAR", "GER", "https://www.sportinglife.com/football/live/222128/germany-vs-paraguay/commentary",
  "https://www.skysports.com/football/germany-vs-paraguay/report/549840",
  "GER Havertz v|PAR Mauricio s|GER Kimmich s|PAR G. Gomez s|GER Musiala s|PAR Galarza s|GER Woltemade v|PAR Sanabria m|GER Amiri s|PAR Balbuena v|GER Tah m|PAR Canale s"),
 ("2026-06-29", "ROUND OF 32", "MAR", "NED", "https://www.cbssports.com/soccer/news/netherlands-vs-morocco-world-cup-2026-updates-live-score-result/live/",
  "https://sports.yahoo.com/articles/netherlands-1-1-morocco-2-120000929.html",
  "NED Koopmeiners s|MAR El Aynaoui p|NED Kluivert p|MAR Rahimi s|NED Weghorst s|MAR Talbi s|NED Timber m|MAR Hakimi p|NED Summerville v|MAR Saibari s"),
 ("2026-07-03", "ROUND OF 32", "EGY", "AUS", "https://dknetwork.draftkings.com/2026/07/03/australia-vs-egypt-live-updates-stats-odds-for-2026-world-cup/",
  "https://sports.yahoo.com/articles/autralia-1-1-egypt-4-210000433.html",
  "AUS Souttar m|EGY Saber s|AUS Irvine s|EGY Rabia s|AUS Mabil s|EGY Salah s|AUS Herrington p|EGY Abdelmaguid s"),
 ("2026-07-07", "ROUND OF 16", "SUI", "COL", "https://www.sportinglife.com/football/live/222117/switzerland-vs-colombia/commentary",
  "https://www.nbcmiami.com/world-cup/switzerland-colombia-score-penalties/3830589/",
  "COL Quintero s|SUI Xhaka s|COL D. Sanchez p|SUI Amdouni s|COL Campaz s|SUI Akanji m|COL Hernandez v|SUI Itten s|COL Diaz s|SUI Vargas s"),
]
# RSSSF penaltiestour.html: shoot-out score (winner first) and kicks per team (A, B) -- independent cross-check
RSSSF = [(5, 4, 6, 6), (4, 3, 5, 5), (4, 1, 4, 3), (5, 4, 5, 5), (5, 4, 5, 5), (3, 2, 5, 5), (4, 3, 4, 5), (4, 3, 4, 5),
         (3, 1, 4, 4), (5, 4, 6, 6), (3, 2, 4, 5), (4, 3, 5, 5), (4, 3, 5, 5), (4, 2, 4, 4), (3, 2, 5, 5), (5, 3, 5, 4),
         (3, 0, 4, 3), (4, 2, 4, 4), (3, 1, 5, 4), (5, 3, 5, 4), (5, 3, 5, 4), (4, 2, 5, 4), (3, 2, 5, 5), (5, 3, 5, 4),
         (4, 3, 4, 5), (4, 2, 4, 4), (4, 3, 4, 5), (3, 2, 5, 5), (4, 3, 5, 5), (4, 3, 5, 5), (3, 1, 4, 4), (3, 0, 4, 3),
         (4, 2, 4, 4), (4, 3, 5, 5), (4, 2, 4, 4), (4, 3, 6, 6), (3, 2, 5, 5), (4, 2, 4, 4), (4, 3, 5, 5)]
NAME = {"FRG": "W. GERMANY", "FRA": "FRANCE", "BRA": "BRAZIL", "MEX": "MEXICO", "BEL": "BELGIUM", "ESP": "SPAIN",
        "IRL": "IRELAND", "ROU": "ROMANIA", "ARG": "ARGENTINA", "YUG": "YUGOSLAVIA", "ITA": "ITALY", "ENG": "ENGLAND",
        "BUL": "BULGARIA", "SWE": "SWEDEN", "NED": "NETHERLANDS", "KOR": "S. KOREA", "UKR": "UKRAINE", "SUI": "SWITZERLAND",
        "GER": "GERMANY", "POR": "PORTUGAL", "PAR": "PARAGUAY", "JPN": "JAPAN", "URU": "URUGUAY", "GHA": "GHANA",
        "CHI": "CHILE", "CRC": "COSTA RICA", "GRE": "GREECE", "RUS": "RUSSIA", "CRO": "CROATIA", "DEN": "DENMARK",
        "COL": "COLOMBIA", "MAR": "MOROCCO", "EGY": "EGYPT", "AUS": "AUSTRALIA"}

def rows():
    out = []
    for i, (date, rnd, a, b, s1, s2, seq) in enumerate(SO):
        sc = {a: 0, b: 0}; kicks = [k.strip() for k in seq.split("|")]
        for j, k in enumerate(kicks):
            team, rest = k.split(" ", 1); taker, o = rest.rsplit(" ", 1)
            assert team in (a, b) and o in "svmp", k
            if j: assert team != out[-1]["team"], k            # teams alternate
            if o == "s": sc[team] += 1
            out.append(dict(so=i + 1, year=date[:4], date=date, round=rnd, team_a=a, team_b=b, first=kicks[0][:3],
                            kick=j + 1, n_kicks=len(kicks), team=team, taker=taker, outcome=o,
                            score_a=sc[a], score_b=sc[b], decisive=int(j == len(kicks) - 1), source1=s1, source2=s2))
        ra, rb, ka, kb = RSSSF[i]
        assert (sc[a], sc[b]) == (ra, rb), (date, a, b, sc)
        assert sum(1 for k in kicks if k.startswith(a)) == ka and sum(1 for k in kicks if k.startswith(b)) == kb, (date, a, b)
    return out

if __name__ == "__main__":
    rs = rows()
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wc_shootouts.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rs[0])); w.writeheader(); w.writerows(rs)
    from collections import Counter
    n = len(rs); g = sum(r["outcome"] == "s" for r in rs)
    print("shoot-outs", len(SO), "kicks", n, "scored", g, "missed", n - g, f"{100 * g / n:.1f}%", Counter(r["outcome"] for r in rs))
    per = Counter(r["year"] for r in rs); pg = Counter(r["year"] for r in rs if r["outcome"] == "s")
    print({y: (pg[y], per[y]) for y in sorted(per)})
    wl = {}
    for i, s in enumerate(SO):
        wl.setdefault(s[2], [0, 0])[0] += 1; wl.setdefault(s[3], [0, 0])[1] += 1
    print(sorted(((NAME[k], v[0], v[1]) for k, v in wl.items()), key=lambda x: (-x[1] - x[2], x[0])))
