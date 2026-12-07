# Units and Propagated Uncertainty

Use for physical calculations, unit conversions or derived measurement results. Audit the actual model and source implementation; do not impose a metrology budget on every ML metric or change the approved statistical procedure during an audit.

## Follow the quantity through the calculation

- Track input units, conversion scale, formula, aggregation and output units. Check dimensions and a relevant physical scale: dimensional consistency alone does not catch an implausible magnitude.
- Distinguish percentages from percentage-point changes, absolute temperatures from temperature differences, and logarithmic values from linear quantities. Conversions requiring a physical context must use the stated model rather than a bare scale factor.
- Inspect where code removes units or extracts magnitudes; the target unit must stay explicit. Use the project's existing unit-aware tools or a transparent recomputation when sufficient; a new package is not required merely to audit a conversion.

## Check what the uncertainty represents

- Separate measurement propagation from variability across observations, data splits or initializations. Identify whether a reported interval or `±` means SD, SE, confidence, credible, prediction, standard or expanded uncertainty, and check the claimed level/factor where applicable.
- For derived measurements, trace the actual input estimates, uncertainty sources and measurement model. Preserve known covariance, shared calibration terms and fitted-parameter correlations through transformations; rebuilding correlated inputs as independent value/error pairs can change the answer. Do not invent correlations or missing uncertainty components.
- Check whether the propagation method is appropriate for the model's nonlinearity and distributional assumptions. A Monte Carlo output does not establish that its input distributions are justified. Round the reported value and uncertainty consistently after calculation rather than discarding precision in intermediate steps.
- Do not add invented error bars to a deterministic value. When required uncertainty cannot be reconstructed, identify the missing source or assumption and the affected claim instead of supplying a default interval.

Record the audit evidence and smallest repair in the existing numerical-audit section of `docs/11_pre_submission_audit.md`. Computations and local outputs stay in the project. Reuse the approved analysis code and available dependencies; a dedicated propagation tool is optional when the real calculation needs it. Preserve the audit's read-only role toward manuscript and scientific sources unless a separate correction is authorized.
