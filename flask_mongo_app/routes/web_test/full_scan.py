from .port_scan              import port_scan
from .fast_scan              import fast_scan
from .os_detect              import os_detect
from .tcp_scan               import tcp_scan
from .service_version_detect import service_version_detect
 
 
def full_scan(data):
    results = []
    results.append(port_scan(data))
    results.append(fast_scan(data))
    results.append(os_detect(data))
    results.append(tcp_scan(data))
    results.append(service_version_detect(data))
    return results
 