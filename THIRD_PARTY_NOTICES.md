# Third-party notices

The licenses listed below continue to apply to the identified third-party
material. Any license for original SynECG-Pub code does not replace these terms.
Dependencies installed separately are not relicensed by this repository.

## SSSD-ECG — MIT

- Upstream: https://github.com/AI4HealthUOL/SSSD-ECG
- Copyright (c) 2022 AI4HealthUOL
- License text: [SSSD-ECG-MIT.txt](licenses/SSSD-ECG-MIT.txt)
- Adapted files:
  - `src/diff_sssd/sssd_standalone/models/SSSD_ECG.py`
  - `src/diff_sssd/sssd_standalone/models/S4Model.py`
  - `src/diff_sssd/sssd_standalone/utils/util.py`
- The local adaptations include standalone imports, device handling, and the
  local `rank_zero_only` replacement. The upstream copyright and MIT permission
  notice are retained for these portions.
- `S4Model.py` is itself largely derived from state-spaces/s4 under
  Apache-2.0; see the S4 section below.

## S4 (state-spaces/s4) — Apache-2.0

- Upstream: https://github.com/state-spaces/s4, tag `v2`
  (commit `2af126108991d214fd82ffc1899f6d4e31a1eda3`),
  file `src/models/sequence/ss/standalone/s4.py`
- Copyright: the state-spaces/s4 authors. The upstream LICENSE does not name a
  copyright holder, and no NOTICE file is distributed upstream.
- License text: [state-spaces-s4-Apache-2.0.txt](licenses/state-spaces-s4-Apache-2.0.txt)
- Adapted file: `src/diff_sssd/sssd_standalone/models/S4Model.py`, received via
  SSSD-ECG (see above) and further modified here.
- Modifications: integration into SSSD-ECG by its authors, then standalone
  imports and the local `rank_zero_only` replacement in this repository.

## timm / pytorch-image-models — Apache-2.0

- Upstream file: https://github.com/huggingface/pytorch-image-models/blob/main/timm/layers/patch_embed.py
- Copyright 2020 Ross Wightman
- License text: [timm-Apache-2.0.txt](licenses/timm-Apache-2.0.txt)
- Adapted portion: `ChunkEmbed` in `src/ssl_pt/codes/models/ssl/mae.py`.
- Modification: the image patch embedding was adapted to one-dimensional ECG
  chunks, with Conv1d, sequence-length checks, and one-dimensional padding.
- The upstream file also credits
  https://github.com/google-research/vision_transformer and
  https://github.com/google-research/big_vision/tree/main/big_vision.

## MAE (facebookresearch/mae) — CC BY-NC 4.0

- Upstream: https://github.com/facebookresearch/mae
  (`models_mae.py`, `util/pos_embed.py`)
- Copyright (c) Meta Platforms, Inc. and affiliates.
- License text: [MAE-CC-BY-NC-4.0.txt](licenses/MAE-CC-BY-NC-4.0.txt)
- Adapted portions:
  - `src/ssl_pt/codes/models/ssl/mae.py`: `MaskedAutoencoder`
    (`initialize_weights`, `_init_weights`, `random_masking`,
    `forward_encoder`, `forward_decoder`, `forward_loss`)
  - `src/ssl_pt/codes/models/transformer.py`: `Transformer.initialize_weights`
    and `Transformer.forward`
  - `src/ssl_pt/codes/models/utils.py`: one-dimensional sin-cos positional
    embedding
- Modifications: two-dimensional image patches were replaced by
  one-dimensional ECG chunks (`chunkify` / `unchunkify`), and the positional
  embedding was reduced to one dimension.
- These portions remain under CC BY-NC 4.0, including its NonCommercial
  condition. They are not relicensed under the repository's MIT license.
- The upstream files credit timm, DeiT, MoCo v3, and the TensorFlow
  Transformer model utilities.

## torchvision — BSD-3-Clause

- Upstream file: https://github.com/pytorch/vision/blob/main/torchvision/models/resnet.py
- Copyright (c) Soumith Chintala 2016. All rights reserved.
- License text: [torchvision-BSD-3-Clause.txt](licenses/torchvision-BSD-3-Clause.txt)
- Adapted file: `src/dgms/codes/models/nn_arch/resnet.py`.
- Modification: the ResNet implementation was adapted to one-dimensional inputs.

## ECGSYN — external executable, not bundled

- Authors: Patrick McSharry and Gari Clifford.
- Copyright (c) 2003 Patrick McSharry & Gari Clifford.
- Release: https://physionet.org/content/ecgsyn/1.0.0/
- The C source header specifies GPL version 2 or later; the PhysioNet release
  metadata lists GPL version 3. Refer to the upstream license and source notices.
- The upstream [build README](https://physionet.org/content/ecgsyn/1.0.0/C/src/00README)
  states that `dfour1.c` and `ran1.c` from Numerical Recipes in C are required
  and are not freely redistributable. The publicly supplied source directory
  therefore is not a complete build source package.
- This checkout does not redistribute the ECGSYN executable or those source
  files. The existing wrapper invokes a separately obtained executable.
  See the [SimECG-M setup instructions](src/prep/SimECG-M/README.md) for its
  upstream download URL and SHA-256. No claim is made that the repository's
  own license covers ECGSYN or the Numerical Recipes files.
