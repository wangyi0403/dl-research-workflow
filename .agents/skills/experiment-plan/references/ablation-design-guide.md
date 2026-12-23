# Ablation and Intervention Design

Use a removal, replacement or controlled intervention when it can resolve a claim about a design choice. Not every module, parameter or paper requires an ablation, and a scoped empirical gain does not require a new mechanism claim.

## Define what can be learned

State the claim, favored explanation and credible rival, the intervention and their different predictions under the same conditions. A lower score after removing a component shows dependence under that intervention; it does not alone identify why the component helps.

Removal can also change capacity, optimization, inputs, compute or interfaces. Select a matched replacement, relevant control or additional readout when those changes leave the intended explanation unresolved. A joint removal can test an interaction; a single removal does not automatically isolate every causal effect.

Example: a physics penalty might help through generic regularization. Compare it with a matched penalty that removes the physical relation while preserving scale and optimization budget. Verify the control really breaks the relation and remains trainable. A failed control leaves the mechanism unresolved. If both improve similarly, report the gain without attributing it to the physical relation.

## Select a sufficient design

| Question | Possible comparison |
|---|---|
| Does this operation matter under the stated protocol? | Valid removal or a functionally defined control |
| Does the proposed form improve on a standard alternative? | Relevant replacement under a fair selection/resource budget |
| Do two components interact? | An appropriate joint/factorial comparison and interaction readout |
| Is the result sensitive to a parameter, sample size or workload? | A justified range covering the claimed operating regime |

These are options, not a required experimental battery. Do not interpret a numerical difference or an apparent non-additivity as identified synergy without the corresponding definition, design and uncertainty treatment.

## Freeze and report

In 05, record intervention, valid comparison, analysis unit, exact readout, uncertainty when applicable, cost and outcomes that change the decision. Preserve protocol deviations and failure conditions. Sample size, repetition and compute allocation follow that contract, without a universal significance requirement or percentage of GPU hours.

Run the smallest authorized set that can answer the question, then report both supporting and contrary evidence at its actual scope. If competing predictions coincide, retain only the performance or dependence claim the experiment can support. Do not demand a full ablation suite to repair a wording-only problem.
