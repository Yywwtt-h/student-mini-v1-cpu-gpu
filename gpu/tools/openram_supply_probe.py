def cfg(**kw):
    base = dict(
        word_size=32, num_words=256, write_size=32, num_banks=1,
        num_rw_ports=0, num_r_ports=1, num_w_ports=1,
        local_array_size=16, use_nix=False, tech_name="sky130",
        nominal_corner_only=True, route_supplies=True, perimeter_pins=False,
        check_lvsdrc=False, uniquify=True)
    base.update(kw)
    return base


def render(name, out, **kw):
    vals = cfg(**kw)
    vals['output_name'] = name
    vals['output_path'] = out
    return '\n'.join(f'{k} = {v!r}' if isinstance(v, str) else f'{k} = {v}' for k, v in vals.items()) + '\n'


if __name__ == '__main__':
    import pathlib
    root = pathlib.Path('/home/ywt/gpu-resignoff/openram')
    (root / 'configs/probe_supply_32x256.py').write_text(render(
        'probe_supply_32x256', str(root / 'probe_supply/')) )
    print('wrote probe config')
