"""Add cumulative VM disk I/O sensors to the reviewed local Proxmox override."""
import argparse
from pathlib import Path
import shutil
import time


def patch(sensor, coordinator):
    marker = '    ProxmoxVMSensorEntityDescription(\n        key="vm_netin",'
    descriptions = ''
    for key, field, name in [('vm_diskread', 'diskread', 'Disk read'), ('vm_diskwrite', 'diskwrite', 'Disk written')]:
        descriptions += f'''    ProxmoxVMSensorEntityDescription(
        key="{key}",
        name="{name}",
        value_fn=lambda data: data.get("{field}"),
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.BYTES,
        suggested_unit_of_measurement=UnitOfInformation.GIBIBYTES,
        suggested_display_precision=1,
        entity_category=EntityCategory.DIAGNOSTIC,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
'''
    if 'key="vm_diskread"' not in sensor:
        if sensor.count(marker) != 1:
            raise ValueError('Unrecognized sensor source; no changes made')
        sensor = sensor.replace(marker, descriptions + marker)
    marker = '            vm["mem"] = current["mem"]\n'
    if 'vm["diskread"] = current.get("diskread")' not in coordinator:
        if coordinator.count(marker) != 1:
            raise ValueError('Unrecognized coordinator source; no changes made')
        coordinator = coordinator.replace(marker, marker + '            vm["diskread"] = current.get("diskread")\n            vm["diskwrite"] = current.get("diskwrite")\n')
    compile(sensor, 'sensor.py', 'exec')
    compile(coordinator, 'coordinator.py', 'exec')
    return sensor, coordinator


def install(config):
    target = config / 'custom_components/proxmoxve'
    sensor, coordinator = patch((target / 'sensor.py').read_text(), (target / 'coordinator.py').read_text())
    backup = config / 'proxmox-cards-patches' / ('before-disk-io-' + time.strftime('%Y%m%d-%H%M%S'))
    backup.mkdir(parents=True)
    for name, content in [('sensor.py', sensor), ('coordinator.py', coordinator)]:
        shutil.copy2(target / name, backup / name)
        (target / name).write_text(content)
    print('Disk I/O sensors installed; restart HA. Backup:', backup)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install', required=True, action='store_true')
    parser.add_argument('--config', type=Path, default=Path('/config'))
    install(parser.parse_args().config)
