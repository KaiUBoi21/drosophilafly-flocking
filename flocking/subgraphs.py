"""Split the connectome into Vision, Brain and Trunk neurons (decisions of 2026-11-27, see paper/paperprogresstrack.md).

Vision: optic lobe (including photoreceptors) plus visual projection and visual centrifugal neurons.
Brain:  central brain (intrinsic, sensory, motor, endocrine, efferent) plus descending neurons.
Trunk:  ventral nerve cord plus ascending neurons.
none:   unlabelled, gut (ENS) and anything else; never damaged and never read.

A connection belongs to the region of its SENDING (presynaptic) neuron.
"""
from pathlib import Path
import numpy as np
import pyarrow.feather as feather

GRAPH = Path(__file__).resolve().parents[2]/'flyhard'/'data'/'graph-traced-v1'
VISION = {'ol_sensory', 'ol_intrinsic', 'visual_projection', 'visual_projection_tbc', 'visual_centrifugal'}
BRAIN = {'cb_intrinsic', 'cb_sensory', 'cb_sensory_tbc', 'cb_motor', 'cb_endocrine', 'cb_efferent',
         'descending_neuron', 'sensory_descending', 'efferent_descending'}
TRUNK = {'vnc_intrinsic', 'vnc_sensory', 'vnc_sensory_tbc', 'vnc_motor', 'vnc_efferent', 'vnc_endocrine',
         'ascending_neuron', 'sensory_ascending', 'sensory_ascending_tbc', 'efferent_ascending'}


def superclasses():
    return np.asarray(feather.read_table(GRAPH/'nodes.feather')['superclass'].fill_null('').to_pylist())


def regions(classes=None):
    """Array of 'vision' / 'brain' / 'trunk' / 'none', one per neuron."""
    c = superclasses() if classes is None else np.asarray(classes)
    out = np.full(len(c), 'none', dtype='<U6')
    for name, group in (('vision', VISION), ('brain', BRAIN), ('trunk', TRUNK)):
        out[np.isin(c, sorted(group))] = name
    return out
