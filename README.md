# Runes are cash in your pocket

*Independent personal project by Bassam Sinan. Not made for, commissioned by or affiliated with any company, including FromSoftware and Bandai Namco.*

How forgiving should a death penalty be? A small model of Elden Ring's rune-loss mechanic, framed like the Baumol cash-management problem (trips to the bank cost time; cash you carry can be lost).

- **Real data:** the level-up cost formula (datamined, Fextralife wiki).
- **Assumptions:** earning rate, death rate by player skill, recovery chance, trip time. Illustrative, not game data.
- Built with the help of an AI assistant.

## Findings (with these assumptions)
- **Main finding:** the recovery rule is a design lever. Going from 30% to guaranteed recovery shrinks the progress gap between confident and struggling players from ~1.7x to ~1.2x.
- Sanity check: confident players (die every ~40 min) gain most by carrying about 2 levels' worth before banking; everyone else should spend at the first grace.
- A struggling player who hoards 4 levels' worth loses over two thirds of his runes and progresses more than 2x slower than one who spends early.

![Gap between confident and struggling players as recovery chance rises](fig4_recovery_lever.png)

![Levels per hour against the amount carried, for three player skills](fig2_levels_per_hour.png)

![Share of runes lost for good against the amount carried](fig3_runes_lost.png)

![Rune cost per level](fig1_cost_curve.png)

## Run
pip install numpy matplotlib
python make_figures.py

`runes.py` holds the model and assumptions; `make_figures.py` draws the charts.
