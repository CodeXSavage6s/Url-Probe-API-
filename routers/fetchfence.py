from fetchfence import inspect_hostname, follow_redirects, resolve
from fetchfence.policy import inspect_ip, evaluate_address


def inspect(hostname, port):
    result = inspect_hostname(hostname, port)
    return result

def redirect(url, max_hop, timeout):
    result = follow_redirects(url, max_hop, timeout)
    return result

def resolver(hostname, port):
    result = resolve(hostname, port)
    return result 

def ip_inspect(address):
    result = inspect_ip(address)
    return result

def evaluate(address):
    result = evaluate_address(address)
    return result 
