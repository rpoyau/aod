// Main AOD native Typst preamble (mirrors preamble.tex).
#import "lib/aod_schema.typ": *

// Stable notation across Typst symbol vocabularies, also used by standalone figures.
#let plus = symbol("+", ("circle", "⊕"), ("minus", "±"))
#let angle = symbol("∠", ("l", "⟨"), ("r", "⟩"))
#let bowtie = math.class("relation", "\u{22C8}")

#let aod-main-doc(body) = aod-document(
  title: "Alpha↔Omega Dynamics (AΩD)",
  author: AODDocumentAuthor,
  subject: "The Hidden Temporal Dynamics of Stokes; The Art Of The Leprechaun: Fractal Calculus; AFC/AOD temporal dynamics, ontology, certified closure, discrete recurrence, relational time, finite Fourier representation, Awareness",
  keywords: (
    "Axiomatic Fundamentalism",
    "AFC",
    "AOD",
    "AΩD",
    "Stokes",
    "SADAR",
    "ontology",
    "certified closure",
    "discrete recurrence",
    "relational time",
    "finite Fourier representation",
    "Awareness",
  ),
  bib-path: "/refs.bib",
  is-manual: false,
  body,
)
