{% if entry.date_and_location_column %}
{% include "typst/entries/PublicationEntry.j2.typ" %}
{% else %}
#regular-entry([], [], main-column-second-row: [
  #set par(spacing: 4pt, leading: 3pt)
{% for line in entry.main_column.splitlines() %}
{% if line == entry.authors|join(", ") %}
    {% for author in entry.authors %}#box[{{ author }}]{{ ", " if not loop.last else "\n" }}{% endfor %}
{% elif line == entry.title %}
    #text("“"){{ line }}#text("”")
{% else %}
    {{ line|indent(4) }}
{% endif %}

{% endfor %}
])
{% endif %}
