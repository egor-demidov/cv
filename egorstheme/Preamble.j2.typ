{% include "typst/Preamble.j2.typ" %}

// Project subdividers inside experience highlights: top-level text without a bullet.
#let project(body) = block(above: 0.25cm, below: 0.1cm, strong(body))

// One-line entries carry separate cells and their ordinary formatted text.
#let render-one-line-section(as-table: false, ..entries) = {
  let rows = entries.pos()
  if as-table {
    set par(justify: false, leading: {{ design.typography.line_spacing }})
    set text(hyphenate: false)
    let cells = ()
    for (index, row) in rows.enumerate() {
      if index > 0 {
        cells.push(table.hline(stroke: 0.4pt + black))
      }
      cells.push(table.cell(
        inset: (left: 0pt, right: 12pt, y: 3.5pt),
        block(breakable: false, strong(row.label)),
      ))
      cells.push(table.cell(
        inset: (x: 0pt, y: 3.5pt),
        block(breakable: false, row.details),
      ))
    }
    table(
      columns: (27.5%, 1fr),
      align: left + top,
      stroke: none,
      ..cells,
    )
  } else {
    rows.map(row => row.formatted).join(parbreak())
  }
}
