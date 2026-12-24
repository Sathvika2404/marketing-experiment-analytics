"""Generate the Tableau workbook tableau/MarketingAnalytics.twb from the aggregate CSVs in tableau/data/.

    python tableau/build_twb.py

The workbook connects to the CSVs with Tableau's text-file connector. File paths in a .twb are absolute,
so run this script on the machine where you open the workbook (it writes the current repo path).
Then open the .twb in Tableau Desktop / Public (2025.2 tested).
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import quoteattr

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "MarketingAnalytics.twb"
NAVY, TEAL, GREY, ORANGE = "#1F3A5F", "#2A9D8F", "#9AA5B1", "#E07A5F"

SOURCES = {  # slug: csv
    "ab_tests": "ab_tests.csv",
    "ab_segments": "ab_segment_effects.csv",
    "ab_funnel": "ab_funnel.csv",
    "quartiles": "c03_efficiency_quartiles.csv",
    "campaigns": "c02_campaigns.csv",
    "frequency": "c05_frequency.csv",
    "lag": "c08_time_to_convert.csv",
    "daily": "c06_daily.csv",
}
DIMENSIONS = {"arm", "metric", "dimension", "level", "segment", "frequency_band", "lag_band", "clicks_before",
              "campaign", "efficiency_quartile", "day_index", "significant"}
CALCS = {  # slug: [(caption, internal name, formula, datatype)]
    "ab_tests": [("CI width", "Calculation_ciwidth", "[ci_high]-[ci_low]", "real")],
}


def ttype(dtype) -> tuple[str, str]:
    if pd.api.types.is_bool_dtype(dtype):
        return "boolean", "boolean"
    if pd.api.types.is_integer_dtype(dtype):
        return "integer", "integer"
    if pd.api.types.is_float_dtype(dtype):
        return "real", "real"
    return "string", "string"


def datasource(slug: str, csv: str) -> str:
    df = pd.read_csv(DATA / csv)
    rel_cols, ds_cols = [], []
    for i, (col, dt) in enumerate(df.dtypes.items()):
        t, _ = ttype(dt)
        rel_cols.append(f"<column datatype='{t}' name={quoteattr(col)} ordinal='{i}' />")
        dim = col in DIMENSIONS or t in ("string", "boolean")
        role, kind = ("dimension", "nominal" if t in ("string", "boolean") else "ordinal") if dim else ("measure", "quantitative")
        ds_cols.append(f"<column datatype='{t}' name='[{col}]' role='{role}' type='{kind}' />")
    for caption, name, formula, t in CALCS.get(slug, []):
        ds_cols.append(f"<column caption={quoteattr(caption)} datatype='{t}' name='[{name}]' role='measure' "
                       f"type='quantitative'><calculation class='tableau' formula={quoteattr(formula)} /></column>")
    table = csv.replace(".csv", "#csv")
    return f"""
    <datasource caption={quoteattr(csv.replace('.csv', ''))} inline='true' name='federated.{slug}' version='18.1'>
      <connection class='federated'>
        <named-connections>
          <named-connection caption={quoteattr(csv)} name='textscan.{slug}'>
            <connection class='textscan' directory={quoteattr(DATA.as_posix())} filename={quoteattr(csv)} password='' server='' />
          </named-connection>
        </named-connections>
        <relation connection='textscan.{slug}' name={quoteattr(csv)} table='[{table}]' type='table'>
          <columns character-set='UTF-8' header='yes' locale='en_US' separator=','>
            {''.join(rel_cols)}
          </columns>
        </relation>
      </connection>
      {''.join(ds_cols)}
    </datasource>"""


class Sheet:
    """A worksheet built from column references. f(slug, col, agg) returns the shelf token."""

    def __init__(self, name: str, slug: str, mark: str, title: str):
        self.name, self.slug, self.mark, self.title = name, slug, mark, title
        self.deps: dict[str, str] = {}
        self.inst: dict[str, str] = {}
        self.rows: list[str] = []
        self.cols: list[str] = []
        self.enc: list[str] = []
        self.filters: list[str] = []
        self.sorts: list[str] = []
        self.fmt: list[str] = []

    def ref(self, col: str, agg: str = "none", calc: bool = False) -> str:
        df = pd.read_csv(DATA / SOURCES[self.slug])
        name = col
        if calc:
            caption, name, formula, t = next(c for c in CALCS[self.slug] if c[1] == col)
            self.deps[name] = (f"<column caption={quoteattr(caption)} datatype='{t}' name='[{name}]' role='measure' "
                               f"type='quantitative'><calculation class='tableau' formula={quoteattr(formula)} /></column>")
        else:
            t, _ = ttype(df[col].dtype)
            dim = col in DIMENSIONS or t in ("string", "boolean")
            role, kind = ("dimension", "nominal" if t in ("string", "boolean") else "ordinal") if dim else ("measure", "quantitative")
            self.deps[col] = f"<column datatype='{t}' name='[{col}]' role='{role}' type='{kind}' />"
        if agg == "none":
            suffix, deriv, typ = "nk", "None", "nominal"
        else:
            suffix, deriv, typ = "qk", agg.capitalize(), "quantitative"
        inst = f"[{agg}:{name}:{suffix}]"
        self.inst[inst] = (f"<column-instance column='[{name}]' derivation='{deriv}' name='{inst}' pivot='key' "
                           f"type='{typ}' />")
        return f"[federated.{self.slug}].{inst}"

    def xml(self) -> str:
        rows = " / ".join(self.rows) if len(self.rows) > 1 else (self.rows[0] if self.rows else "")
        cols = " + ".join(self.cols) if len(self.cols) > 1 else (self.cols[0] if self.cols else "")
        if len(self.cols) > 1:
            cols = f"({cols})"
        if len(self.rows) > 1:
            rows = f"({rows})"
        return f"""
    <worksheet name={quoteattr(self.name)}>
      <layout-options><title><formatted-text><run bold='true' fontcolor='{NAVY}' fontsize='12'>{self.title}</run></formatted-text></title></layout-options>
      <table>
        <view>
          <datasources><datasource caption={quoteattr(SOURCES[self.slug].replace('.csv', ''))} name='federated.{self.slug}' /></datasources>
          <datasource-dependencies datasource='federated.{self.slug}'>
            {''.join(self.deps.values())}
            {''.join(self.inst.values())}
          </datasource-dependencies>
          {''.join(self.filters)}
          {''.join(self.sorts)}
          <aggregation value='true' />
        </view>
        <style>{''.join(self.fmt)}</style>
        <panes>
          <pane selection-relaxation-option='selection-relaxation-allow'>
            <view><breakdown value='auto' /></view>
            <mark class='{self.mark}' />
            <encodings>{''.join(self.enc)}</encodings>
          </pane>
        </panes>
        <rows>{rows}</rows>
        <cols>{cols}</cols>
      </table>
      <simple-id uuid='{{{_uuid(self.name)}}}' />
    </worksheet>"""


def _uuid(seed: str) -> str:
    import uuid
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "marketing-twb/" + seed)).upper()


def cat_filter(sheet: Sheet, col: str, values: list[str]) -> None:
    token = sheet.ref(col)
    level = token.split(".", 1)[1]
    members = "".join(f"<groupfilter function='member' level='{level}' member={quoteattr(repr_member(v))} />" for v in values)
    inner = (f"<groupfilter function='union' user:ui-domain='database' user:ui-enumeration='inclusive' "
             f"user:ui-marker='enumerate'>{members}</groupfilter>" if len(values) > 1 else
             members.replace(" />", " user:ui-domain='database' user:ui-enumeration='inclusive' user:ui-marker='enumerate' />"))
    sheet.filters.append(f"<filter class='categorical' column={quoteattr(token)}>{inner}</filter>")


def repr_member(v) -> str:
    return f'"{v}"' if isinstance(v, str) else str(v)


def color(sheet: Sheet, token: str) -> None:
    sheet.enc.append(f"<color column={quoteattr(token)} />")


def label(sheet: Sheet, token: str) -> None:
    sheet.enc.append(f"<text column={quoteattr(token)} />")


def build() -> str:
    sheets = []

    s = Sheet("A/B conversion rate", "ab_funnel", "Bar", "Conversion rate by test group (2 weeks)")
    s.rows.append(s.ref("segment"))
    s.cols.append(s.ref("conversion_rate", "sum"))
    label(s, s.ref("conversion_rate", "sum"))
    color(s, s.ref("segment"))
    sheets.append(s)

    s = Sheet("A/B lift with 95% CI", "ab_tests", "GanttBar",
              "Difference vs comparison group, with 95% confidence interval (Holm-adjusted p in tooltip)")
    s.rows.append(s.ref("metric"))
    s.rows.append(s.ref("arm"))
    s.cols.append(s.ref("ci_low", "sum"))
    s.enc.append(f"<size column={quoteattr(s.ref('Calculation_ciwidth', 'sum', calc=True))} />")
    color(s, s.ref("arm"))
    s.enc.append(f"<tooltip column={quoteattr(s.ref('p_holm', 'sum'))} />")
    s.enc.append(f"<tooltip column={quoteattr(s.ref('diff', 'sum'))} />")
    cat_filter(s, "metric", ["conversion"])
    sheets.append(s)

    s = Sheet("A/B segment effects", "ab_segments", "Bar",
              "Conversion lift by customer segment (exploratory; colour = e-mail)")
    s.rows.append(s.ref("dimension"))
    s.rows.append(s.ref("level"))
    s.cols.append(s.ref("diff", "sum"))
    color(s, s.ref("arm"))
    s.enc.append(f"<tooltip column={quoteattr(s.ref('p_holm', 'sum'))} />")
    sheets.append(s)

    s = Sheet("Spend vs conversions by efficiency quartile", "quartiles", "Bar",
              "Share of spend vs share of attributed conversions, campaigns ranked by cost per conversion")
    s.rows.append(s.ref("efficiency_quartile"))
    s.cols.append(s.ref("cost_share", "sum"))
    s.cols.append(s.ref("conversion_share", "sum"))
    sheets.append(s)

    s = Sheet("Campaign efficiency", "campaigns", "Circle",
              "Each campaign: spend (cost units) vs cost per attributed conversion")
    s.cols.append(s.ref("cost_units", "sum"))
    s.rows.append(s.ref("cost_per_attributed_conversion", "sum"))
    s.enc.append(f"<lod column={quoteattr(s.ref('campaign'))} />")
    s.enc.append(f"<size column={quoteattr(s.ref('attributed_conversions', 'sum'))} />")
    sheets.append(s)

    s = Sheet("Exposure frequency", "frequency", "Bar",
              "Impressions per user x campaign: conversion rate and cost per attributed user (correlational)")
    s.cols.append(s.ref("frequency_band"))
    s.rows.append(s.ref("conversion_rate", "sum"))
    s.rows.append(s.ref("cost_per_attributed_user", "sum"))
    sheets.append(s)

    s = Sheet("Attribution by time to convert", "lag", "Bar",
              "Share of post-click conversions credited to this channel, by time from last click")
    s.rows.append(s.ref("lag_band"))
    s.cols.append(s.ref("attributed_share", "sum"))
    label(s, s.ref("conversions", "sum"))
    sheets.append(s)

    s = Sheet("Daily trend", "daily", "Line", "Daily conversions and attributed conversions (day 0-30)")
    s.cols.append(s.ref("day_index"))
    s.rows.append(s.ref("conversions", "sum"))
    s.rows.append(s.ref("attributed_conversions", "sum"))
    sheets.append(s)

    datasources = "".join(datasource(k, v) for k, v in SOURCES.items())
    worksheets = "".join(s.xml() for s in sheets)

    def dash(name: str, title: str, grid: list[str]) -> str:
        zones, zid = [], 10
        n = len(grid)
        rows = (n + 1) // 2
        for i, sheet in enumerate(grid):
            x, y = (i % 2) * 50000, 8000 + (i // 2) * (92000 // rows)
            zones.append(f"<zone h='{92000 // rows}' id='{zid + i}' name={quoteattr(sheet)} w='50000' x='{x}' y='{y}' />")
        return f"""
    <dashboard name={quoteattr(name)}>
      <style />
      <size maxheight='860' maxwidth='1400' minheight='860' minwidth='1400' sizing-mode='fixed' />
      <zones>
        <zone h='100000' id='1' type-v2='layout-basic' w='100000' x='0' y='0'>
          <zone h='8000' id='2' type-v2='text' w='100000' x='0' y='0'>
            <formatted-text><run bold='true' fontcolor='{NAVY}' fontsize='16'>{title}</run></formatted-text>
          </zone>
          {''.join(zones)}
        </zone>
      </zones>
      <simple-id uuid='{{{_uuid(name)}}}' />
    </dashboard>"""

    dashboards = (dash("A/B Test", "E-mail A/B test (Hillstrom, 64,000 customers, randomized)",
                       ["A/B conversion rate", "A/B lift with 95% CI", "A/B segment effects"])
                  + dash("Campaign Efficiency", "Display campaign funnel and efficiency (Criteo, 16.5M impressions; cost in transformed units)",
                         ["Spend vs conversions by efficiency quartile", "Campaign efficiency",
                          "Exposure frequency", "Attribution by time to convert"]))
    windows = "".join(f"<window class='worksheet' name={quoteattr(s.name)}><cards><edge name='left'><strip size='160'><card type='pages' /><card type='filters' /><card type='marks' /></strip></edge></cards></window>"
                      for s in sheets)
    windows += "<window class='dashboard' maximized='true' name='A/B Test' /><window class='dashboard' name='Campaign Efficiency' />"
    return f"""<?xml version='1.0' encoding='utf-8' ?>
<workbook original-version='18.1' source-build='2025.2.0 (20252.25.0610.1214)' source-platform='win' version='18.1' xmlns:user='http://www.tableausoftware.com/xml/user'>
  <preferences><preference name='ui.encoding.shelf.height' value='24' /><preference name='ui.shelf.height' value='26' /></preferences>
  <datasources>{datasources}
  </datasources>
  <worksheets>{worksheets}
  </worksheets>
  <dashboards>{dashboards}
  </dashboards>
  <windows>{windows}</windows>
</workbook>
"""


if __name__ == "__main__":
    OUT.write_text(build(), encoding="utf-8")
    print("wrote", OUT)
