SQFI corrected publication figures
====================================

Five figures are supplied as 300-dpi PNG and vector PDF.

Figure 1: Audited C++ execution path. It explicitly distinguishes parsed
fields from temporal fields not mapped into the inspected internal query,
and records planner / adapter limitations. This is not a claim that all
MERIS application routes were audited.

Figure 2: SQFI operational scoring specification. G and C_scientific
are separate components feeding SQFI = G x C_scientific. This remains
a proposed operational specification, not a validated benchmark metric.

Figure 3: Difference plot (MERIS mean minus independent reference mean)
for the four controlled 2017 RAW/ADJUSTED x GOOD/ALL configurations.
Zero is exact agreement. MERIS returned the same mean for all four requests.

Figure 4: Temporal constraint test. The reference interval contains
9,538 observations; MERIS returns 44,475 without a temporal predicate.

Figure 5: Multi-variable test. The request included temperature and
salinity; MERIS returned temperature only. Independent reference confirms
salinity was present in the test data.

The plotted values are the verified targeted experiments, not a
representative benchmark. Use the PDF versions for LaTeX inclusion.
