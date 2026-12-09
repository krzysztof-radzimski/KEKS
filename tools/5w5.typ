#let study-outline(reference, sections) = [
  #let title = "Konspekt studium biblijnego – " + reference
  #let label(body) = text(font: "Arial", size: 10.5pt, weight: "bold", upper(body))

  #set document(title: title)
  #set page(paper: "a4", margin: (x: 18mm, y: 16mm))
  #set text(lang: "pl", font: "Libertinus Serif", size: 12pt)
  #set par(leading: 0.53em)
  #set list(body-indent: 0.6em, spacing: 0.42em)

  #text(font: "Arial", size: 17pt, weight: "bold", title)
  #v(5pt)
  #line(length: 100%, stroke: 0.75pt + luma(65))
  #v(8pt)

  #table(
    columns: (40mm, 1fr),
    stroke: 0.55pt + luma(105),
    inset: (x: 3mm, y: 2.4mm),
    fill: (col, row) => if col == 0 { luma(222) },
    [#label[Kontekst]], sections.background,
    [#label[Struktura]], sections.structure,
    [#label[Główne przesłanie]], sections.main-point,
    [#label[Oczekiwana reakcja odbiorców]], sections.expected-response,
    [#label[Teologia biblijna]], sections.biblical-theology,
    [#label[Zastosowanie]], sections.application,
  )
]
