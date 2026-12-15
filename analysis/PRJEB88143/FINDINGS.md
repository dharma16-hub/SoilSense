# PRJEB88143 16S: first findings (15 December 2026)

Re-analysis of the public 16S V3–V4 amplicons of PRJEB88143 (54 samples: 36 natural-farming
soils in a mulch × Ghanjeevamrit design, 6 conventional soils, 9 farm inputs, 3 NFS1 samples
whose role is unclear). Pipeline: Cutadapt and DADA2 1.38.0 on usegalaxy.eu, SILVA 138;
statistics by `stats_16S.py` (seed 42, 999 permutations). Every number below is in
`results/16S/`.

![Figure 1](results/16S/figure1.png)

## What the data show

1. **Mulch and Ghanjeevamrit doses did not detectably change community composition** within
   natural farming. Factorial PERMANOVA on Bray–Curtis (soils rarefied to 38,997 reads):
   mulch R² 0.070, p 0.173; Ghanjeevamrit R² 0.044, p 0.975; interaction R² 0.080, p 1.000.
   Dispersion did not differ either (betadisper p 0.334 and 0.164). Alpha diversity did not
   differ by dose (Kruskal–Wallis p 0.13 to 0.79 across observed ASVs, Shannon and Pielou).
2. **Natural-farming and conventional soils differ clearly in composition** (PERMANOVA
   pseudo-F 11.86, p 0.001), with similar dispersion (betadisper p 0.235), so the difference is
   a shift in centre rather than spread. Natural soils were more even (median Pielou 0.884 vs
   0.859, Mann–Whitney p 0.0003); richness and Shannon did not differ significantly
   (p 0.61 and 0.088).
3. **No sign that the inputs seed the soil.** ASVs found in the farm inputs made up a mean
   8.0% of reads in natural soils (6.8–10.7%) against 10.0% in conventional soils, which
   received no brews (8.6–11.5%).

## Limits

- Natural vs conventional is **confounded**: fertiliser, brews and mulch differ together, there
  are only 6 conventional soils, and the paper's site details are not yet checked. It shows a
  difference between systems, not what causes it.
- A null result on dose is not proof of no effect: with 4 soils per cell, small effects
  would be missed.
- Amplicons count relic DNA, and sharing an ASV is not proof of origin.
- DADA2's error model was fitted with its default function on NovaSeq binned qualities
  (`parameters.md`); a sensitivity check in R is still to do.
- Meaning of the CFS1/CFS4/NFS1 sample codes is still open; NFS1 is left out of the tests.

## What this means for SoilSense

The knowledgebase grades the evidence for mulch as B and for the brews as C. This dataset
gives no support for a dose effect of either on bacterial community composition, so it does
not raise those grades. It is one site and one season: one study, not a verdict.

## Next

ITS (fungi) after Christmas; read-tracking table; error-model sensitivity check; compare
with the paper's own reported results.
