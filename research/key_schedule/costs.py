"""Measured finite work, oracle costs and explicitly modeled data extrapolation."""

# Allow direct script execution and qualified package imports from any working directory.
import sys as _sys
from pathlib import Path as _Path
_REPO_ROOT = _Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in _sys.path:
    _sys.path.insert(0, str(_REPO_ROOT))
from research.common.layout import resolve as _relocate, command_arg as _command_arg
from fractions import Fraction
import gzip
import json
import math
from pathlib import Path
from research.common.structure_runtime import RESULTS, save_result

def load(name):return json.loads(gzip.decompress(_relocate(RESULTS / (name + '.json.gz')).read_bytes()))['data']
def calculate():
    samples=load('samples');longer=load('longer');hold=load('holdout');rec=load('recovery3-reduced');search=load('reduced-search');schedule=load('schedule');cubes=load('cubes')
    delta=Fraction(1,2)-Fraction(49155,131072);n=480;q=2*n
    # Real fixed-function samples are iid with replacement. Ideal permutation is coupled
    # to independent output blocks except input-orbit overlaps and output collisions.
    tail=2*math.exp(-n*float(delta)**2/2)
    overlap=Fraction(n*(n-1),1<<128);output_collision=Fraction(q*(q-1),1<<129)
    assert tail+float(overlap+output_collision)<.05
    return dict(grade='observed',grade_scope='measured costs and separate exact accounting/bounds',recovery3=dict(attack_pairs=3,block_queries=3,verification_queries=4,recovered_bits=192,meaning='three prefix subkeys, not master key',transcript_bytes=96,preprocessing_sbox_lookups=48,preprocessing_entries=16,online_nibble_lookups=16,median_python_seconds=rec['median_seconds'],additional_python_peak_bytes=rec['additional_python_peak_bytes_max']),
        strongest_distinguisher=dict(start=0,q=6,delta_L='0000000008000000',delta_R='0',output_mask_L='ffffffff00000000',output_mask_R='00000000ffffffff',model='external fixed-tweak6-round CPA; arbitrary fixed subkeys and uniform plaintext',certified_probability=['3/8','49155/131072'],holdout_pairs=hold['executed'],holdout_block_queries=hold['oracle_queries'],min_observed_rate=min(r['rate'] for r in hold['rows']),max_observed_rate=max(r['rate'] for r in hold['rows']),holdout_family=len(hold['rows']),
        modeled_small_test=dict(grade='certified_bound',grade_scope='statistical model bound, not an executed performance benchmark',pairs=n,block_queries=q,midpoint_threshold=(.5+float(Fraction(49155,131072)))/2,sum_type_I_type_II_upper=tail,ideal_permutation_input_overlap_upper=str(_command_arg(overlap)),ideal_permutation_output_collision_upper=str(_command_arg(output_collision)),assumption='independent uniform plaintext sampling for fixed real function; ideal uniform random permutation coupled on disjoint inputs/outputs; added collision errors included',false_positive_plus_false_negative_below=.05,preprocessing='public masks only; no key guesses',online_work='two mask-parity evaluations per pair; no internal state needed')),
        work=dict(five_round_holdout_pairs=samples['executed'],free_c_pairs=samples['normalized_only_pairs'],longer_discovery_units=sum(r['executed'] for r in longer['discovery']),longer_validation_units=sum(r['executed'] for r in longer['validation']),longer_holdout_units=hold['executed'],recovery_fixtures=rec['executed'],recovery_unique_C_oracle_queries=rec['unique_C_oracle_queries'],schedule_contexts=schedule['executed'],schedule_repeat_diagnostics=schedule['repeated_context_diagnostics'],cubes=cubes['executed'],cube_plaintexts=cubes['generated_plaintexts'],cube_prefix_observations=cubes['plaintext_prefix_observations']),
        longer_recovery=dict(results=[dict(q=r['q'],fixture=r['fixture'],result=r['result'],query_seconds=r['query_seconds'],peak_rss_bytes=r['process_peak_rss_bytes']) for r in search['rows']],query_seconds_sum=search['query_seconds_sum'],wall_seconds=search['wall_seconds'],residual_search_bits={'q4':64,'q5':128},full_search_executed=False,master_key_recovery=False),
        full24=dict(direct_attack='none established',direct_distinguisher='none established',probability_or_hull_security_bound='none',word_activity_lower_bound=16,E_active_word_lower_bound=6,bound_model='weak bijective activity relaxation; separate objectives, not jointly optimal; no probability conversion',round_gap_from_confirmed_distinguisher=18,gap_meaning='experimental round-count difference, not a proven security margin'),
        final_decision='design reconsideration grounds: exact4-dimensional G linear components produce a low-cost key-independent6-round distinguisher; preserve original core and results, no full24-round break or security approval')
if __name__=='__main__':
    data=calculate();save_result('costs',data);print(json.dumps(data['strongest_distinguisher']['modeled_small_test'],indent=2))
