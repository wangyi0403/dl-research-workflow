# Study Design and Sample-Size Decisions

Read the relevant section when allocation, dependence, factor combinations or study size can change the decision. Reuse an adequate approved design; an ordinary ML comparison or fixed-data analysis does not automatically need a trial allocation or power calculation.

## Match the design to the question

- Distinguish sampling units, units assigned to conditions, observations and independent analysis units. Preserve pairing, nesting and repeated-measure structure in the planned analysis. More frames or training seeds do not create more independent subjects or sites.
- When controllable nuisance factors such as batch, site or run order could confound the comparison, consider blocking, stratification or randomized order and account for that structure in analysis. Record the actual allocation or schedule and its generating code/environment when used.
- For multiple manipulated factors, identify the main effects and interactions needed for the claim. Choose a full or fractional factorial, screening or other design only when it serves that question; check aliasing and confounding before interpreting interactions. One-factor-at-a-time comparisons do not identify an interaction by themselves.
- In observational or existing data, distinguish assignment from a random train/test split. Plan defensible adjustment, matching or restricted comparisons where appropriate; a random split does not turn an observational comparison into a randomized intervention.

## Justify scale when it matters

Choose the goal first: detecting an effect, estimating with useful precision, equivalence, noninferiority or sequential monitoring. Use a calculation that matches that goal and the planned analysis; do not impose a universal significance level, power target or seed count.

- For power or sample-size calculations, identify the independent units, allocation ratio, planned comparison, variability/dependence assumptions and multiplicity or attrition when relevant. Base effects on a scientifically important difference or a traceable prior estimate with uncertainty; examine plausible assumptions rather than inventing a favorable effect.
- For fixed data or a resource ceiling, assess achievable precision or a minimum detectable effect when informative. Separate feasibility from evidential adequacy: additional seeds can characterize initialization variability but cannot replace missing independent data.
- Use simulation when a credible data-generating model and the actual planned analysis are available and simpler approximations omit material structure. Check numerical failures and Monte Carlo error, and null error control for test-based power; simulation precision does not validate its scientific assumptions.
- After observing the results, interpret the effect estimate and its uncertainty. Do not use power computed from the observed effect as independent evidence that a study was adequate or a null effect was established.

## Repeated decisions and tasks

For an adaptive sequence, specify which outcomes stop, continue or invalidate the test before seeing them. For confirmatory decisions at several looks, justify error control under the dependence and stopping rule. Otherwise treat data-driven follow-ups as exploratory and reserve independent confirmation. Keep all looks, including failures.

For a fixed benchmark, keep tasks fixed and resample independent units within tasks when justified. Preserve matched pairs and shared clusters across tasks. Resample tasks only for a defensible task population. On a common scale, a prespecified interquartile mean can limit the influence of extremes. Specify the weighting and trimming unit. Show task-level effects alongside the summary, especially with few tasks or runs.

## Record and execute

Keep design choices, scale assumptions and the resulting decision in the existing `docs/05_experiment_plan.md` protocol. Put an executed allocation, calculation or simulation script and its output under the project's `experiments/` and `results/` boundaries; link them from 05. Do not create another plan or acceptance gate.

Reuse available project libraries. If specialist implementation is needed, select `statistical-analysis` for method guidance or `statsmodels` for supported model/power calculations when available; verify the relevant API, design assumptions and project dependencies before use. Skill availability alone does not establish that a Python package is installed. A missing assumption remains a specific planning gap, not a reason to fabricate a sample-size result.
