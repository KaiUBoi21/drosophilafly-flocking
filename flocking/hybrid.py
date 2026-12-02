"""HYBRID student (clearly not a pure fly brain): a small trainable convolutional front-end in front of the
frozen connectome, plus a trainable per-motor-neuron readout gain. Connectome wiring and edge gains stay frozen.

The front-end sees the contrast image and its change since the previous decision and returns a corrected
contrast image (identity + learned residual), which is mapped onto the photoreceptors exactly as in FlockPolicy.
The previous frame is kept inside the policy and reset whenever the brain state is all zeros (start of a sequence).
"""
import torch
from torch import nn
from .brain import FlockPolicy, build_policy
from .world import IMAGE_H, SKY, FLOOR, FLY


class HybridPolicy(FlockPolicy):
    def __init__(self, *args, channels=8, **kwargs):
        super().__init__(*args, **kwargs)
        self.frontend = nn.Sequential(nn.Conv2d(2, channels, 5, padding=2), nn.ReLU(), nn.Conv2d(channels, 1, 5, padding=2))
        nn.init.zeros_(self.frontend[2].weight); nn.init.zeros_(self.frontend[2].bias)
        self._prev = None; self._fresh = None

    def drive_for(self, images):
        c = ((self.background - images.flatten(1))/(self.background - FLY)).clamp(0, 1)
        prev = self._prev if (self._prev is not None and self._prev.shape == c.shape) else c
        if self._fresh is not None:
            prev = torch.where(self._fresh, c, prev)
        x = torch.stack([c, c - prev], 1).reshape(len(c), 2, IMAGE_H, 64)
        self._prev = c.detach()
        feats = c + self.frontend(x).reshape(len(c), -1)
        drive = torch.zeros(self.core.n, len(images), device=images.device)
        drive[self.sensory_ids] = feats[:, self.feature_ids].T*self.input_signs[:, None]
        return drive

    def step_state(self, state, images, updates=4):
        self._fresh = (state.abs().amax() == 0)      # all-zero state = start of a sequence; no host sync
        return super().step_state(state, images, updates)


def build_hybrid(graph_mode='measured', seed=123, channels=8):
    h = build_policy(graph_mode, seed, eye='contrast', retina=True, uniform_signs=True, trainable_readout=True)
    h.__class__ = HybridPolicy
    h.frontend = nn.Sequential(nn.Conv2d(2, channels, 5, padding=2), nn.ReLU(), nn.Conv2d(channels, 1, 5, padding=2))
    nn.init.zeros_(h.frontend[2].weight); nn.init.zeros_(h.frontend[2].bias)
    h._prev = None; h._fresh = None
    for p in h.core.parameters():
        p.requires_grad_(False)
    return h


def attach_feature_readout(h, ids, mu, sd, w, ym, device):
    """Replace the motor-neuron readout by a linear readout on the listed neurons (fitted by ridge, then fine-tuned)."""
    h.register_buffer('feat_ids', torch.as_tensor(ids, dtype=torch.long, device=device))
    h.register_buffer('feat_mu', torch.as_tensor(mu, dtype=torch.float32, device=device))
    h.register_buffer('feat_sd', torch.as_tensor(sd, dtype=torch.float32, device=device))
    h.feat_w = nn.Parameter(torch.as_tensor(w, dtype=torch.float32, device=device))
    h.feat_b = nn.Parameter(torch.as_tensor(float(ym), dtype=torch.float32, device=device))
    h.__class__ = FeatureHybrid


class FeatureHybrid(HybridPolicy):
    def readout(self, state):
        from .brain import E
        z = (state[self.feat_ids].T - self.feat_mu)/self.feat_sd
        return E.MAX_STEER*(z @ self.feat_w + self.feat_b)
