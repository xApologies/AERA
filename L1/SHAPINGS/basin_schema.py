"""Read the current AERA catalogue without treating Dynamic as fixed occupancy.

This validates recorded standard requirements, not manufacture, throughput,
color physics, personal access or authorization for an otherwise forbidden use.
Historical eleven-column releases must use their own pinned readers.
"""
import csv
from itertools import combinations
from pathlib import Path

COLORS = ('Red', 'Orange', 'Yellow', 'Green', 'Blue', 'Violet')
FIELDNAMES = ('id', 'name', 'discipline', 'kind', 'architecture', 'rank',
              'basin_count', 'basins', 'inherent_abilities', 'notes', 'status',
              'basin_mode', 'basin_min', 'basin_max')


def _integer(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError(f'{label} must be an integer')
    if isinstance(value, str) and (not value.isdecimal() or not value):
        raise ValueError(f'{label} must be an integer')
    return int(value)


def _colors(value):
    if isinstance(value, str):
        values = value.split(';')
    else:
        try:
            values = list(value)
        except TypeError as exc:
            raise ValueError('Basin names must be an explicit collection') from exc
    if not values or any(c not in COLORS for c in values):
        raise ValueError('Use a nonempty collection of the six R–V basin names')
    if len(values) != len(set(values)):
        raise ValueError('Repeated basin names are not additional basins')
    return tuple(c for c in COLORS if c in values)


def parse_requirement(record):
    """Return mode, bounds and allowed/required basins from CSV or rich JSON."""
    mode = record.get('basin_mode')
    if mode not in {'fixed', 'full-spectrum', 'dynamic'}:
        raise ValueError('Unknown or missing basin_mode')
    basins = _colors(record.get('basins'))
    raw = record['basins'].split(';') if isinstance(record['basins'], str) else list(record['basins'])
    if tuple(raw) != basins:
        raise ValueError('Recorded basin lists must use Red-to-Violet order')
    lower = _integer(record.get('basin_min'), 'basin_min')
    upper = _integer(record.get('basin_max'), 'basin_max')
    if mode == 'dynamic':
        if record.get('basin_count') != 'Dynamic':
            raise ValueError('Dynamic entries require the literal Dynamic legacy marker')
        if basins != COLORS or (lower, upper) != (1, 6):
            raise ValueError('Current dynamic entries allow every nonempty R–V subset (1–6)')
    else:
        count = _integer(record.get('basin_count'), 'basin_count')
        if not 1 <= count <= 6 or (lower, upper) != (count, count) or len(basins) != count:
            raise ValueError('Fixed requirements must agree with their exact set and bounds')
        if mode == 'full-spectrum' and (basins != COLORS or count != 6):
            raise ValueError('Full-spectrum requires all six distinct basins')
        if mode == 'fixed' and count == 6:
            raise ValueError('A mandatory six-basin requirement must be explicit full-spectrum')
    return {'basin_mode': mode, 'basin_min': lower, 'basin_max': upper,
            'basins': basins, 'set_role': 'allowed universe' if mode == 'dynamic' else 'required set'}


def validate_selection(record, selected):
    """Return the canonical selected set or reject an invalid standard selection.

For a dynamic Card, the returned set is the occupancy set to which existing
interface rules apply. This does not grant Card fabrication or switching rules.
"""
    requirement = parse_requirement(record)
    selection = _colors(selected)
    if requirement['basin_mode'] == 'dynamic':
        if not requirement['basin_min'] <= len(selection) <= requirement['basin_max']:
            raise ValueError('Selection lies outside the declared dynamic bounds')
    elif selection != requirement['basins']:
        raise ValueError('This standard configuration requires its complete declared set')
    return selection


def iter_selections(record):
    """Enumerate valid standard selections: one exact set or 63 dynamic subsets."""
    requirement = parse_requirement(record)
    if requirement['basin_mode'] == 'dynamic':
        for count in range(requirement['basin_min'], requirement['basin_max'] + 1):
            yield from combinations(requirement['basins'], count)
    else:
        yield requirement['basins']


def load_catalogue(path):
    """Read the current fourteen-column master and validate IDs and requirements."""
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames or ()) != FIELDNAMES:
            raise ValueError('Expected the current fourteen-column AERA catalogue schema')
        records = list(reader)
    if not records or len({r['id'] for r in records}) != len(records):
        raise ValueError('Catalogue must be nonempty with unique stable IDs')
    if len({r['name'].casefold() for r in records}) != len(records):
        raise ValueError('Explicit canonical names must be unique')
    for record in records:
        if not 1 <= _integer(record['rank'], 'rank') <= 5:
            raise ValueError('Rank must be 1–5')
        parse_requirement(record)
    return records
