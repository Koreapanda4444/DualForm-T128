"""Explicit statistical units; screening thresholds are not power guarantees."""
import math
from fractions import Fraction
FAMILIES=dict(roundwise=192,differential=458752,linear=28672,chosen_tweak=28672,integral=57344)
IDEAL_FIXED_TWEAK_NULL=Fraction(1<<127,(1<<128)-1)

def screening_threshold(n,m,alpha=.05):return math.sqrt(math.log(2*m/alpha)/(2*n))

def units(kind):
    if kind=='roundwise':return dict(generated_pairs=16*65536,pair_round_observations=16*12*65536,cells=192)
    if kind=='differential':return dict(generated_pairs=128*4*4096,pair_round_observations=128*4*4096*7,cells=458752)
    if kind=='linear':return dict(generated_plaintexts=4*65536,plaintext_prefixes=4*65536*7,cells=28672)
    if kind=='chosen_tweak':return dict(generated_pairs=8*4*16384,pair_round_observations=8*4*16384*7,cells=28672)
    if kind=='integral':return dict(cubes=512,plaintexts=8192,plaintext_prefixes=57344,cube_round_observations=3584,cells=57344,cubes_per_cell=8)
    raise ValueError(kind)
