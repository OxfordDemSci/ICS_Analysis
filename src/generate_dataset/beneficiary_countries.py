"""Build the four beneficiary sources used by the SHAPE dashboard."""
import re

import pandas as pd


COUNTRY_COLUMNS = (
    "countries_specific_extracted",
    "countries_union_extracted",
    "countries_region_extracted",
    "countries_global_extracted",
)


def split_values(value):
    """The manual coding sheet and released CSV use all three separators."""
    if pd.isna(value):
        return []
    return [part.strip() for part in re.split(r"[;,:]", value) if part.strip()]


def assign_beneficiaries(cases, groups):
    """Split worldwide coverage from named regions, retaining overlapping sources.

    The published archive stores 'global' in region_extracted. Newer exports
    have an independent global_extracted flag. Accept both representations.
    """
    members = {}
    for group, codes in groups[["Union/region", "ISO3 codes"]].itertuples(index=False, name=None):
        members.setdefault(group, set()).update(split_values(codes))

    def expand(names):
        return set().union(*(members.get(name, set()) for name in names))

    def join(values):
        return "; ".join(sorted(values)) or None

    if "global_extracted" not in cases:
        cases["global_extracted"] = False

    rows = []
    columns = ["countries_specific_extracted", "union_extracted", "region_extracted", "global_extracted"]
    for specific, union, region, worldwide in cases[columns].itertuples(index=False, name=None):
        regions = split_values(region)
        worldwide = "global" in regions or str(worldwide).lower() == "true"
        regions = [name for name in regions if name != "global"]
        sources = (set(split_values(specific)), expand(split_values(union)),
                   expand(regions), members["global"] if worldwide else set())
        rows.append([*map(join, sources), "; ".join(regions) or None,
                     worldwide, join(set.union(*sources))])

    result = [*COUNTRY_COLUMNS, "region_extracted", "global_extracted", "countries_extracted"]
    cases[result] = pd.DataFrame(rows, index=cases.index, columns=result)
