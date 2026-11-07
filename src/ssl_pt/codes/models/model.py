from enum import Enum
from functools import partial
from argparse import Namespace
# from typing import Optional
# from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F
from timm.models.vision_transformer import Block

from codes.models.transformer import Transformer
from codes.models.ssl.mae import MaskedAutoencoder
from codes.models.ssl.simclr import SimCLR

class ArchName(Enum):

    TRANSFORMER = "transformer"
    TRANSFORMER_REGISTER = "transformer_register"

class ModelName(Enum):

    MAE = "mae"
    SIMCLR = "simclr"

class ModelFactory:

    @staticmethod
    def create_clf_model(params: Namespace) -> nn.Module:
        backbone = ModelFactory.create_backbone(params)

        if params.clf_mode == "logistic_regression":
            if params.architecture in [ArchName.TRANSFORMER.value, ArchName.TRANSFORMER_REGISTER.value]:
                seqlen = int(params.max_duration * params.target_freq)
                backbone.set_embed_module(
                    ChunkEmbed(
                        seqlen,
                        params.chunk_len,
                        params.num_lead,
                        params.emb_dim
                ))
            return Classifier(backbone, params.emb_dim)
        else:
            return Predictor(
                params,
                backbone,
                ModelFactory.create_head(params),
            )

    @staticmethod
    def create_backbone(params: Namespace) -> nn.Module:
        if params.architecture in [ArchName.TRANSFORMER.value, ArchName.TRANSFORMER_REGISTER.value]:
            seqlen = int(params.max_duration*params.target_freq)

            return Transformer(
                Block,
                seqlen,
                chunk_size=params.chunk_len,
                in_channels=params.num_lead,
                emb_dim=params.emb_dim, 
                depth=params.depth, 
                num_heads=params.heads, 
                mlp_ratio=params.mlp_ratio,
                norm_layer=partial(nn.LayerNorm, eps=1e-6),
            )

        else:
            raise ValueError(f"Unknown architecture name: {params.architecture}")

    @staticmethod
    def create_ssl_model(params: Namespace) -> nn.Module:
        if params.ssl == ModelName.MAE.value:
            seqlen = int(params.max_duration*params.target_freq)
            if params.architecture in [ArchName.TRANSFORMER.value, ArchName.TRANSFORMER_REGISTER.value]:

                return MaskedAutoencoder(
                    Block=Block,
                    seqlen=seqlen, 
                    chunk_size=params.chunk_len,
                    in_channels=params.num_lead,
                    emb_dim=params.emb_dim, 
                    depth=params.depth, 
                    num_heads=params.heads,
                    decoder_emb_dim=params.dec_emb_dim, 
                    decoder_depth=params.dec_depth, 
                    decoder_num_heads=params.dec_heads,
                    mlp_ratio=params.mlp_ratio, 
                    norm_layer=partial(nn.LayerNorm, eps=1e-6), 
                )
            else:
                raise NotImplementedError(f"Unknown architecture: {params.architecture}")

        elif params.ssl == ModelName.SIMCLR.value:
            backbone = ModelFactory.create_backbone(params)
            if params.architecture in [ArchName.TRANSFORMER.value, ArchName.TRANSFORMER_REGISTER.value]:
                seqlen = int(params.max_duration * params.target_freq)
                backbone_out_dim = params.emb_dim
                assert params.token_selection is not None and params.use_cls_token
            else:
                backbone_out_dim = params.backbone_out_dim
            
            return SimCLR(
                backbone, 
                backbone_out_dim,
                params.projection_dim,
                params.temperature,
                params.token_selection
            )
        else:
            raise ValueError(f"Unknown SSL model name: {params.ssl}")

    @staticmethod
    def create_head(params: Namespace) -> nn.Module:
        return HeadModule(
            params.backbone_out_dim, params.head_dim, params.n_head_layer)

class Classifier(nn.Module):
    def __init__(self, backbone: nn.Module, emb_dim: int):
        super().__init__()
        self.backbone = backbone
        self.fc = nn.Linear(emb_dim, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = self.backbone(x)
        # temp solution
        if h.dim() == 3:
            h = h[:, 0]
        return self.fc(h)

class Predictor(nn.Module):
    def __init__(
        self, 
        params,
        backbone: nn.Module,
        head: nn.Module
    ):
        super().__init__()
        self.backbone = backbone
        self.head = head
        self.is_mae = params.ssl == ModelName.MAE

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.is_mae:
            h, _, _ = self.backbone.forward_encoder(x, mask_ratio=0)
            h = self._select_features(h)
            h = self.fc(h)
        else:
            h = self.backbone(x)
        return self.head(h)

    def _select_features(self, h: torch.Tensor) -> torch.Tensor:
        if self.select_type == SelectType.CLS_TOKEN:
            return h[:, 0]
        elif self.select_type == SelectType.MEAN:
            return torch.mean(h, dim=1)
        else:
            raise ValueError(f"Unknown select type: {self.select_type}")

class HeadModule(nn.Module):
    def __init__(self, in_dim: int, head_dim: int, n_head_layer: int):
        super().__init__()
        self.layers = nn.ModuleList()
        if n_head_layer == 0:
            head_dim = in_dim
        else:
            self.layers.append(self._create_layer(in_dim, head_dim))        
            for _ in range(n_head_layer - 1):
                self.layers.append(self._create_layer(head_dim, head_dim))
        
        self.fc_final = nn.Linear(head_dim, 1)

    def _create_layer(self, in_dim: int, out_dim: int) -> nn.Sequential:
        return nn.Sequential(
            nn.Linear(in_dim, out_dim),
            nn.ReLU(),
            nn.Dropout(0.25),
            nn.LayerNorm(out_dim)
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        for layer in self.layers:
            x = layer(x)
        return self.fc_final(x)

def prepare_model(params: Namespace, load_ssl: bool) -> nn.Module:
    if load_ssl:
        return ModelFactory.create_ssl_model(params)
    else:
        return ModelFactory.create_clf_model(params)
