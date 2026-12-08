# B6-B2 extractor provenance dossier

## Finding

The exact extractor that generated the 2018 UCI N-BaIoT CSVs remains
unresolved. UCI publishes the dataset, schema and feature descriptions, but no
commit-pinned 2018 extractor. The public `ymirsky/Kitsune-py` implementation is
an authoritative AfterImage reference for its own commit, not proof that it is
the dataset-generation binary.

## Primary evidence

| Source | Exact identity | What it establishes | What it does not establish |
| --- | --- | --- | --- |
| UCI N-BaIoT record | DOI `10.24432/C5RC8J`, donated 2018-03-18; 7,062,606 rows; 115 variables | Dataset identity, 115-column schema, H/HH/HpHp/HH_jit descriptions, lambda labels, radius description | The source repository/version that generated each row |
| N-BaIoT paper | Meidan et al., 2018, arXiv `1805.03409` / IEEE Pervasive Computing | 115 snapshots, source IP/MAC-IP/channel/socket aggregation, five windows, online packet context | Exact implementation commit or std/variance serialization |
| Kitsune AfterImage | `ymirsky/Kitsune-py` commit `28a654b5813936380d264c0934136efda672174a`; raw SHA-256 `baff6a4e490ced5c56eafdba49421b46040f9fb1b3bf268a5030aeb5cefc3836` | Damped state equations, residual covariance, radius implementation, header/value behavior | N-BaIoT 2018 generation lineage |
| Kitsune netStat | `ymirsky/Kitsune-py` commit `f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0` | Current public key construction and H block commented out; current public path is 100 features | A valid 115-feature historical path |

Primary URLs: UCI dataset record
(`https://archive.ics.uci.edu/dataset/442/detection%2Bof%2Biot%2Bbotnet%2Battacks%2Bn%2Bbaiot`),
Kitsune repository (`https://github.com/ymirsky/Kitsune-py`),
`netStat.py` and `AfterImage.py` at the pinned commit.

## Semantic conclusions

1. The paper and UCI record support the five family scopes and five decay
   factors, but do not expose the hidden state database wiring used to serialize
   each CSV row.
2. The current public `netStat.py` comments out H while the frozen schema contains
   15 H positions. Re-enabling H is therefore an engineering hypothesis, not a
   provenance fact.
3. `AfterImage.allstats_1D()` returns variance while its header says `std`; the
   frozen HH/HpHp columns also say `std`. UCI prose calls the statistic “std” but
   does not provide a transform or generation code. This remains unresolved.
4. The pinned 2020 radius fix is later than the 2018 dataset; pre/post-fix
   radius lineage cannot be established from public artifacts.
5. Exact string concatenation keys, ARP MAC handling, timestamp ordering and
   decay are reproducible for the pinned reference, but their 2018 extraction
   version remains unverified.

## Qualification decision

**B6-B2 canonical qualification: NO-GO.** The complete comparison in
`b6b2-oracle-results.json` found 129 mismatches in 575 values, concentrated in
the H/HH state-wiring choice. The current strict profile remains fail-closed;
the engineering profile remains fixture/replay-only. A separately trained
live-lab detector would require its own approved feature contract and data
collection/evaluation protocol.
