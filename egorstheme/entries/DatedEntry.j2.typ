{% macro entry_layout(entry, education=false) %}
{% set lines = entry.main_column.splitlines() %}
{% set date_lines = entry.date_and_location_column.splitlines() %}
{% set has_degree_column = education and design.templates.education_entry.degree_column %}
{% set first_row_count = 0 if not date_lines and not has_degree_column else 1 %}
#{{ "education-entry" if has_degree_column else "regular-entry" }}(
  [
{% for line in lines[:first_row_count] %}
    {{ line|indent(4) }}

{% endfor %}
  ],
  [
{% for line in date_lines %}
    {{ line|indent(4) }}

{% endfor %}
  ],
{% if has_degree_column %}
  degree-column: [{{ entry.degree_column }}],
{% endif %}
  main-column-second-row: [
{% for line in lines[first_row_count:] %}
{% if education and entry.minor and line == entry.minor %}
    Minor in {{ line|indent(4) }}
{% elif line.startswith("- #project[") %}
    {{ line[2:]|indent(4) }}
{% else %}
    {{ line|indent(4) }}
{% endif %}

{% endfor %}
  ],
)
{% endmacro %}
