{% include "typst/SectionBeginning.j2.typ" %}
{% if entry_type == "OneLineEntry" %}
{% set is_skills_table = snake_case_section_title in ["technical_skills", "core_technical_skills"] %}

#render-one-line-section(as-table: {{ is_skills_table|lower }},
{% endif %}
