"""Design defaults and legacy design option migration for RenderCV 2.8."""

from copy import deepcopy
from typing import Literal

from pydantic import TypeAdapter, model_validator
from rendercv.schema.models.design.classic_theme import ClassicTheme


DEFAULTS = {
    "page": {
        "top_margin": "2cm",
        "bottom_margin": "2cm",
        "left_margin": "2cm",
        "right_margin": "2cm",
    },
    "typography": {
        "font_family": "Source Sans 3",
        "font_size": {
            "body": "10pt",
            "name": "30pt",
            "connections": "10pt",
            "section_titles": "12pt",
        },
        "line_spacing": "2pt",
        "alignment": "justified",
        "bold": {"name": False},
        "date_and_location_column_alignment": "right",
    },
    "colors": {
        "name": "black",
        "section_titles": "black",
        "connections": "black",
    },
    "links": {"show_external_link_icon": True},
    "header": {
        "alignment": "center",
        "space_below_name": "0.3cm",
        "space_below_connections": "0.3cm",
        "connections": {
            "separator": "",
            "space_between_connections": "0.5cm",
        },
    },
    "section_titles": {
        "type": "with_full_line",
        "line_thickness": "0.4pt",
        "space_above": "0.55cm",
        "space_below": "0.2cm",
    },
    "sections": {
        "show_time_spans_in": [],
        "space_between_regular_entries": "0.2cm",
        "space_between_text_based_entries": "0.2cm",
    },
    "entries": {
        "side_space": "0.2cm",
        "date_and_location_width": "4.5cm",
        "space_between_columns": "0.15cm",
        "highlights": {
            "space_above": "0.1cm",
            "space_left": "0.4cm",
            "space_between_items": "0.1cm",
        },
    },
    "templates": {
        "footer": "*NAME - Page PAGE_NUMBER of TOTAL_PAGES*",
        "experience_entry": {
            "main_column": "**POSITION**, COMPANY -- LOCATION\nSUMMARY\nHIGHLIGHTS",
            "date_and_location_column": "DATE",
        },
        "education_entry": {
            "main_column": "**INSTITUTION**, DEGREE_WITH_AREA -- LOCATION\nMINOR\nSUMMARY\nHIGHLIGHTS",
            "degree_column": None,
            "date_and_location_column": "DATE",
        },
        "normal_entry": {
            "main_column": "**NAME** -- LOCATION\nSUMMARY\nHIGHLIGHTS",
            "date_and_location_column": "DATE",
        },
        "publication_entry": {
            "main_column": "AUTHORS\nTITLE\n*JOURNAL*, **DATE**, VOLUME, URL",
            "date_and_location_column": "",
        },
    },
}

LEGACY_MARGIN_PATHS = {
    "page": {
        side: ("page", f"{side}_margin")
        for side in ("top", "bottom", "left", "right")
    },
    "section_title": {
        "top": ("section_titles", "space_above"),
        "bottom": ("section_titles", "space_below"),
    },
    "entry_area": {
        "left_and_right": ("entries", "side_space"),
        "vertical_between": ("sections", "space_between_regular_entries"),
        "date_and_location_width": ("entries", "date_and_location_width"),
        "education_degree_width": ("entries", "degree_width"),
    },
    "highlights_area": {
        "top": ("entries", "highlights", "space_above"),
        "left": ("entries", "highlights", "space_left"),
        "vertical_between_bullet_points": ("entries", "highlights", "space_between_items"),
    },
    "header": {
        "vertical_between_name_and_connections": ("header", "space_below_name"),
        "bottom": ("header", "space_below_connections"),
        "horizontal_between_connections": ("header", "connections", "space_between_connections"),
    },
}

LEGACY_PAGES = {"letterpaper": "us-letter", "a4paper": "a4"}
LEGACY_FONTS = {
    "Latin Modern Serif": "New Computer Modern",
    "Latin Modern Sans Serif": "New Computer Modern Sans",
    "Latin Modern Mono": "DejaVu Sans Mono",
    "Charter": "XCharter",
}


BOOLEAN = TypeAdapter(bool)


def dimension(value):
    return value.replace(" ", "")


def hide_flag(value):
    return not BOOLEAN.validate_python(value)


def legacy_separator(value):
    return "|" if value == "$|$" else value


def date_template(value):
    return f"*{value.replace('TODAY', 'CURRENT_DATE')}*"


def merge(target, overrides):
    for key, value in overrides.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            merge(target[key], value)
        else:
            target[key] = value


def set_option(target, path, value):
    for key in path[:-1]:
        target = target.setdefault(key, {})
    target[path[-1]] = value


class EgorsthemeTheme(ClassicTheme):
    theme: Literal["egorstheme"] = "egorstheme"

    @model_validator(mode="before")
    @classmethod
    def load_design(cls, value):
        if not isinstance(value, dict):
            return value

        options = value.copy()
        design = deepcopy(DEFAULTS)
        legacy_options = {
            "page_size": (("page", "size"), lambda v: LEGACY_PAGES.get(v, v)),
            "font": (("typography", "font_family"), lambda v: LEGACY_FONTS.get(v, v)),
            "font_size": (("typography", "font_size", "body"), dimension),
            "header_font_size": (("typography", "font_size", "name"), dimension),
            "color": (("colors", "links"), str),
            "text_alignment": (("typography", "alignment"), lambda v: "left" if v == "left-aligned" else v),
            "show_timespan_in": (("sections", "show_time_spans_in"), lambda v: v),
            "disable_page_numbering": (("page", "show_footer"), hide_flag),
            "disable_last_updated_date": (("page", "show_top_note"), hide_flag),
            "disable_external_link_icons": (("links", "show_external_link_icon"), hide_flag),
            "page_numbering_style": (("templates", "footer"), date_template),
            "last_updated_date_style": (("templates", "top_note"), date_template),
            "seperator_between_connections": (("header", "connections", "separator"), legacy_separator),
            "separator_between_connections": (("header", "connections", "separator"), legacy_separator),
            "use_icons_for_connections": (("header", "connections", "show_icons"), BOOLEAN.validate_python),
        }
        if "font_size" in options:
            design["typography"]["font_size"]["connections"] = dimension(options["font_size"])

        for old_key, (path, convert) in legacy_options.items():
            if old_key in options:
                set_option(design, path, convert(options.pop(old_key)))

        for group, lengths in options.pop("margins", {}).items():
            for name, length in lengths.items():
                try:
                    path = LEGACY_MARGIN_PATHS[group][name]
                except KeyError:
                    raise ValueError(f"Unknown legacy design option margins.{group}.{name}") from None
                length = dimension(length)
                set_option(design, path, length)
                if name == "vertical_between":
                    design["sections"]["space_between_text_based_entries"] = length

        merge(design, options)
        connections = design["header"]["connections"]
        connections.setdefault("display_urls_instead_of_usernames", not connections.get("show_icons", True))
        return design
