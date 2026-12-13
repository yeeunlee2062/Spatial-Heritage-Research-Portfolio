# Limitations

**Synthetic data**

- Every scan is synthetic. The scans were sampled from a model, with independent Gaussian noise and simple azimuth-band occlusion.
- No real scanner was simulated: there is no range-dependent or angle-dependent noise, no mixed pixels and no intensity.
- The results describe the method on this geometry. They do not describe the Magoksa pagoda or a terrestrial laser scanner.

**Reference geometry**

- The geometry is the presentation model of the Magoksa twin. That model was built from report dimensions with schematic joints, not from a scan.
- Stones are face-piece records. Whether two records are one physical stone is not established ([data/element_id_crosswalk.csv](../data/element_id_crosswalk.csv)).

**Known element identities.** The element masks come from the model, so the benchmark assumes perfect segmentation. Stable controls are also known (an oracle), and the all-points mask shows what happens without that knowledge.

**Change model.** Changes are rigid shifts of whole elements, plus one local recess in B2. Real deterioration, such as granular loss, flaking or crusts, is not modelled.

**Normal component only.** The estimate is the component of a shift along the element's normal. Motion along the face is not observed by it (B1), and a "not detected" decision never means "no change".

**Uncertainty model**

- The modelled uncertainty is about three times too small, and the nominal LoD95 is not valid here (validation report, section 3).
- The calibrated factor k rests on 120 pilot pairs pooled over three noise levels. It is conservative at low noise and permissive at 5 mm.
- The systematic residual tilt that drives much of the error has been characterised but not explained.

**Not converged.** 6.5 % of test registrations stopped at the iteration limit. They were kept as they were, so the reported errors include them.

**One configuration of the estimator.** The settings for core spacing, normal radius and cylinder were fixed on the pilot split and not varied, except the radius in B2. No comparison with M3C2 as implemented in py4dgeo was run, so the estimator is called "M3C2-inspired" and not M3C2.

**Claim benchmark.** The claims and their corruptions were written by the same author as the rules, so the result is a specification test, not an evaluation on independent claims.

**Placeholder namespace.** The ontology namespace `https://w3id.org/tse-u/ns#` is not registered and does not resolve.
