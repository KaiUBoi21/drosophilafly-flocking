"""Connectome controllers: the fly brain from fly-self-driving driving flies in this world.

All flies share one set of weights; each fly has its own 165k-neuron state, carried
between decisions and never reset during a run. The brain reads the fly's 32x64
panorama and its steering readout (+-MAX_STEER, positive = left, as in the street
task) is mapped linearly to the world's turn command: full lock = hardest turn.
"""
import sys
from pathlib import Path
import numpy as np
import torch
import pyarrow.feather as feather

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'fly-self-driving'/'tasks'/'street'))
from train_street import StreetPolicy          # noqa: E402
import street_env as E                         # noqa: E402
from .world import IMAGE_H, SKY, FLOOR, FLY     # noqa: E402

GRAPH = ROOT/'flyhard'/'data'/'graph-traced-v1'
UPSTREAM_DAGGER = ROOT/'fly-self-driving'/'tasks'/'street'/'runs'/'upstream-dagger'/'checkpoint.pt'


class FlockPolicy(StreetPolicy):
    """Street connectome with a centred readout.

    In the arena, visual differences reaching the motor neurons are tiny (about 1e-8) and
    ride on a constant offset about as large as the signal itself (most of the view is
    plain floor and sky). The street calibration (scale to sd 0.5, floored at 1e-5) leaves
    steering at about zero. calibrate_sequences() instead measures the settled readout over
    running sequences and sets a frozen scale and a frozen offset. Neither is learned.

    eye='contrast' feeds each pixel's darkening relative to the plain background instead of
    its brightness: 0 for plain sky or floor, 1 for a solid fly (like photoreceptors adapted
    to the mean light level). A blank view then drives nothing. eye='raw' is the street input.
    """

    def __init__(self, *args, eye='contrast', feature_ids=None, uniform_signs=False, trainable_readout=False, **kwargs):
        super().__init__(*args, **kwargs)
        if trainable_readout:       # learnable per-motor-neuron gain on the calibrated random readout (starts at 1)
            self.decoder_gain = torch.nn.Parameter(torch.ones(1, len(self.motor_ids)))
        if uniform_signs:
            self.input_signs.fill_(1.0)
        if feature_ids is not None:
            self.feature_ids.copy_(torch.as_tensor(feature_ids, dtype=torch.long))
        self.register_buffer('readout_offset', torch.zeros(()))
        self.register_buffer('contrast_eye', torch.tensor(eye == 'contrast'))
        bg = np.where(np.arange(IMAGE_H)[:, None] < IMAGE_H//2, SKY, FLOOR)*np.ones((1, 64))
        self.register_buffer('background', torch.as_tensor(bg.ravel(), dtype=torch.float32))

    def drive_for(self, images):
        if not bool(self.contrast_eye):
            return super().drive_for(images)
        features = ((self.background - images.flatten(1))/(self.background - FLY)).clamp(0, 1)
        drive = torch.zeros(self.core.n, len(images), device=images.device)
        drive[self.sensory_ids] = features[:, self.feature_ids].T*self.input_signs[:, None]
        return drive

    def readout(self, state):
        dec = self.decoder*self.decoder_gain if hasattr(self, 'decoder_gain') else self.decoder
        raw = (state[self.motor_ids].T @ dec.T)[:, 0]
        return E.MAX_STEER*torch.tanh(raw - self.readout_offset)

    def calibrate_sequences(self, seqs, settle=20, until=60):
        """seqs [B, T, H, W]: run statefully, use decisions settle..until to set scale (sd 0.5) and offset."""
        with torch.no_grad():
            state = torch.zeros(self.core.n, len(seqs), device=seqs.device); raws = []
            for t in range(until):
                state = self.step_state(state, seqs[:, t].float())
                if t >= settle:
                    raws.append((state[self.motor_ids].T @ self.decoder.T)[:, 0])
            raw = torch.stack(raws)
            self.decoder.mul_(0.5/raw.std().clamp_min(1e-30))
            self.readout_offset.fill_(float(raw.mean()*0.5/raw.std().clamp_min(1e-30)))
        return {'raw_mean': float(raw.mean()), 'raw_sd': float(raw.std()), 'offset_scaled': float(self.readout_offset)}


def build_policy(graph_mode='measured', seed=123, flock=True, eye='contrast', retina=False, retina_flip=(False, False), uniform_signs=False, trainable_readout=False, graph=None):
    # graph: optional replacement connectome (rewired/damaged). The eye map below always comes from the real graph.
    graph = dict(np.load(GRAPH/'graph.npz')) if graph is None else graph
    if graph_mode == 'shuffled':
        graph['col'] = np.random.default_rng(20260910).permutation(len(graph['crow']) - 1)[graph['col']]
    classes = np.asarray(feather.read_table(GRAPH/'nodes.feather')['superclass'].fill_null('').to_pylist())
    ids = np.flatnonzero(classes == 'ol_sensory'), np.flatnonzero(classes == 'vnc_motor')
    if not flock:
        return StreetPolicy(graph, *ids, seed)
    feat = None
    if retina:
        from .retina import build_feature_ids
        fallback = np.random.default_rng(seed).integers(0, E.PIXELS if hasattr(E, 'PIXELS') else 2048, len(ids[0]))
        feat, _ = build_feature_ids(dict(np.load(GRAPH/'graph.npz')), GRAPH/'nodes.feather', ids[0], fallback, *retina_flip)
    return FlockPolicy(graph, *ids, seed, eye=eye, feature_ids=feat, uniform_signs=uniform_signs, trainable_readout=trainable_readout)


def load_policy(checkpoint, device='mps', graph_mode=None):
    ck = torch.load(checkpoint, map_location='cpu', weights_only=True); cfg = ck['config']
    assert cfg['model'] == 'connectome', cfg['model']
    flock = 'readout_offset' in ck['model']
    eye = 'contrast' if bool(ck['model'].get('contrast_eye', False)) else 'raw'
    policy = build_policy(graph_mode or cfg.get('graph_mode', 'measured'), cfg['seed'], flock=flock, eye=eye,
                          trainable_readout='decoder_gain' in ck['model'])   # feature_ids come from the checkpoint
    policy.load_state_dict(ck['model'], strict='contrast_eye' in ck['model'] or not flock)
    return policy.to(device).eval(), cfg


class ConnectomeDriver:
    """The trained street driver, unchanged, steering a fly."""
    uses_images = True

    def __init__(self, n, seed=0, checkpoint=UPSTREAM_DAGGER, device='mps', policy=None, name='street-driver'):
        self.device, self.name = device, name
        self.policy = policy if policy is not None else load_policy(checkpoint, device)[0]
        self.state = torch.zeros(self.policy.core.n, n, device=device)

    def __call__(self, world, images):
        with torch.no_grad():
            x = torch.as_tensor(images, device=self.device)
            self.state = self.policy.step_state(self.state, x)
            steer = self.policy.readout(self.state).cpu().numpy()
        return np.clip(steer/E.MAX_STEER, -1, 1)
