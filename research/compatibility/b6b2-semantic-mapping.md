# B6-B2 Complete 115-position semantic mapping

This table is the B6-B2 engineering mapping generated from the frozen
b6a-115-feature-compatibility-matrix.json and the current
ingestion/packet_feature_adapter.py. It does not alter the frozen schema.

Disposition rules:

- VERIFIED_PRIMITIVE means the operation is reproducible against the pinned
  AfterImage primitive, not that the 2018 N-BaIoT extractor is proven identical.
- INFERRED_H_FAMILY means the H positions are present in the frozen schema and
  described by UCI/the paper, but the exact 2018 extractor path is not pinned.
- UNRESOLVED is the HH/HpHp header std versus returned variance ambiguity.
- Every adapter result remains ENGINEERING_UNQUALIFIED; no row authorizes
  frozen-model inference.

| Index | Frozen feature | Family | Lambda | State/key | Direction | Existing evidence | B6-B2 disposition | Current adapter |
| ---: | --- | --- | ---: | --- | --- | --- | --- | --- |
| 000 | `MI_dir_L5_weight` | MI_dir | 5 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 001 | `MI_dir_L5_mean` | MI_dir | 5 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 002 | `MI_dir_L5_variance` | MI_dir | 5 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 003 | `MI_dir_L3_weight` | MI_dir | 3 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 004 | `MI_dir_L3_mean` | MI_dir | 3 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 005 | `MI_dir_L3_variance` | MI_dir | 3 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 006 | `MI_dir_L1_weight` | MI_dir | 1 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 007 | `MI_dir_L1_mean` | MI_dir | 1 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 008 | `MI_dir_L1_variance` | MI_dir | 1 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 009 | `MI_dir_L0.1_weight` | MI_dir | 0.1 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 010 | `MI_dir_L0.1_mean` | MI_dir | 0.1 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 011 | `MI_dir_L0.1_variance` | MI_dir | 0.1 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 012 | `MI_dir_L0.01_weight` | MI_dir | 0.01 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 013 | `MI_dir_L0.01_mean` | MI_dir | 0.01 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 014 | `MI_dir_L0.01_variance` | MI_dir | 0.01 | `str(srcMAC) + str(srcIP)` | outbound_from_mac_ip | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 015 | `H_L5_weight` | H | 5 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 016 | `H_L5_mean` | H | 5 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 017 | `H_L5_variance` | H | 5 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 018 | `H_L3_weight` | H | 3 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 019 | `H_L3_mean` | H | 3 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 020 | `H_L3_variance` | H | 3 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 021 | `H_L1_weight` | H | 1 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 022 | `H_L1_mean` | H | 1 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 023 | `H_L1_variance` | H | 1 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 024 | `H_L0.1_weight` | H | 0.1 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 025 | `H_L0.1_mean` | H | 0.1 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 026 | `H_L0.1_variance` | H | 0.1 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 027 | `H_L0.01_weight` | H | 0.01 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 028 | `H_L0.01_mean` | H | 0.01 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 029 | `H_L0.01_variance` | H | 0.01 | `str(srcIP)` | outbound_from_host_ip | INFERRED_FROM_SCHEMA_AND_REFERENCE | INFERRED_H_FAMILY | engineering-only adapter |
| 030 | `HH_L5_weight` | HH | 5 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 031 | `HH_L5_mean` | HH | 5 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 032 | `HH_L5_std` | HH | 5 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 033 | `HH_L5_magnitude` | HH | 5 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 034 | `HH_L5_radius` | HH | 5 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 035 | `HH_L5_covariance` | HH | 5 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 036 | `HH_L5_pcc` | HH | 5 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 037 | `HH_L3_weight` | HH | 3 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 038 | `HH_L3_mean` | HH | 3 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 039 | `HH_L3_std` | HH | 3 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 040 | `HH_L3_magnitude` | HH | 3 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 041 | `HH_L3_radius` | HH | 3 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 042 | `HH_L3_covariance` | HH | 3 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 043 | `HH_L3_pcc` | HH | 3 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 044 | `HH_L1_weight` | HH | 1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 045 | `HH_L1_mean` | HH | 1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 046 | `HH_L1_std` | HH | 1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 047 | `HH_L1_magnitude` | HH | 1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 048 | `HH_L1_radius` | HH | 1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 049 | `HH_L1_covariance` | HH | 1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 050 | `HH_L1_pcc` | HH | 1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 051 | `HH_L0.1_weight` | HH | 0.1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 052 | `HH_L0.1_mean` | HH | 0.1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 053 | `HH_L0.1_std` | HH | 0.1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 054 | `HH_L0.1_magnitude` | HH | 0.1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 055 | `HH_L0.1_radius` | HH | 0.1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 056 | `HH_L0.1_covariance` | HH | 0.1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 057 | `HH_L0.1_pcc` | HH | 0.1 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 058 | `HH_L0.01_weight` | HH | 0.01 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 059 | `HH_L0.01_mean` | HH | 0.01 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 060 | `HH_L0.01_std` | HH | 0.01 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 061 | `HH_L0.01_magnitude` | HH | 0.01 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 062 | `HH_L0.01_radius` | HH | 0.01 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 063 | `HH_L0.01_covariance` | HH | 0.01 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 064 | `HH_L0.01_pcc` | HH | 0.01 | `src=str(srcIP), dst=str(dstIP)` | directional_host_pair | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 065 | `HH_jit_L5_weight` | HH_jit | 5 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 066 | `HH_jit_L5_mean` | HH_jit | 5 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 067 | `HH_jit_L5_variance` | HH_jit | 5 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 068 | `HH_jit_L3_weight` | HH_jit | 3 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 069 | `HH_jit_L3_mean` | HH_jit | 3 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 070 | `HH_jit_L3_variance` | HH_jit | 3 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 071 | `HH_jit_L1_weight` | HH_jit | 1 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 072 | `HH_jit_L1_mean` | HH_jit | 1 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 073 | `HH_jit_L1_variance` | HH_jit | 1 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 074 | `HH_jit_L0.1_weight` | HH_jit | 0.1 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 075 | `HH_jit_L0.1_mean` | HH_jit | 0.1 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 076 | `HH_jit_L0.1_variance` | HH_jit | 0.1 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 077 | `HH_jit_L0.01_weight` | HH_jit | 0.01 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 078 | `HH_jit_L0.01_mean` | HH_jit | 0.01 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 079 | `HH_jit_L0.01_variance` | HH_jit | 0.01 | `str(srcIP) + str(dstIP)` | directional_host_pair_jitter | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 080 | `HpHp_L5_weight` | HpHp | 5 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 081 | `HpHp_L5_mean` | HpHp | 5 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 082 | `HpHp_L5_std` | HpHp | 5 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 083 | `HpHp_L5_magnitude` | HpHp | 5 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 084 | `HpHp_L5_radius` | HpHp | 5 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 085 | `HpHp_L5_covariance` | HpHp | 5 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 086 | `HpHp_L5_pcc` | HpHp | 5 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 087 | `HpHp_L3_weight` | HpHp | 3 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 088 | `HpHp_L3_mean` | HpHp | 3 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 089 | `HpHp_L3_std` | HpHp | 3 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 090 | `HpHp_L3_magnitude` | HpHp | 3 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 091 | `HpHp_L3_radius` | HpHp | 3 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 092 | `HpHp_L3_covariance` | HpHp | 3 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 093 | `HpHp_L3_pcc` | HpHp | 3 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 094 | `HpHp_L1_weight` | HpHp | 1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 095 | `HpHp_L1_mean` | HpHp | 1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 096 | `HpHp_L1_std` | HpHp | 1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 097 | `HpHp_L1_magnitude` | HpHp | 1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 098 | `HpHp_L1_radius` | HpHp | 1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 099 | `HpHp_L1_covariance` | HpHp | 1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 100 | `HpHp_L1_pcc` | HpHp | 1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 101 | `HpHp_L0.1_weight` | HpHp | 0.1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 102 | `HpHp_L0.1_mean` | HpHp | 0.1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 103 | `HpHp_L0.1_std` | HpHp | 0.1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 104 | `HpHp_L0.1_magnitude` | HpHp | 0.1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 105 | `HpHp_L0.1_radius` | HpHp | 0.1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 106 | `HpHp_L0.1_covariance` | HpHp | 0.1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 107 | `HpHp_L0.1_pcc` | HpHp | 0.1 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 108 | `HpHp_L0.01_weight` | HpHp | 0.01 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 109 | `HpHp_L0.01_mean` | HpHp | 0.01 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 110 | `HpHp_L0.01_std` | HpHp | 0.01 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | UNRESOLVED | UNRESOLVED | variance emitted under std header; engineering-only |
| 111 | `HpHp_L0.01_magnitude` | HpHp | 0.01 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 112 | `HpHp_L0.01_radius` | HpHp | 0.01 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 113 | `HpHp_L0.01_covariance` | HpHp | 0.01 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
| 114 | `HpHp_L0.01_pcc` | HpHp | 0.01 | `str(srcIP)+str(srcProtocol) / str(dstIP)+str(dstProtocol)` | directional_socket_or_arp_mac | VERIFIED_AFTERIMAGE_REFERENCE | VERIFIED_PRIMITIVE | engineering-only adapter |
