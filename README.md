# Data-aware scheduling in federated fog systems

Code + data behind the submitted paper. Author info removed for the
double-blind review.

`fogsim` is a small simulator for the scheduling problem in the paper.
It implements the MILP (HiGHS via `scipy.optimize.milp`), the
randomized-rounding scheduler, our greedy, a GA, and the baselines we
compare against. The generator makes random DAG instances over a set
of fog nodes.

## layout

- `fogsim/` - the package
  - `milp.py` - exact model + its LP relaxation
  - `rounding.py` - randomized rounding of the LP
  - `greedy.py` - our greedy, plus the blind / indivisible baselines
  - `ga.py` - the genetic algorithm
  - `instance.py` - instance generator
  - `experiments.py` - sweeps + plotting
- `fogsim.py` - cli entry point
- `make_figures.py` - the diagrams in the paper
- `revisions/` - tight-deadline and sensitivity panels + their csvs
- `data/` - instances and the result csvs the paper figure is drawn
  from (pngs under `data/results/figures/`)
- `notebooks/experiments.ipynb` - same runs in a notebook

## setup

```
pip install -r requirements.txt
```

python 3.10+, needs scipy >= 1.9 or `scipy.optimize.milp` won't exist.

## usage

generate one instance:

```
python fogsim.py gen --tasks 50 --nodes 5 --alpha 1.5 --seed 0 --out inst.json
```

run a sweep (slack / nodes / size / failure / bandwidth):

```
python fogsim.py experiment slack --tasks 50 --nodes 5 --reps 5 --seed 0
```

replot everything from the csvs already in the repo:

```
python fogsim.py plot
python revisions/make_tight_figure.py
python revisions/make_sensitivity_figure.py
```

milp settings are the ones in the paper (60 s limit, 1e-4 gap).
bigger sweeps are slow, so if you only want to check the plots just
use the csvs that are already here - they are the actual numbers in
the paper.
