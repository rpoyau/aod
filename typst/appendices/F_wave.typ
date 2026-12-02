// Native Typst port of appendices/F_wave.tex (verbatim scientific content).
#import "../preamble.typ": *

= Wave presentation and audit <app:wave>



== Scope and presentation audit <app:wave:scope>
#aod-anchor(<app:wave:cycle-wave-identity>)
#aod-anchor(<app:wave:fractal-growth-temporal-direction>)
#aod-anchor(<app:wave:flux-current>)

Downstream audit of an already admitted recurrent wave $W_(B,i)$ via #eqref("eq:wave-identity") and
#eqref("eq:cumulative-closure-counts"). Binding its retained cycle $C_k$ from
#eqref("eq:wave-sadar-presentation") yields the indexed SADAR presentation

$ op("Present")_B (W_(B,i) ) = brace.l (k, SADARop_(B bar.v k) (C_k )):k in omega brace.r . $ <app:wave:eq:wave-sadar-presentation>

Advance follows #eqref("eq:crown-advance"), running/standing classification follows
#secref("eq:native-running-standing") and #eqref("eq:packet-standing-propagating-split"), and slice
flux / window current follow #eqref("eq:slice-flux")–#eqref("eq:window-current"), with aggregate
cancellation preserving every oriented channel history.


== Falsification <app:wave:falsification>

Any presentation invoked without an admitted recurring wave, declared boundary/window, committed
values, lineage provenance, or closure and reclosure witnesses fails audit; exact Fourier inversion
of an unbound word never supplies a missing witness.


#aod-provenance[#eqnref("eq:closure-phase"),
#eqnref("eq:beat-reclosure"),
#eqnref("eq:wave-identity"),
#eqnref("eq:wave-sadar-presentation"),
#eqnref("eq:slice-flux"),
#eqnref("eq:window-current"),
#eqnref("eq:fourier-transform").]
