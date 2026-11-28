# Release checklist / 公开发布前的清单

The PDFs are complete, compiled bilingual research drafts, but the following decisions belong to the authors.

- [x] Both manuscripts and the README credit Codex (OpenAI AI model) and name Xuanming Zhang as corresponding author. The manuscripts retain the research-draft designation.
- [ ] Complete and verify all four bibliographic records in both `.tex` files, including full author names, exact titles, publication or preprint dates, relevant theorem or conjecture numbers, and stable URLs/DOIs/arXiv IDs. The supplied notes do not contain the full references; no bibliographic data has been guessed and no external literature search was available.
- [ ] Review the new derived results: Lemma 4 (two-ended truncation), Corollary 5 (linear representative bound), Proposition 8 (fixed-length slack threshold), and Corollary 12 (excess refinement). These have proofs in both manuscripts. Check the derivations and attribution before release. The original gap-based verification script is preserved unchanged.
- [ ] Confirm the numerical tables against `verification/arms-run.txt`. The default route was fully rerun through delta 13. The original note reports the alternative `bands` route; it has not been fully rerun for this consolidation.
- [ ] Choose explicit reuse licenses with all coauthors/rightsholders. A possible choice is MIT for code and CC BY 4.0 for the text/PDF, but this is a suggestion, not a license grant. Add the appropriate license texts and scope declarations to the repository. No license has been selected on behalf of the authors.
- [x] Recompile the English and Chinese PDFs with the updated byline.
- [x] Create the public GitHub repository for the research draft.
- [ ] For a stable release, add a version tag and citation metadata. A DOI archive is optional.

## Editorial scope

The two provided research notes were consolidated into a single article in Chinese and English, with the same theorem numbering and main proof structure. The nonnegative binomial transform, fixed-length finiteness, and actual obstruction bounds are the central contributions; computation is separated into its own section. The earlier fixed-gap compression is retained as context and replaced in the main argument by a shorter proved boundary-cap lemma. The original small-slack verification and Newton-family certificate remain in the original script. The code for the supplementary cap check was added separately. No claim of solving the general Vatter conjecture, proving all length-seven hosts, or extending the certified range past delta 13 is made. The proposed linear bound on exceptional-arm weights remains an open question.
