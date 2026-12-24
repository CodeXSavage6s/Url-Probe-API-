"""Thin wrappers around the FetchFence library, used by the /fetchfence routes.

Two jobs:
  1. Call the library.
  2. Turn whatever it returns into plain JSON, so the response always
     serialises and the frontend sees every field the library produced.
"""
import dataclasses
import enum
import inspect as pyinspect  # aliased: this module defines its own `inspect()`
import ipaddress
import socket

from fastapi import HTTPException
from fetchfence.inspect import inspect_hostname
from fetchfence.policy import evaluate_address
from fetchfence.redirects import follow_redirects

_MAX_DEPTH = 20


def to_jsonable(value, _depth=0):
    """Recursively convert a library result into JSON-safe data.

    No field names are hard-coded here: dataclasses, mappings, sequences,
    enums, ipaddress objects, exceptions and plain objects are converted by
    structure, so new fields added to the library appear automatically.
    """
    if _depth > _MAX_DEPTH:
        return str(value)

    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, enum.Enum):
        inner = value.value
        return inner if isinstance(inner, (bool, int, float, str)) else value.name
    if isinstance(
        value,
        (
            ipaddress.IPv4Address,
            ipaddress.IPv6Address,
            ipaddress.IPv4Network,
            ipaddress.IPv6Network,
        ),
    ):
        return str(value)
    if isinstance(value, BaseException):
        return {"type": type(value).__name__, "message": str(value)}
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return {
            field.name: to_jsonable(getattr(value, field.name), _depth + 1)
            for field in dataclasses.fields(value)
        }
    if hasattr(value, "model_dump"):  # pydantic v2
        return to_jsonable(value.model_dump(), _depth + 1)
    if hasattr(value, "_asdict"):  # namedtuple
        return to_jsonable(value._asdict(), _depth + 1)
    if isinstance(value, dict):
        return {str(key): to_jsonable(item, _depth + 1) for key, item in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [to_jsonable(item, _depth + 1) for item in value]
    if hasattr(value, "__dict__"):
        return {
            key: to_jsonable(item, _depth + 1)
            for key, item in vars(value).items()
            if not key.startswith("_")
        }
    return str(value)


def _call(function, *args, **kwargs):
    """Run a library function; turn expected failures into clean HTTP errors."""
    try:
        return to_jsonable(function(*args, **kwargs))
    except socket.gaierror as error:  # subclass of OSError, so it goes first
        raise HTTPException(status_code=502, detail=f"Could not resolve the hostname: {error}")
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except OSError as error:
        raise HTTPException(status_code=502, detail=f"Network error: {error}")


def inspect(hostname, port):
    return _call(inspect_hostname, hostname, port)


def redirect(url, max_hop, timeout):
    # The documented signature is follow_redirects(url, max_hops=...). Only pass
    # `timeout` if this installed version of the library accepts it.
    kwargs = {}
    if "timeout" in pyinspect.signature(follow_redirects).parameters:
        kwargs["timeout"] = timeout
    return _call(follow_redirects, url, max_hop, **kwargs)


# The helpers below back routes the Studio frontend does not use. Their imports
# are done lazily so an import problem in them cannot stop the whole API from
# starting.
def resolver(hostname, port):
    from fetchfence import resolve

    return _call(resolve, hostname, port)


def ip_inspect(address):
    from fetchfence.policy import inspect_ip

    return _call(inspect_ip, address)


def evaluate(address):
    return _call(evaluate_address, address)
