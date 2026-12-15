# PRJEB88143 16S: community statistics

Rarefied to 38997 reads per sample (seed 42); 42 soils kept, 0 dropped for low depth. Bray-Curtis distances; 999 permutations.

## Within natural farming (mulch x Ghanjeevamrit, sequential terms)

| Term | df | R2 | F | p |
|---|---|---|---|---|
| mulch_t_ha | 2 | 0.070 | 1.17 | 0.173 |
| ghanjeevamrit_t_ha | 2 | 0.044 | 0.73 | 0.975 |
| mulch_t_ha:ghanjeevamrit_t_ha | 4 | 0.080 | 0.67 | 1.000 |

Dispersion (betadisper): mulch p = 0.334, Ghanjeevamrit p = 0.164.

## Natural vs conventional (confounded: fertiliser, brews and mulch differ together)

PERMANOVA pseudo-F = 11.86, p = 0.001; betadisper p = 0.235.

## Share of soil reads in input-borne ASVs (question 2)

| Group | mean | min | max |
|---|---|---|---|
| conventional | 0.100 | 0.086 | 0.115 |
| natural | 0.080 | 0.068 | 0.107 |

Sharing is not origin, and amplicons count relic DNA: read against the conventional baseline.
