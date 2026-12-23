# Chess engine

A chess engine in Python that I wrote to learn minimax search and alpha-beta pruning. You can play against it in the terminal.

```bash
pip install python-chess
python game.py
```

- **Search:** minimax with alpha-beta pruning, 3 plies by default. Moves of equal value are chosen at random.
- **Evaluation:** material, piece-square tables, and small bonuses or penalties for checks, captures, promotions and threatened pieces, based on the [Chess Programming Wiki](https://www.chessprogramming.org/Evaluation).
- **Strength:** has beaten online bots rated up to about 1700.

Next steps: move ordering, a transposition table and quiescence search.
