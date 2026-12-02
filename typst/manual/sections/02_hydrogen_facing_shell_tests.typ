// Native Typst authority for Manual §10: hydrogen-facing shell tests, exact rational series (RC-031), and concentric shell wavelet D.E.C. ledger (RC-039).
#import "../preamble.typ": *

= Hydrogen-facing Shell Tests <manual:hydrogen-shell-tests>


#aod-paragraph[Setup and calculation card.]
The declared signed shell ladder generates exact zero-float D0 rational transition
differences and within-series ratios verified independently by reference-engine vectors
#raw("RC-031") (#raw("hydrogen_shell_exact_series.csv")) and #raw("RC-039")
(#raw("hydrogen_shell_dec_transitions.csv")) across the Lyman, Balmer, and Paschen
series before any external constant or scale enters. Carried wavelength, frequency, and
energy targets remain quarantined external O0 comparisons at
$B_(upright("ext")) = sans("Q")_(upright("ext"))$ sharing each series baseline; their
display precision is not a measurement uncertainty. Full experimental comparison still
requires a source adapter binding exact NIST-ASD / Hydrogen Handbook rows,
observed-versus-Ritz and air-versus-vacuum conventions, uncertainty semantics, and
shared-denominator covariance under #secref("manual:calculation-spine").


== Shared hydrogen-facing shell declaration <manual:hydrogen:scope>

#aod-noteblock("Scope")[This section declares a signed shell comparison ladder, derives its exact rational transition differences and series ratios in D0 arithmetic (#raw("RC-031"), #raw("RC-039")), and quarantines downstream NIST wavelength, frequency, and energy comparisons at $B_(upright("ext")) = sans("Q")_(upright("ext"))$.]

#aod-noteblock("Data-support class")[Hydrogen shell tests instantiate D0 exact shell-ratio fixtures (#raw("RC-031"), #raw("RC-039")), separated from O0 quarantined spectral observable-map comparisons. Error quantities are shell-ratio or spectral-map residuals.]

#aod-paragraph[Setup.]
Declare the hydrogen-facing shell scope and integer shell family:

#math.equation(block: true, numbering: none, $ bold(upright(a))_H tack.r (F_H ,R_H , partial R_H , omega_H ), wide B_H = ( partial F_H , omega_H ), wide S_n , med n in bb(Z)_(gt.eq 1) . $)

For the hydrogen-facing comparison records, declare the normalized signed shell-pressure ladder

#math.equation(block: true, numbering: none, $ hat(P)^D_(S_n) := - frac(1, n^2). $)

#aod-paragraph[Derivation.]
For any downward transition $n arrow.r m$ with $n > m$, the released normalized pressure magnitude is

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (n arrow.r m) := hat(P)^D_(S_n) - hat(P)^D_(S_m) = frac(1, m^2) - frac(1, n^2) > 0, $)

with signed state change $hat(P)^D_(S_m) - hat(P)^D_(S_n) = - Delta hat(P)^D (n arrow.r m)$.

#aod-boxed($ "Hydrogen shell tests use a declared signed comparison ladder." $)

#aod-noteblock("Remark")[The normalized ladder is a manual comparison choice. The main-note pressure definition remains $p^D = C_3 rho^D_(omega)$.]

#aod-noteblock("Presentation policy")[All A$Omega$ shell ratios in the spectral tables are exact rational D0 values (#raw("RC-031"), #raw("RC-039")). Decimal target ratios, wavelengths, frequencies, and percent errors are quarantined external presentation coordinates; a $z$-score is recorded only when a row carries an explicit uncertainty.]




#figure(
  kind: image, [
#include "../../lib/diagrams/hydrogen_shell_setup.typ"
  ],
  caption: [Hydrogen-facing shell-cycle ladder. The released shell-pressure magnitude is calculated before measured wavelengths and external energy-coordinate comparisons are attached.],
) <fig:manual-hydrogen-shell-setup>



== Shell-radius comparison <manual:hydrogen:radii>

#aod-paragraph[Specialization.]
The shell-radius geometry comparison records the standard quadratic shell scaling

#math.equation(block: true, numbering: none, $ frac(r_n, r_1) = n^2 . $)


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_radii_live.csv",
  columns: (auto, auto, auto, auto),
  align: (center, center, center, center),
  size: 8.5pt,
  headers: (
    [Shell], [A$Omega$ shell], [Ratio target], [Status],
  ),
  cells: (
    "n",
    "shell",
    "r_n_over_r1",
    "status",
  ),
)
  ],
  caption: [Hydrogen-facing shell-radius ratios (live from #raw("hydrogen_shell_radii_live.csv")).],
) <tab:manual-hydrogen-shell-radii>


== Shell-pressure table <manual:hydrogen:pressure-table>

#aod-paragraph[Specialization (#raw("RC-031")).]
Balmer comparison records fix destination shell $S_2$ ($m = 2$). The exact D0 released-pressure
magnitudes and baseline ratios against $3 arrow.r 2$ (verified in zero-float rational
arithmetic by #raw("RC-031"), #raw("hydrogen_shell_exact_series.csv")) are

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (n arrow.r 2) = frac(1, 2^2) - frac(1, n^2), wide cal(R)_(n arrow.r 2) = frac(Delta hat(P)^D (n arrow.r 2), Delta hat(P)^D (3 arrow.r 2)). $)



#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv",
  filter-col: "series",
  filter-values: ("Balmer",),
  columns: (auto, auto, auto, auto, auto, auto),
  align: (center, center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$Delta hat(P)^D$], [A$Omega$ ratio], [Target ratio], [Error [%]],
  ),
  cells: (
    "line",
    "transition",
    (kind: "rat", col: "delta_P_hat"),
    (kind: "rat", col: "R_AO_exact"),
    "R_target_8dp",
    (kind: "minus", col: "signed_pct_error_6dp"),
  ),
)
  ],
  caption: [Hydrogen-facing Balmer released-pressure ratios. Targets are ratio comparisons against cited Balmer wavelengths (live from #raw("hydrogen_shell_series_with_limits_live.csv")).],
) <tab:manual-hydrogen-pressure-ratios>



== Shell-energy transitions <manual:hydrogen:energy-transitions>

#aod-paragraph[Quarantined external map.]
Measured frequency and energy coordinates enter strictly downstream under the quarantine
of #appref("manual:external-comparison"). Given a cited vacuum wavelength $lambda$,

#math.equation(block: true, numbering: none, $ f = frac(c, lambda), wide E = h_(upright("ext")) f. $)


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_balmer_qext_targets_live.csv",
  columns: (auto, auto, auto, auto, auto),
  align: (center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$lambda_(upright("vac"))$ [nm]], [$f$ [Hz]], [$E$ [eV]],
  ),
  cells: (
    "line",
    "transition",
    "lambda_vac_nm",
    "freq_Hz_sci",
    "energy_eV_8dp",
  ),
)
  ],
  caption: [Hydrogen Balmer comparison targets. Wavelength records follow the NIST Atomic Spectra Database target convention (live from #raw("hydrogen_balmer_qext_targets_live.csv")).],
) <tab:manual-hydrogen-balmer-targets>


== Hydrogen spectral-series extension <manual:hydrogen:spectral-extension>

#aod-noteblock("Choice")[The Lyman and Paschen records use the same normalized shell-pressure ladder as the Balmer records. The destination shell $S_m$ is declared before each transition table; exact D0 ratio evaluation precedes any quarantined wavelength, frequency, or energy export.]

#aod-paragraph[Derivation.]
For a fixed destination shell $S_m$ and downward transition $n arrow.r m$ ($n > m$),
define the exact D0 A$Omega$-internal series ratio $R_(upright("series")) (n arrow.r m) = cal(R)_(n arrow.r m, AO) gt.eq 1$
and its reciprocal baseline-wavelength ratio $lambda_n slash lambda_(m + 1) = 1 slash R_(upright("series")) lt.eq 1$:

#math.equation(block: true, numbering: none, $ R_(upright("series")) (n arrow.r m) = cal(R)_(n arrow.r m, AO) = frac(Delta hat(P)^D (n arrow.r m), Delta hat(P)^D ((m + 1) arrow.r m)) gt.eq 1, wide frac(lambda_n, lambda_(m + 1)) = frac(1, R_(upright("series")) (n arrow.r m)) lt.eq 1. $)

Against quarantined wavelength targets at $B_(upright("ext")) = sans("Q")_(upright("ext"))$,
the inverse-wavelength target ratio is

#math.equation(block: true, numbering: none, $ cal(R)^(lambda ,upright("tar"))_(n arrow.r m) = frac(lambda_((m + 1) arrow.r m), lambda_(n arrow.r m)). $)

Thus the A$Omega$-internal pressure ratio $R_(upright("series")) = cal(R)_(n arrow.r m, AO) gt.eq 1$
compares directly against the measured inverse-wavelength ratio
$cal(R)^(lambda ,upright("tar"))_(n arrow.r m)$, while its reciprocal
$lambda_n slash lambda_(m + 1) = 1 slash R_(upright("series")) lt.eq 1$ records the
dimensionless wavelength contraction across the wavelet D.E.C. ledger below.
External frequency-coordinate and energy export remain downstream. The reference engine
(#raw("manual/data/boundary_sadar/hydrogen_shell_exact_series.csv"), vector
#raw("RC-031")) evaluates all Lyman ($m = 1$), Balmer ($m = 2$), and Paschen ($m = 3$)
transitions in reduced exact rational arithmetic prior to quarantined NIST-ASD
wavelength comparison.


=== Lyman series <manual:hydrogen:lyman>

For Lyman records, the destination shell is $S_1$. The baseline is $2 arrow.r 1$, with

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (2 arrow.r 1) = 1 - frac(1, 4) = frac(3, 4). $)



#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv",
  filter-col: "series",
  filter-values: ("Lyman",),
  columns: (auto, auto, auto, auto, auto, auto, auto),
  align: (center, center, center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$Delta hat(P)^D$], [A$Omega$ ratio], [$lambda_(upright("vac"))$ [nm]], [Target ratio], [Error [%]],
  ),
  cells: (
    "line",
    "transition",
    (kind: "rat", col: "delta_P_hat"),
    (kind: "rat", col: "R_AO_exact"),
    "lambda_nm",
    "R_target_8dp",
    (kind: "minus", col: "signed_pct_error_6dp"),
  ),
)
  ],
  caption: [Hydrogen Lyman released-pressure ratio audit. Vacuum wavelength targets are downstream comparison records carried by the NIST-ASD target convention (live from #raw("hydrogen_shell_series_with_limits_live.csv")).],
) <tab:manual-hydrogen-lyman-ratios>



=== Paschen series <manual:hydrogen:paschen>

For Paschen records, the destination shell is $S_3$. Pa$alpha$, Pa$beta$, and Pa$epsilon$ carry the NIST Hydrogen Handbook air wavelengths. Pa$gamma$ and Pa$delta$ remain carried targets with source-row and medium bindings unverified. The baseline is $4 arrow.r 3$, with

#math.equation(block: true, numbering: none, $ Delta hat(P)^D (4 arrow.r 3) = frac(1, 9) - frac(1, 16) = frac(7, 144). $)



#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_series_with_limits_live.csv",
  filter-col: "series",
  filter-values: ("Paschen",),
  columns: (auto, auto, auto, auto, auto, auto, auto),
  align: (center, center, center, center, center, center, center),
  size: 8.5pt,
  headers: (
    [Line], [Transition], [$Delta hat(P)^D$], [A$Omega$ ratio], [$lambda_(upright("tar"))$ [nm]], [Target ratio], [Error [%]],
  ),
  cells: (
    "line",
    "transition",
    (kind: "rat", col: "delta_P_hat"),
    (kind: "rat", col: "R_AO_exact"),
    "lambda_nm",
    "R_target_8dp",
    (kind: "minus", col: "signed_pct_error_6dp"),
  ),
)
  ],
  caption: [Hydrogen Paschen released-pressure ratio audit. Wavelengths are carried comparison targets with the source-medium bindings declared in this subsection (live from #raw("hydrogen_shell_series_with_limits_live.csv")).],
) <tab:manual-hydrogen-paschen-ratios>



=== Series-ratio audit <manual:hydrogen:series-audit>

#aod-paragraph[Falsification.]
Retain one source identity for the shared denominator when propagating within-series
ratios. Air wavelengths require source-bound vacuum conversion or a declared
model-to-air observation map with refractive-index applicability and uncertainty;
$c slash lambda_(upright("air"))$ is not a vacuum frequency. Until those bindings are
supplied, the inverse-wavelength comparisons remain quarantined O0 carried-coordinate
diagnostics with physical uncertainty unresolved, strictly separated from the D0 exact
rational ratios of #raw("RC-031") and #raw("RC-039").

#aod-noteblock("Audit")[A spectral-series record carries the destination shell $S_m$, the exact D0 quantity $Delta hat(P)^D (n arrow.r m)$, and—inside $B_(upright("ext"))$—the inverse-wavelength ratio $lambda_((m + 1) arrow.r m) slash lambda_(n arrow.r m)$.]

#aod-provenance[#secref("subsec:shared-shell-path-declaration")\;
#appref("manual:external-comparison").]

#aod-literature-note[Hydrogen spectral-line targets: NIST Atomic Spectra Database #aod-cite("nist-asd")\; Paschen #aod-nowrap[Pa$alpha$], #aod-nowrap[Pa$beta$], #aod-nowrap[Pa$epsilon$] air rows: NIST Hydrogen Handbook #aod-cite("nist-hydrogen-handbook").]




== Error audit <manual:hydrogen:error-audit>

For a transition record $x$, record

#math.equation(block: true, numbering: none, $ Delta cal(R)_x = cal(R)_(x, AO) - cal(R)_x^(upright("tar")) , wide epsilon_x^(upright("sgn")) = 100 frac(Delta cal(R)_x, cal(R)_x^(upright("tar"))). $)

The ratio audits in #tabref("tab:manual-hydrogen-pressure-ratios"), #tabref("tab:manual-hydrogen-lyman-ratios") and #tabref("tab:manual-hydrogen-paschen-ratios") use this formula. Energy errors may be recorded only after the wavelength target and external conversion are declared.


== Audit hooks <manual:hydrogen:audit-hooks>


#aod-noteblock("Audit")[A hydrogen-facing shell record carries the released-pressure magnitude before external comparison, its ratio record, and the wavelength target with its declared source-medium binding.]


#aod-provenance[#secref("subsec:shared-shell-path-declaration")\;
#appref("manual:external-comparison")\;
#secref("manual:hydrogen:scope").]


#aod-literature-note[Hydrogen Balmer targets: NIST Atomic Spectra Database #aod-cite("nist-asd").]



== Five-boundary concentric shell transition and wavelet D.E.C. ledger <manual:hydrogen:dec-wavelet-transitions>

#aod-paragraph[Setup and engine verification (#raw("RC-039")).]
Declare the concentric shell-hierarchy boundary stack separating D0 exact rational shell
ratios from quarantined NIST-ASD wavelength targets:

#math.equation(block: true, numbering: none, $ B_(upright("core")) arrow.r B_(S_n) arrow.r B_(S_m) arrow.r B_(upright("sensor")) arrow.r B_(upright("ext")) = sans("Q")_(upright("ext")). $)

Vector #raw("RC-039") (#raw("dec_hydrogen_shell_wavelet_step")) is verified alongside
#raw("RC-031") by #raw("python3 -B -m manual.engine --sector boundary_sadar") and
#raw("aod-core --verify-vectors --check-zero-float") against
#raw("manual/data/boundary_sadar/hydrogen_shell_dec_transitions.csv"). It evaluates exact
dimensionless shell-step pressure differences $Delta hat(P)_(n arrow.r m) = 1 slash m^2 - 1 slash n^2$,
baseline-normalized series ratios
$R_(upright("series")) (n arrow.r m) = cal(R)_(n arrow.r m, AO) = Delta hat(P)_(n arrow.r m) slash Delta hat(P)_(m + 1 arrow.r m) gt.eq 1$
(with $6$-decimal display coordinates kept separate from exact rationals), and exact
reciprocal wavelength ratios
$lambda_n slash lambda_(m + 1) = 1 slash R_(upright("series")) lt.eq 1$ across Balmer
($m = 2$), Lyman ($m = 1$), and Paschen ($m = 3$) transitions strictly inside
$B_(upright("core")) arrow.r B_(upright("sensor"))$ without importing an external
Rydberg constant.


#figure(
  kind: image, [
#include "../../lib/figures/manual/hydrogen_shell_wavelet_atlas.typ"
  ],
  caption: [Concentric hydrogen shell boundaries $S_1 dots.h S_6$, outgoing Lyman/Balmer/Paschen wavelet packets across $B_(upright("sensor"))$, and exact within-series rational ratios (#raw("RC-039"), #raw("hydrogen_shell_dec_transitions.csv")).],
) <fig:manual-hydrogen-shell-wavelet-atlas>


#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/hydrogen_shell_dec_transitions.csv",
  columns: (1.40fr, 1.15fr, 1.45fr, 1.45fr, 1.45fr, 1.55fr, 1.55fr),
  align: (left, center, right, right, right, right, right),
  size: 8.5pt,
  inset: (x: 3.0pt, y: 3.2pt),
  headers: (
    [Series], [$n arrow.r m$], [$r_n slash r_1 = n^2$], [$Delta hat(P)_(n arrow.r m)$], [$R_(upright("series"))$ (exact)], [$R_(upright("series"))$ (6dp)], [$lambda_n slash lambda_(m + 1)$],
  ),
  cells: (
    "series",
    (kind: "arrow", left: "n", right: "m"),
    "r_n_over_r1",
    "delta_P_hat",
    "R_series_exact",
    "R_series_dec6",
    "lambda_over_base_exact",
  ),
)
  ],
  caption: [Engine-bound exact rational hydrogen shell-transition and wavelet series D.E.C. ledger (#raw("RC-039"), live from #raw("hydrogen_shell_dec_transitions.csv")).],
) <tab:manual-hydrogen-dec-transitions>


== Scale-invariant shell ladder and localized duon-wavelet atlas <manual:hydrogen:fractal-shell-wavelet-atlas>

#aod-paragraph[Scale-invariant D.E.C. evaluation (#raw("RC-046")).]
Across concentric fractal ranks $r in brace.l 0, 1, 2, 3 brace.r$, outward propagation is
represented in zero-float #raw("TritWord") / #raw("TritRatio") arithmetic without importing
external units into $B_(upright("core")) arrow.r B_(upright("sensor"))$. A non-backtracking
walk over the $64$ incident hypercube states $(v, upright("anc")) in V(Q_4) times brace.l 0, 1, 2, 3 brace.r$
transitions cleanly across all five Hamming shells $d_H in brace.l 0, 1, 2, 3, 4 brace.r$
with exact step-$4$ occupancy $(1 slash 9, 0, 2 slash 3, 0, 2 slash 9)$ reaching the antipode
with probability $2 slash 9$. Localized duon wavelet packets deduplicate overlapping closed
integer tick windows ($11 arrow.r 9$ active ticks across $[2, 5] union [4, 7] union [8, 10]$,
declared over inclusive discrete ticks as distinct from half-open $(u, v]$ cut windows in
Main) and preserve structural $0_H$ hinges in both #raw("open_duon") $(0_D , 0_H)$ and
#raw("seated_duad") $(+ 1, 0_H)$, while opposing-chiral wavelets cancel propagating net
current ($0$) and retain positive standing pressure ($P^D_p + P^D_p = 36$).

#aod-noteblock("Coord-0 chiral-flip gate")[At rank $r = 0$ under the Main count basis $a":"b":"c"::"L = upright("Tritrio")^a :: upright("Tetratrio")^b :: upright("Dimon")^c :: op("out")(L)$, canonical #raw("1:0:0::6") ($3":"3":"6$, $R D_p = 61$) couples to the outer #raw("1:2:6") shell ($R D_(12) = 9$) with counter-chiral beat ratio $61 slash (61 - 9) = 61 slash 52$, while inside fused #raw("1:1:0::6") (#raw("Fuse(3:3:6, 3:4:6)"), $R D_n = 137$, $R D_(upright("fuse")) = 99$) the internal $3":"4":"6$ versus $3":"3":"6$ contrast yields $137 slash (137 - 61) = 137 slash 76$, paired with the computed $50$-microslot $Q_4 times mu$ impedance rotor ($9 arrow.r 61$ yields $13$ endo / $37$ exo; $61 arrow.r 137$ yields $19$ visible / $31$ missing; $13 + 19 = 32 = |E(Q_4)|$). Malformed support strings lacking an even outer enclosure $L gt.eq 6$ (such as #raw("1:1:1")) or carrying an empty basis (#raw("0:0:0::6")) fail closed, while lawful Dimon-bearing forms such as #raw("1:0:1::6") remain admitted; external spin-multiplet calibration stays behind #raw("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP").]

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/fractal_shell_wavelet_atlas_live.csv",
  columns: (7fr, 22fr, 8fr, 34fr, 29fr),
  align: (center, left, center, left, left),
  size: 7.5pt,
  inset: (x: 2.6pt, y: 2.8pt),
  headers: (
    [Rank $r$], [Concentric domain], [Class], [Exact #raw("TritRatio") / integer observable], [Producer gate / boundary status],
  ),
  cells: (
    "rank",
    "domain",
    "support_class",
    "exact_observable",
    (kind: "raw-wrap", col: "producer_gate"),
  ),
)
  ],
  caption: [Scale-invariant concentric shell and localized duon-wavelet atlas across fractal ranks $r = 0..3$ (#raw("RC-046"), live from #raw("fractal_shell_wavelet_atlas_live.csv")).],
) <tab:manual-fractal-shell-wavelet-atlas>


== Coord-0 Protium, Deuterium, and Tritium cluster SADAR and quarantined maser comparison <manual:hydrogen:hdt-maser-cluster-sadar>

#aod-paragraph[Setup and count-basis cluster fusion (#raw("RC-049")).]
Generalizing the single-proton Coord-0 fixture above via #mainsection("main:subsec:cluster-sadar-scale-invariant"),
#mainequation("main:eq:cluster-sadar-balance"), #mainequation("main:eq:cluster-chiral-parity-split"),
and #mainequation("main:eq:cluster-core-shell-chiral-beat"), declare the full neutral
hydrogen-isotope family on shared even outer enclosure $L = 6$ ($sans("C")_6$, carrier
$1":"2":"6$ with $R D_(12) = 9$):
- *Protium ($1":"0":"1"::"6$):* one $3":"3$ Tritrio ($Pi = 30$) coupled to one outer
  $1":"2$ Dimon ($Pi_(upright("core")) = 30$, $R D_(upright("core")) = 61$, unpaired
  chiral parity $(1, 0, 1)$, counter-chiral beat $61 slash 52$, co-chiral beat
  $61 slash 70$, exact beat contrast $549 slash 1820$, $50$-microslot $Q_4 times mu$
  rotor $(13, 37)$ at $Delta R D = 52$).
- *Deuterium ($1":"1":"1"::"6$):* fused $3":"3 + 3":"4$ core ($Pi_(upright("core")) = 30 + 68 = 98$,
  $R D_(upright("fuse")) = 99$) coupled to one outer $1":"2$ Dimon (unpaired chiral
  parity $(1, 1, 1)$ — one unpaired Tritrio, one unpaired Tetratrio, one unpaired
  Dimon — yielding counter-chiral beat $11 slash 10$, co-chiral beat $11 slash 12$,
  exact beat contrast $11 slash 60$, and $50$-microslot rotor $(22, 28)$ at $Delta R D = 90$).
  Writing the explicit Dimon-bearing form $1":"1":"1"::"6$ cleanly separates the full
  neutral atom from the bare nuclear fusion witness $1":"1":"0"::"6$ audited in #raw("RC-046").
- *Tritium ($1":"2":"1"::"6$):* one $3":"3$ Tritrio fused with one paired $3":"4 + 3":"4$
  Tetratrio doublet ($Pi_(upright("core")) = 30 + 2 dot.op 68 = 166$) coupled to one
  outer $1":"2$ Dimon. Because the two $3":"4$ Tetratrios pair internally, the unpaired
  chiral parity returns to $(1, 0, 1)$ — identical to Protium! Single-hinge fusion gives
  $R D_(upright("core")) = 167$ (counter-chiral beat $167 slash 158$, contrast
  $1503 slash 13904$, rotor $(39, 11)$ at $Delta R D = 158$), while the two-hinge
  additive-witness audit ($H_(mu) = 2$) gives $R D_(upright("core")) = 168$ (counter-chiral
  beat $56 slash 53$, contrast $336 slash 3127$, rotor $(39, 11)$ at $Delta R D = 159$).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/coord0_hdt_maser_cluster_sadar.csv",
  columns: (1.65fr, 0.90fr, 0.42fr, 0.58fr, 0.58fr, 0.72fr, 0.78fr, 0.78fr, 0.98fr, 0.78fr),
  align: (left, center, right, right, right, center, right, right, right, center),
  size: 7.0pt,
  inset: (x: 2.0pt, y: 2.6pt),
  headers: (
    [Record], [Spec], [$H_(mu)$], [$Pi_(upright("core"))$], [$R D$], [Parity], [Counter], [Co-beat], [Contrast], [Rotor],
  ),
  cells: (
    (kind: "raw-wrap", col: "record_id"),
    (kind: "raw-wrap", col: "spec"),
    "hinges",
    "Pi_core",
    "RD_core",
    "unpaired_parity",
    (kind: "rat", col: "counter_beat"),
    (kind: "rat", col: "co_beat"),
    (kind: "rat", col: "beat_contrast"),
    "rotor_endo_exo",
  ),
)
  ],
  caption: [Exact D0 Coord-0 Protium ($1":"0":"1"::"6$), Deuterium ($1":"1":"1"::"6$), Tritium ($1":"2":"1"::"6$, single- and two-hinge witnesses), and internal fusion-leg cluster SADAR ledger (#raw("RC-049"), live from #raw("coord0_hdt_maser_cluster_sadar.csv")).],
) <tab:manual-coord0-hdt-cluster-sadar>

#aod-paragraph[Quarantined $B_(upright("ext")) = sans("Q")_(upright("ext"))$ maser comparison and strict provenance gates.]
External hyperfine maser frequencies enter strictly downstream inside $sans("Q")_(upright("ext"))$
after all native D0 cluster invariants above freeze, and remain permanently separated
from physical frequency prediction by #raw("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP"):
Protium binds to the Hellwig et al. (1970) hydrogen-maser mean already verified in
#secref("manual:m3-temporal") ($14204057517679 slash 10000 thin upright("Hz")$);
Deuterium carries Wineland & Ramsey (1972) ($1636921762611 slash 5000 thin upright("Hz")$,
ratio $0.230487$ to Protium) explicitly tagged #raw("H_REFERENCED_NOT_INDEPENDENT")
because that measurement references the hydrogen maser; and Tritium remains strictly
untranscribed behind #raw("HOLD_PRIMARY_SOURCE_TRANSCRIPTION") (zero fabricated Hz
literals).

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/coord0_hdt_qext_maser_comparison.csv",
  columns: (1.15fr, 0.85fr, 1.45fr, 0.90fr, 1.45fr, 2.20fr),
  align: (left, center, right, right, left, left),
  size: 7.5pt,
  inset: (x: 2.2pt, y: 2.8pt),
  headers: (
    [Isotope], [Spec], [$sans("Q")_(upright("ext"))$ [Hz]], [Ratio / H], [Source], [Provenance gate],
  ),
  cells: (
    "isotope",
    (kind: "raw-wrap", col: "native_spec"),
    "qext_freq_display_Hz",
    "ratio_to_H_6dp",
    (kind: "raw-wrap", col: "source_binding"),
    (kind: "raw-wrap", col: "provenance_gate"),
  ),
)
  ],
  caption: [Quarantined $B_(upright("ext")) = sans("Q")_(upright("ext"))$ H/D/T maser reference table paired with native Coord-0 declarations (#raw("RC-049"), live from #raw("coord0_hdt_qext_maser_comparison.csv")).],
) <tab:manual-coord0-hdt-qext-maser>


== Heavy-enclosure cluster SADAR generalization: Cs-133 outer-group reduction <manual:hydrogen:cs133-cluster-sadar>

#aod-paragraph[Scale-covariant $L = 16$ outer enclosure and exact $L = 6$ reduction (#raw("RC-050")).]
Extending the same $a":"b":"c"::"L$ cluster-SADAR formalism from $L = 6$ to heavy
outer enclosures $L = 2 m gt.eq 6$ (#mainsection("main:subsec:cluster-sadar-scale-invariant"),
#mainsection("main:subsec:coord-zero-support-enclosure-grouping")), declare the neutral
Cs-133 inventory ($Z = 55$, $N = 78$, $A = 133$, $e = 55$) on outer shell $m = 8$
($L = 16$, $Gamma_7 = 50$ closed inner shell, outer seat $s = 5$, outer-group declaration
#raw("0|-::55:133:0:16<3:2:1::16>")). Internal pairing decomposes the full inventory into
$27 times (3":"3) + 39 times (3":"4) + 27 times (1":"2)$ plus unpaired chiral parity
$(1, 0, 1)$ — identical to Protium ($1":"0":"1"::"6$) and Tritium ($1":"2":"1"::"6$) —
while the outer-group projection $3":"2":"1"::"16$ carries $Pi_(upright("outer")) = 226$,
$R D_(upright("outer")) = 227$, counter-chiral beat $227 slash 218$, co-chiral beat
$227 slash 236$, and exact contrast $2043 slash 25724$. Defining scale factor
$k = (L - 4) slash 2$ ($k = 1$ at $L = 6$; $k = 6$ at $L = 16$), both scale-covariant
4D rotor capacities
$op("cap")_(upright("4D,quad")) (L) = 200 k^2 = 7200$ (bounding full-inventory
$R D_(upright("fuse")) - 9 = 6946 < 7200 arrow.r$ rotor $(48, 2)$) and
$op("cap")_(upright("4D,lin")) (L) = 200 k = 1200$ (bounding outer-group
$227 - 9 = 218 < 1200 arrow.r$ rotor $(9, 41)$) reduce identically to the canonical
$50$-microslot $Q_4 times mu$ capacity $200$ at $L = 6$ with zero empirical parameters.
External hyperfine clock calibration ($9192631770 thin upright("Hz")$, audited in
#secref("manual:m3-temporal")) remains strictly quarantined behind
#raw("HOLD_UNCALIBRATED_Q4_SPIN_MULTIPLET_MAP").

#figure(
  kind: table, [
#aod-csv-table(
  "/manual/data/boundary_sadar/heavy_enclosure_cs133_cluster_sadar.csv",
  columns: (1.15fr, 1.55fr, 0.45fr, 0.65fr, 0.65fr, 0.72fr, 0.90fr, 0.65fr, 0.78fr, 1.50fr),
  align: (left, left, right, right, right, center, right, right, center, left),
  size: 7.0pt,
  inset: (x: 2.0pt, y: 2.6pt),
  headers: (
    [View], [Declaration], [$L$], [$Pi$], [$R D$], [Parity], [Counter], [Cap], [Rotor], [Gate / notes],
  ),
  cells: (
    (kind: "raw-wrap", col: "view"),
    (kind: "raw-wrap", col: "declaration"),
    "enclosure_L",
    "Pi_core",
    "RD_fuse",
    "unpaired_parity",
    (kind: "rat", col: "counter_beat"),
    "cap_4d",
    "rotor_endo_exo",
    (kind: "raw-wrap", col: "gate"),
  ),
)
  ],
  caption: [Heavy-enclosure Cs-133 cluster SADAR ($L = 16$, $k = 6$) full-inventory and outer-group reduction ledger (#raw("RC-050"), live from #raw("heavy_enclosure_cs133_cluster_sadar.csv")).],
) <tab:manual-heavy-enclosure-cs133>

#figure(
  kind: image, [
#include "../../lib/figures/manual/hdt_cs133_cluster_sadar_atlas.typ"
  ],
  caption: [Live CSV-driven Coord-0 H/D/T and Cs-133 cluster-SADAR atlas comparing exact counter-chiral versus co-chiral beats, unpaired chiral parities, and scale-covariant $L = 16$ to $L = 6$ rotor capacity reduction (#raw("RC-049"), #raw("RC-050")).],
) <fig:manual-hdt-cs133-cluster-sadar>

#aod-provenance[#mainsection("main:subsec:cluster-sadar-scale-invariant")\;
#mainequation("main:eq:cluster-sadar-balance")\;
#mainequation("main:eq:cluster-chiral-parity-split")\;
#mainequation("main:eq:cluster-core-shell-chiral-beat")\;
#mainsection("main:subsec:coord-zero-support-enclosure-grouping").]



