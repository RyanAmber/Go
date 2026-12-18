# go
Game of Go implemented in Python. It is written to be computationally cheaper than existing other Python implementations.

## To Run ##

    python main.py

Game settings are stored in `config.json`.

## Tests ##

    python test.py

## AI Evaluation Weights ##

Complexity 3 and other non-4 levels use the baseline weights in `src/Rplayer.py`.
Complexity 4 loads nine numeric weights from the final non-empty row of
`src/weights_black.csv` or `src/weights_white.csv`, depending on the team. If a
team-specific file is missing, it falls back to `src/weights.csv`. After a
training run, the winning team's weights are appended to `src/weights.csv`, and
each team-specific file is replaced with one candidate made by adjusting one
randomly selected weight by either +1 or -1.
