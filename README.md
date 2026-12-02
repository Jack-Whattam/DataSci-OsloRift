# Oslo Rift – DataSci

Jupyter notebooks for the Oslo Rift geochemistry, sedimentology and geochronology work,
plus `oslogeo`, a small package holding the code the notebooks share.

```
DataSci/
├── oslogeo/            shared code – import oslogeo as og; og.catalogue()
├── Quickstart.ipynb    how to use oslogeo (catalogue + a Harker figure in ~10 lines)
├── Geochemistry/       geochemistry notebooks (+ old module names kept as shims)
├── Sediments/          sedimentology notebooks
├── Geochron/           geochronology notebooks
├── Other/              learning / test notebooks
├── _archive/           old versions kept for reference (not maintained)
└── env/                package lists for the GeoChem and Pyrolite venvs
```

**Data and figures are not in this repo.** They're read from `Geochem_Data/` next to the repo:

```
OsloRift/
├── DataSci/        <- this repo
└── Geochem_Data/   <- spreadsheets (Python_Sheets/, MCS_Modelling/) and Plot_Figs/
```

To keep the data somewhere else, set `OSLORIFT_DATA` (e.g. `export OSLORIFT_DATA=~/Dropbox/Geochem_Data`).
Run `og.check_paths()` to see what was found.

## Setting up a laptop

```bash
cd ~/Documents/OsloRift
git clone git@github.com:<you>/OsloRift-DataSci.git DataSci
# copy / sync Geochem_Data alongside it

# main environment
uv venv ~/.venv/GeoChem
uv pip install --python ~/.venv/GeoChem/bin/python -r DataSci/env/requirements-geochem.txt -e DataSci

# pyrolite environment (Pyrolite_Spider etc.)
uv venv ~/.venv/Pyrolite
uv pip install --python ~/.venv/Pyrolite/bin/python -r DataSci/env/requirements-pyrolite.txt -e DataSci
```

`-e DataSci` installs `oslogeo` in editable mode: a `git pull` updates it everywhere, no reinstall needed.
The Roboto font is used if installed; otherwise the matplotlib default font is used.

## Using oslogeo

```python
import oslogeo as og

og.catalogue()              # everything: paths, datasets, styles, ratios, templates, functions
og.catalogue('datasets')    # one section
og.catalogue('type')        # rock types with their colours and markers
og.list_ratios('harker')    # what a ratio set calculates
help(og.plot_groups)        # details for any function

volc = og.load('volc', ratios='harker')                     # sheets loaded by name, not index
fig, axes = og.harker_grid(x='SiO2', ys=['TiO2', 'MgO', 'CaO', 'K2O'])
og.plot_groups(volc, axes, by='type')
og.save(fig, 'Harker_Type')                                 # Plot_Figs/<Mon><yy>/ png + SVGs/svg
```

To add a unit, rock type, dataset, ratio set or diagram, add an entry to the table in the matching
file (`styles.py`, `data.py`, `chem.py`, `templates.py`). It then appears in `og.catalogue()`.

Existing notebooks still use `from Plotting_Defs import ...` etc.; those files in `Geochemistry/`
now just re-export from `oslogeo`.

## Open issues to check

Found during the December 2026 restructure; not changed because they need a decision.

1. **Ratios in `RATIO_SETS['harker']`**: `Dy/Yb(N)`, `La/Sm(N)` and `Sm/Yb(N)` divide a raw value by a
   normalised one (e.g. `Dy / Yb(N)`). `strat` uses `Dy(N)/Yb(N)`. Check against the source publications.
2. **Alteration index `Al`** in `chem.Alteration_Ratios` uses (MgO + Fe2O3T) in the numerator; the
   Ishikawa AI uses (K2O + MgO). Check which was intended.
3. **Sheet indices have drifted** in many older notebooks. A sheet was added near the start of
   `Intrusions_Others_All.xlsx` (and `RP` is now sheet 10), so e.g. `Neumann1980 = sheet 5` now loads
   `Syenite_Groome2017_MSc`, and `RP = sheet 9` loads `TPH`. Affected: Eu_MCS, Eu_Plots, Pearce1996,
   Peccerillo_Taylor_1976, Pyrolite_Spider, Strat_Chem, TAS_Plot, Shand_Plot, MCS_Data_Plotting_All,
   GeoRoc_Data_Compile. Switching those reads to `og.load('<name>')` fixes this.
4. `PHASE` styles: phases `three` and `four` share a colour.
5. Notebooks needing packages not in the venvs: `tasplot`, `mpltern`, `ternary`, `pysoplot`, `xlsxwriter`.
   Some Sediments/Other notebooks still point at old Windows paths (`M:/`, `C:/Users/...`) or other folders.

## Fixed in the restructure

- Harker_Diagrams: CaO / K2O panel labels were swapped (SiO2 figure); MgO figure legend went to the wrong figure.
- `process_ratios`: Ti was `TiO2 / 5995` (should be `* 5995`) – affects `Ti/Y`.
- `Alteration_Ratios`: CIA used K2O wt% instead of moles; a missing comma created a bogus `Fe2O3(T)Zr` column.
- `Pmarker('three')` raised KeyError; `Hughes1972_axes` couldn't run.
- Hard-coded `/home/<user>/...` paths in notebooks now use `DATA` from `oslogeo.config`.
