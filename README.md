# SynthesizedECG

This repository provides scripts for ECG preprocessing, SSL/DGM model training, and synthetic ECG generation.

## Project overview

- Data preparation
  - `src/prep/dataset`: converts raw ECG datasets to train/val/test pickles
  - `src/prep/SimECG-N`: Python-based 1D ECG simulator and data export
  - `src/prep/SimECG-M`: simulator binary wrapper (`ecgsyn`) and conversion to pickles
- SSL pretraining and transfer learning
  - `src/ssl_pt`: SSL pretraining (MAE) entry points and YAML builders
  - `src/ssl_clf`: classifier experiments and SSL-weight transfer workflows
- Generative baselines
  - `src/dgms`: GAN/VAE/DDPM training and generation
  - `src/diff_sssd`: SSSD-ECG workflow for diffusion pretraining and sample generation
  - `src/diff_sssd/sssd_standalone`: standalone SSSD-ECG package

The repository uses a central `config.yaml` at the repository root to keep paths and shared experiment settings.

## Environment setup

1. Prepare Docker environment
   - Ensure Docker and NVIDIA runtime are available on your host.
   - From the repository root, run:
   ```bash
   bash invoke_container.sh build
   ```
   This builds the image and starts a container with data/output directories mounted from the repo.

2. Enter container shell
   - The command above opens an interactive shell automatically at the end.
   - If you need to re-enter later:
   ```bash
   bash invoke_container.sh restart
   ```

3. Verify repository and paths inside container
   ```bash
   ls /home/$(whoami)/SimECG-Pretrain-Bench
   ```

4. Configure `config.yaml`
   - Update all paths that differ from your environment:
     - `experiment.path` (save roots and yaml locations)
     - `settings.*.src` for PTB-XL/CPSC/G12EC source roots
     - `settings.common.save_root` if needed
   - Place raw datasets as described in [Raw data placement](#raw-data-placement).

Note:
- This repository provides all module-level Python dependencies inside the container image used by `invoke_container.sh build`.

## Raw data placement

Original PTB-XL, G12EC, and CPSC2018 recordings are not redistributed here.
Obtain them from the official sources below, retain their attribution and
applicable terms, and place them under `raw_data/` at the repository root.
The default `settings.ptbxl.src`, `settings.g12ec.src`, and `settings.cpsc.src`
entries in `config.yaml` point to these locations.

| Dataset | Official source | Terms | Placement |
|---|---|---|---|
| PTB-XL | [PhysioNet, v1.0.1](https://physionet.org/content/ptb-xl/1.0.1/) | [CC BY 4.0](https://physionet.org/content/ptb-xl/view-license/1.0.1/) | `raw_data/PTBXL/1.0.1/ptbxl/` with `ptbxl_database.csv`, `scp_statements.csv`, `records500/`, and `records100/` (used only by `ptbxl_for_sssd.py`) |
| G12EC | Georgia subset (`PhysioNetChallenge2020_Training_E.tar.gz`) of [PhysioNet Challenge 2020](https://physionet.org/content/challenge-2020/1.0.2/) | [CC BY 4.0 for the Challenge 2020 distribution](https://physionet.org/content/challenge-2020/view-license/1.0.2/) | `raw_data/G12EC/` with the `*.hea` and `*.mat` records directly in this directory |
| CPSC2018 | [Original challenge distribution](http://2018.icbeb.org/Challenge.html) (`TrainingSet3.zip`) | The original archive's license/terms have not been confirmed. The license of a PhysioNet repackaging is not asserted for this original archive. | `raw_data/CPSC2018/TrainingSet3/` with `REFERENCE.csv` and the `*.mat` records |

## Third-party code

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for the SSSD-ECG, S4,
timm, MAE, and torchvision portions and their preserved license texts.
ECGSYN is an external executable: follow the [SimECG-M instructions](src/prep/SimECG-M/README.md)
to obtain the official binary separately.

## Recommended workflow

Each command block starts from the repository root. See the module READMEs for options.

1. Place public data (see [Raw data placement](#raw-data-placement)).
2. Prepare public data:
   ```bash
   cd src/prep/dataset
   python g12ec.py
   python cpsc.py
   python ptbxl.py
   python ptbxl_for_sssd.py  # only needed for SSSD-ECG
   ```
3. Generate SimECG-N:
   ```bash
   cd src/prep/SimECG-N
   python gen_ecg.py
   ```
4. Generate SimECG-M (obtain `ecgsyn` first; see the [SimECG-M instructions](src/prep/SimECG-M/README.md)):
   ```bash
   cd src/prep/SimECG-M/linux
   python gen_sample.py
   cd ..
   python convert_to_pickle.py
   ```
5. (If needed) Train and generate data with the comparison generative models in `src/dgms` and `src/diff_sssd`.
6. Pretrain the SSL (MAE) backbone:
   ```bash
   cd src/ssl_pt/resources
   python gen_yamls_r01.py
   cd ..
   python pretrain.py --pt 1 --device cuda:0
   ```
7. Run downstream evaluation:
   ```bash
   cd src/ssl_clf/resources
   python exp01_hps.py
   cd ..
   python bulk_execute.py --ids 1-104 --device cuda:0  # Exp01; see src/ssl_clf/resources/README.md
   ```

## NeurIPS 2026 Evaluations & Datasets assets

The repository introduces one new dataset asset for submission:
- SimECG-N synthetic ECG corpus: generated by `src/prep/SimECG-N`; published at https://osf.io/wx72f/
  (1,034,970 train / 114,997 validation waveforms; see the Croissant metadata for the file list)
- Croissant metadata: `metadata/simecg_n_croissant.json`
- Data card: `DATA_CARD_SimECG-N.md`
- Original code: MIT; see `LICENSE` and third-party exceptions in `THIRD_PARTY_NOTICES.md`
  (the MAE-derived portions of `src/ssl_pt/codes/models` are CC BY-NC 4.0)
- SimECG-N corpus data and accompanying settings: CC BY 4.0; see `LICENSE_DATA`

Reproduction commands for SimECG-N:
- `cd src/prep/SimECG-N`
- `python gen_ecg.py`

By default, `src/prep/SimECG-N/gen_ecg.py` uses:
- seed `7`
- `syn_mode = "pt"`
- `cfg` setting `settings.syn_ecg.syncfg = "syn_ecg-04"`
- `cfg` setting `settings.common.n_syn.pt = 1_000` (small test setting; not the published corpus size)
- `cfg` setting `settings.common.val_size = 0.1`
- `cfg` setting `settings.common.save_root = ../../../raw_data`

Update `config.yaml` values only if you need a different save root or generation setting.

## Licenses

Original SynECG-Pub source code, configuration, and scripts are licensed under
the [MIT license](LICENSE), Copyright (c) 2026 SynECG-Pub contributors.
This license does not replace the licenses of the third-party portions listed
in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Exception: the MAE-derived portions of `src/ssl_pt/codes/models/`
(`ssl/mae.py`, `transformer.py`, `utils.py`) are licensed under
[CC BY-NC 4.0](licenses/MAE-CC-BY-NC-4.0.txt), not MIT, and are subject to its
NonCommercial condition. The SimECG-N generation code (`src/prep/SimECG-N`)
does not use these files.

The project's released SimECG-N synthetic waveforms and accompanying generation
settings are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
see [LICENSE_DATA](LICENSE_DATA) for scope and attribution.
This data license does not apply to real ECG datasets, third-party code, or
outputs of other generators. The data project is https://osf.io/wx72f/.

## Important notes

- Always run each module from its documented directory to keep relative config paths valid.
- Before each experiment, confirm output directories exist and are writable.
- Many scripts write large intermediate files; monitor disk usage in advance.

For each module, refer to the README inside its directory for concrete arguments and examples.
